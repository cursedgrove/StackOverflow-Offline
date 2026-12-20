# Login on your own server
Add accounts, safe passwords and private notes to your Rust server.

## What you'll build
Sign up, log in and a private note, saved in your own database. Do [Your own server and database in Rust](75-rust-server.html) first.

## What's better than the Google Sheets login?
- **Argon2** scrambles passwords. It was designed for this, and it's slow on purpose, so guessing is expensive.
- **A cookie** keeps people logged in. With `http_only`, JavaScript on the page can't read it, so a bad script can't steal it.
- **It's fast,** and nobody else's service is involved.

## Step 1: Add the libraries
In your `my-server` folder:

```sh
cargo add argon2
cargo add rand
cargo add axum-extra --features cookie
```

## Step 2: The server
This replaces all of `src/main.rs`. Copy your guest book into it afterwards if you want both.

```rust
use argon2::{password_hash::phc::PasswordHash, Argon2, PasswordHasher, PasswordVerifier};
use axum::{extract::State, http::StatusCode, routing::{get, post}, Json, Router};
use axum_extra::extract::cookie::{Cookie, CookieJar, SameSite};
use rusqlite::{Connection, OptionalExtension};
use serde::{Deserialize, Serialize};
use std::{collections::HashMap, sync::{Arc, Mutex}, time::{Duration, Instant}};
use tower_http::services::ServeDir;

struct Site {
    db: Mutex<Connection>,
    wrong_tries: Mutex<HashMap<String, (u32, Instant)>>,
}
type Shared = State<Arc<Site>>;
type Problem = (StatusCode, String);

#[derive(Deserialize)]
struct Account {
    username: String,
    password: String,
}

#[derive(Serialize)]
struct Me {
    username: String,
    note: String,
}

#[derive(Deserialize)]
struct Note {
    note: String,
}

#[tokio::main]
async fn main() {
    let db = Connection::open("accounts.db").expect("couldn't open the database");
    db.execute_batch(
        "PRAGMA foreign_keys = ON;
        CREATE TABLE IF NOT EXISTS users (
            username TEXT PRIMARY KEY,
            password TEXT NOT NULL,  -- the Argon2 hash, never the password
            note     TEXT NOT NULL DEFAULT ''
        );
        CREATE TABLE IF NOT EXISTS sessions (
            token    TEXT PRIMARY KEY,
            username TEXT NOT NULL REFERENCES users ON DELETE CASCADE,
            ends     INTEGER NOT NULL
        );",
    )
    .expect("couldn't make the tables");

    let site = Site { db: Mutex::new(db), wrong_tries: Mutex::default() };
    let app = Router::new()
        .route("/api/signup", post(signup))
        .route("/api/login", post(login))
        .route("/api/logout", post(logout))
        .route("/api/me", get(me).put(save_note))
        .fallback_service(ServeDir::new("static"))
        .with_state(Arc::new(site));

    let listener = tokio::net::TcpListener::bind("127.0.0.1:3000")
        .await
        .expect("port 3000 is already in use");
    println!("Open http://localhost:3000");
    axum::serve(listener, app).await.unwrap();
}

async fn signup(State(site): Shared, jar: CookieJar, Json(new): Json<Account>) -> Result<CookieJar, Problem> {
    let name = check_name(&new.username)?;
    let length = new.password.chars().count();
    if !(10..=200).contains(&length) {
        return Err(bad("Passwords need at least 10 characters."));
    }
    // Argon2 is slow on purpose, so don't hold up the other visitors
    let hash = tokio::task::spawn_blocking(move || {
        Argon2::default().hash_password(new.password.as_bytes()).map(|hash| hash.to_string())
    })
    .await
    .map_err(broken)?
    .map_err(broken)?;

    let added = site
        .db
        .lock()
        .unwrap()
        .execute("INSERT OR IGNORE INTO users (username, password) VALUES (?1, ?2)", (&name, &hash))
        .map_err(broken)?;
    if added == 0 {
        return Err(bad("That username is taken."));
    }
    start_session(&site, jar, &name)
}

async fn login(State(site): Shared, jar: CookieJar, Json(account): Json<Account>) -> Result<CookieJar, Problem> {
    let name = check_name(&account.username)?;
    count_try(&site, &name)?;

    let saved: Option<String> = site
        .db
        .lock()
        .unwrap()
        .query_row("SELECT password FROM users WHERE username = ?1", [&name], |row| row.get(0))
        .optional()
        .map_err(broken)?;
    let correct = tokio::task::spawn_blocking(move || {
        let Some(saved) = saved else { return false };
        PasswordHash::new(&saved)
            .is_ok_and(|hash| Argon2::default().verify_password(account.password.as_bytes(), &hash).is_ok())
    })
    .await
    .map_err(broken)?;
    if !correct {
        return Err((StatusCode::UNAUTHORIZED, "Wrong username or password.".into()));
    }
    site.wrong_tries.lock().unwrap().remove(&name);
    start_session(&site, jar, &name)
}

async fn logout(State(site): Shared, jar: CookieJar) -> Result<CookieJar, Problem> {
    if let Some(cookie) = jar.get("session") {
        site.db
            .lock()
            .unwrap()
            .execute("DELETE FROM sessions WHERE token = ?1", [cookie.value()])
            .map_err(broken)?;
    }
    Ok(jar.remove(Cookie::build("session").path("/")))
}

async fn me(State(site): Shared, jar: CookieJar) -> Result<Json<Me>, Problem> {
    let username = who_is(&site, &jar)?;
    let note = site
        .db
        .lock()
        .unwrap()
        .query_row("SELECT note FROM users WHERE username = ?1", [&username], |row| row.get(0))
        .map_err(broken)?;
    Ok(Json(Me { username, note }))
}

async fn save_note(State(site): Shared, jar: CookieJar, Json(new): Json<Note>) -> Result<(), Problem> {
    let username = who_is(&site, &jar)?;
    if new.note.chars().count() > 2000 {
        return Err(bad("Notes can have up to 2000 characters."));
    }
    site.db
        .lock()
        .unwrap()
        .execute("UPDATE users SET note = ?1 WHERE username = ?2", (&new.note, &username))
        .map_err(broken)?;
    Ok(())
}

// ----- Helpers -----
fn start_session(site: &Site, jar: CookieJar, username: &str) -> Result<CookieJar, Problem> {
    let token = format!("{:032x}{:032x}", rand::random::<u128>(), rand::random::<u128>());
    let db = site.db.lock().unwrap();
    db.execute("DELETE FROM sessions WHERE ends < unixepoch()", []).map_err(broken)?;
    db.execute(
        "INSERT INTO sessions (token, username, ends) VALUES (?1, ?2, unixepoch() + 7 * 24 * 60 * 60)",
        (&token, username),
    )
    .map_err(broken)?;

    let cookie = Cookie::build(("session", token))
        .path("/")
        .http_only(true) // JavaScript can't read it
        .secure(true) // only sent over https (or on localhost)
        .same_site(SameSite::Strict); // other websites can't use it
    Ok(jar.add(cookie))
}

fn who_is(site: &Site, jar: &CookieJar) -> Result<String, Problem> {
    let token = jar.get("session").map_or("", |cookie| cookie.value());
    site.db
        .lock()
        .unwrap()
        .query_row("SELECT username FROM sessions WHERE token = ?1 AND ends > unixepoch()", [token], |row| row.get(0))
        .optional()
        .map_err(broken)?
        .ok_or((StatusCode::UNAUTHORIZED, "Please log in.".into()))
}

// Five tries, then a 15 minute break
fn count_try(site: &Site, name: &str) -> Result<(), Problem> {
    let mut tries = site.wrong_tries.lock().unwrap();
    tries.retain(|_, (_, first)| first.elapsed() < Duration::from_secs(15 * 60));
    let (count, _) = tries.entry(name.to_string()).or_insert((0, Instant::now()));
    *count += 1;
    if *count > 5 {
        return Err((StatusCode::TOO_MANY_REQUESTS, "Too many tries. Wait 15 minutes.".into()));
    }
    Ok(())
}

fn check_name(username: &str) -> Result<String, Problem> {
    let name = username.trim().to_lowercase();
    let good = (3..=20).contains(&name.len()) && name.chars().all(|c| c.is_ascii_alphanumeric() || c == '_');
    if good { Ok(name) } else { Err(bad("Usernames need 3 to 20 letters, numbers or _.")) }
}

fn bad(message: &str) -> Problem {
    (StatusCode::BAD_REQUEST, message.into())
}

fn broken(error: impl std::fmt::Display) -> Problem {
    eprintln!("Problem: {error}");
    (StatusCode::INTERNAL_SERVER_ERROR, "Something went wrong.".into())
}
```

