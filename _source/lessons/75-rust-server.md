# Your own server and database in Rust
Build a server that sends your page to visitors and saves their messages in a real database.

## What you'll build
A guest book. Messages are saved in a file on the server, so **every** visitor sees them, not only you.

New to Rust? Your **Learn-Rust** folder has the basics. You can also follow along first and learn the details later.

## How it fits together
1. **The page** asks for `/api/messages`.
2. **The server** is a program that waits for requests and answers them. We use a library called **axum**.
3. **The database** keeps the data. **SQLite** is a whole database in one file, so there's nothing extra to set up.

Compared with Google Sheets, this is much faster, handles more people and is completely yours. But you have to keep it running.

## Step 1: Make the project
You need internet for this step. It downloads the libraries:

```sh
cargo new my-server
cd my-server
cargo add axum
cargo add tokio --features full
cargo add serde --features derive
cargo add rusqlite --features bundled
cargo add tower-http --features fs
mkdir static
```

- **tokio** lets the server handle many visitors at once.
- **serde** turns Rust data into JSON and back.
- **rusqlite** talks to SQLite, and **tower-http** sends your HTML files.

## Step 2: The server
Put this in `src/main.rs`:

```rust
use axum::{extract::State, http::StatusCode, routing::get, Json, Router};
use rusqlite::Connection;
use serde::{Deserialize, Serialize};
use std::sync::{Arc, Mutex};
use tower_http::services::ServeDir;

type Db = Arc<Mutex<Connection>>; // one database, shared by all requests
type Problem = (StatusCode, String); // what we send when something goes wrong

#[derive(Deserialize)]
struct NewMessage {
    name: String,
    text: String,
}

#[derive(Serialize)]
struct Message {
    id: i64,
    name: String,
    text: String,
}

#[tokio::main]
async fn main() {
    let db = Connection::open("site.db").expect("couldn't open the database");
    db.execute_batch(
        "CREATE TABLE IF NOT EXISTS messages (
            id   INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            text TEXT NOT NULL
        )",
    )
    .expect("couldn't make the table");

    let app = Router::new()
        .route("/api/messages", get(list).post(add))
        .fallback_service(ServeDir::new("static")) // everything else is a file
        .with_state(Arc::new(Mutex::new(db)));

    let listener = tokio::net::TcpListener::bind("127.0.0.1:3000")
        .await
        .expect("port 3000 is already in use");
    println!("Open http://localhost:3000");
    axum::serve(listener, app).await.unwrap();
}

// GET /api/messages
async fn list(State(db): State<Db>) -> Result<Json<Vec<Message>>, Problem> {
    let db = db.lock().unwrap();
    let mut query = db
        .prepare("SELECT id, name, text FROM messages ORDER BY id DESC LIMIT 50")
        .map_err(broken)?;
    let messages = query
        .query_map([], |row| {
            Ok(Message { id: row.get(0)?, name: row.get(1)?, text: row.get(2)? })
        })
        .map_err(broken)?
        .collect::<Result<Vec<_>, _>>()
        .map_err(broken)?;
    Ok(Json(messages))
}

// POST /api/messages
async fn add(State(db): State<Db>, Json(new): Json<NewMessage>) -> Result<StatusCode, Problem> {
    let (name, text) = (new.name.trim(), new.text.trim());
    if name.is_empty() || name.chars().count() > 50 {
        return Err((StatusCode::BAD_REQUEST, "Names need 1 to 50 characters.".into()));
    }
    if text.is_empty() || text.chars().count() > 500 {
        return Err((StatusCode::BAD_REQUEST, "Messages need 1 to 500 characters.".into()));
    }
    db.lock()
        .unwrap()
        .execute("INSERT INTO messages (name, text) VALUES (?1, ?2)", (name, text))
        .map_err(broken)?;
    Ok(StatusCode::CREATED)
}

// Print the details for us, but don't show them to visitors
fn broken(error: rusqlite::Error) -> Problem {
    eprintln!("Database problem: {error}");
    (StatusCode::INTERNAL_SERVER_ERROR, "Something went wrong.".into())
}
```

## Step 3: Understand the important parts
- **`.route("/api/messages", get(list).post(add))`** connects an address to functions. GET reads, and POST adds.
- **`Json(new): Json<NewMessage>`** checks that the request has the right shape. If it doesn't, axum answers with an error by itself.
- **`?1` and `?2`** are filled in safely by the database. **Never** build SQL by joining text. A visitor could type SQL that deletes your data. That attack is called **SQL injection**.
- **The checks are on the server.** Visitors can skip anything your page checks.

## Step 4: The page
Click **Download as index.html** below and move the file into the `static` folder. Then start the server:

```sh
cargo run
```

The first start takes a few minutes. Open `http://localhost:3000`, write a message, and stop the server with **Ctrl+C**. Start it again, and the message is still there.

## Try it
In this preview there's no server, so messages are only pretend. When your server sends the page, the same code uses the real one.

```html try
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Guest book</title>
<style>
  body { margin: auto; max-width: 560px; padding: 20px; font-family: system-ui, sans-serif; color: #222; }
  form { display: grid; gap: 10px; }
  input, textarea, button { font: inherit; padding: 9px; }
  article { margin: 12px 0; padding: 12px 16px; border-radius: 10px; background: #eef2f7; overflow-wrap: anywhere; }
  article p { margin: 4px 0 0; white-space: pre-wrap; }
</style>
</head>
<body>
  <h1>Guest book</h1>
  <form id="form">
    <input name="name" aria-label="Your name" placeholder="Your name" maxlength="50" required>
    <textarea name="text" aria-label="Message" placeholder="Message" rows="3" maxlength="500" required></textarea>
    <button>Send</button>
  </form>
  <p id="status" role="status"></p>
  <div id="messages"></div>

  <script>
    const $ = (selector) => document.querySelector(selector);
    const hasServer = location.protocol.startsWith("http");
    const pretend = [{ name: "Ana", text: "First!" }];

    async function getMessages() {
      if (!hasServer) return pretend;
      const response = await fetch("/api/messages");
      if (!response.ok) throw new Error(await response.text());
      return response.json();
    }

    async function addMessage(message) {
      if (!hasServer) return pretend.unshift(message);
      const response = await fetch("/api/messages", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(message),
      });
      if (!response.ok) throw new Error(await response.text());
    }

    async function draw() {
      const messages = await getMessages();
      $("#messages").replaceChildren(...messages.map((message) => {
        const box = document.createElement("article");
        const name = document.createElement("strong");
        const text = document.createElement("p");
        name.textContent = message.name;
        text.textContent = message.text;
        box.append(name, text);
        return box;
      }));
    }

    $("#form").addEventListener("submit", async (event) => {
      event.preventDefault();
      const form = event.target;
      try {
        await addMessage(Object.fromEntries(new FormData(form)));
        form.reset();
        $("#status").textContent = "Saved!";
        await draw();
      } catch (error) {
        $("#status").textContent = `That didn't work: ${error.message}`;
      }
    });

    draw().catch((error) => { $("#status").textContent = `Couldn't load messages: ${error.message}`; });
  </script>
</body>
</html>
```

## Look inside the database
If you have the `sqlite3` program, you can ask it questions:

```sh
sqlite3 site.db "SELECT * FROM messages;"
```

Press `/` on this site and search for "sql" to find more examples.

## Make it your own
1. Save when each message was written. Add `created TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP` to the table. Delete `site.db` first, because `IF NOT EXISTS` won't change an old table.
2. Add a search: `SELECT … WHERE text LIKE ?1`.
3. Add accounts with [Login on your own server](76-rust-login.html).

## Letting other people use it
`127.0.0.1` means only your computer can open it. GitHub Pages can't run servers, so you need one of these:

- **A small rented server** (often called a VPS), usually a few dollars a month.
- **A service that runs your program for you.** Check that it keeps your `site.db` file. Some delete files at every restart.

Either way, you need `https://`. Many services add it for you. On your own server, a program called **Caddy** can do it.

## If something goes wrong
- **"port 3000 is already in use":** the server is already running in another terminal. Stop that one first.
- **The page says 404:** `index.html` must be in `static`, and you must run `cargo run` from the `my-server` folder.
- **Messages don't show up and the page looks like the preview:** open `http://localhost:3000`, not the file itself.
- **Other errors from Rust:** search for the code, like `E0382`, on this site.