## Step 3: Understand the important parts
- **`who_is`** runs before anything private is sent. That check is the real lock on the door, not the page.
- **`spawn_blocking`** moves slow work to the side, so one person logging in doesn't make everyone else wait.
- **"Wrong username or password"** doesn't say which one was wrong, so it gives less away.
- **`SameSite::Strict`** stops other websites from secretly using your visitors' logins.
- **`ON DELETE CASCADE`** removes a person's logins when their account is deleted.

## Step 4: Start it
Click **Download as index.html** below, and put the file in `static` in place of the old one. Run `cargo run`, then open `http://localhost:3000`.

## Try it
In this preview, accounts are pretend and disappear when the page reloads.

```html try
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>My notes</title>
<style>
  body { margin: auto; max-width: 420px; padding: 20px; font-family: system-ui, sans-serif; color: #222; }
  form { display: grid; gap: 14px; }
  label { display: grid; gap: 4px; }
  input, textarea, button { font: inherit; padding: 9px; }
  .buttons { display: flex; gap: 10px; }
  .buttons button { flex: 1; }
  #status { min-height: 1.5em; font-weight: bold; }
  [hidden] { display: none !important; }
</style>
</head>
<body>
  <form id="enter">
    <h1>Log in or sign up</h1>
    <label>Username <input name="username" autocomplete="username" minlength="3" maxlength="20" required></label>
    <label>Password (at least 10 characters)
      <input name="password" type="password" autocomplete="current-password" minlength="10" maxlength="200" required></label>
    <div class="buttons">
      <button value="login">Log in</button>
      <button value="signup">Sign up</button>
    </div>
  </form>

  <form id="private" hidden>
    <h1>Hi, <span id="who"></span>!</h1>
    <label>Your private note <textarea id="note" rows="6" maxlength="2000"></textarea></label>
    <div class="buttons">
      <button>Save</button>
      <button type="button" id="logout">Log out</button>
    </div>
  </form>
  <p id="status" role="status"></p>

  <script>
    const $ = (selector) => document.querySelector(selector);
    const say = (text) => { $("#status").textContent = text; };
    const hasServer = location.protocol.startsWith("http");

    // Sends JSON to the server. The browser adds the login cookie by itself.
    async function ask(method, address, data) {
      if (!hasServer) return pretendServer(method, address, data);
      const response = await fetch("/api/" + address, {
        method,
        headers: data ? { "Content-Type": "application/json" } : {},
        body: data ? JSON.stringify(data) : undefined,
      });
      if (!response.ok) throw new Error(await response.text());
      return response;
    }

    async function showMe() {
      const me = await (await ask("GET", "me")).json();
      $("#who").textContent = me.username;
      $("#note").value = me.note;
      $("#enter").hidden = true;
      $("#private").hidden = false;
    }

    async function attempt(work) {
      say("One moment…");
      try {
        await work();
      } catch (error) {
        say(error.message);
      }
    }

    $("#enter").addEventListener("submit", (event) => {
      event.preventDefault();
      const form = event.target;
      const action = event.submitter?.value ?? "login";   // which button was clicked
      attempt(async () => {
        await ask("POST", action, Object.fromEntries(new FormData(form)));
        form.reset();
        await showMe();
        say("");
      });
    });

    $("#private").addEventListener("submit", (event) => {
      event.preventDefault();
      attempt(async () => {
        await ask("PUT", "me", { note: $("#note").value });
        say("Saved!");
      });
    });

    $("#logout").addEventListener("click", () => attempt(async () => {
      await ask("POST", "logout");
      $("#note").value = "";
      $("#private").hidden = true;
      $("#enter").hidden = false;
      say("You're logged out.");
    }));

    // ----- Only for the preview -----
    const people = new Map();
    let current = null;
    function pretendServer(method, address, data) {
      if (address === "signup") {
        if (people.has(data.username)) throw new Error("That username is taken.");
        people.set(data.username, { ...data, note: "" });
        current = people.get(data.username);
      } else if (address === "login") {
        if (people.get(data.username)?.password !== data.password) throw new Error("Wrong username or password.");
        current = people.get(data.username);
      } else if (address === "logout") {
        current = null;
      } else if (!current) {
        throw new Error("Please log in.");
      } else if (method === "PUT") {
        current.note = data.note;
      }
      return { json: async () => ({ username: current.username, note: current.note }) };
    }

    showMe().catch(() => {});   // already logged in? Otherwise the form stays.
  </script>
</body>
</html>
```

## Make it your own
1. Add a **Delete my account** button. Ask for the password again, then `DELETE FROM users`.
2. Let people change their password. Delete their other sessions when they do.
3. Connect it to the guest book, so every message shows who wrote it.

## Before real visitors use it
- **Use `https://`.** Without it, passwords can be read on the way, and browsers won't send a `secure` cookie (except on `localhost`).
- **Copy your database somewhere safe** every day.
- **Run `cargo update`** now and then to get security fixes.
- **Keep the limits.** A real site should also limit how many accounts one visitor can make.

## If something goes wrong
- **You log in, but it asks again:** use `http://localhost:3000`, not an address with numbers.
- **"Too many tries":** wait 15 minutes, or restart the server.
- **You want to start over:** stop the server and delete `accounts.db`.
