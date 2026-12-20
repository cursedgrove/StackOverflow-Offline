# Project: login and signup with Google Sheets
Let people sign up for an account and log in, with a Google Sheet as the database.

## What you'll build
A site with Home, Sign up, Log in and My page. Each person has a private note that is saved in your sheet.

**Use this for learning and small hobby sites.** For a real business, or anything sensitive, use a login service such as Firebase or Supabase. They handle forgotten passwords, attacks and much more.

## How it fits together
1. **The page** shows the forms and sends what people type.
2. **A script at Google** checks everything. It's your server.
3. **The sheet** stores the accounts. Only you and the script can open it.

The page itself can't be trusted to check passwords, because visitors can change anything on it with F12. That's why the script does it.

## Step 1: Never save the password itself
People use the same password on many sites. If your sheet ever leaks, nobody should be able to read passwords from it. So you only keep a **hash**: a scrambled version that can't be turned back.

- The **page** scrambles the password slowly, 600,000 times. That makes guessing expensive.
- The **script** scrambles it again with a random **salt**, which is different for each person. It also mixes in a secret that isn't in the sheet.

To log someone in, scramble what they typed in the same way and compare.

## Step 2: Remember who is logged in
After logging in, the page gets a **token**: a long random code that works like a wristband at an event. The page sends it along each time, so the password is only needed once. Tokens stop working after 7 days.

## Step 3: Make the sheet and the script
1. Make a new Google Sheet. **Don't share it.**
2. Choose **Extensions > Apps Script**. Delete what's there, paste this, and click the **Save** icon:

```js
const DAYS = 7;   // how long a login lasts

function doPost(e) {
  const actions = new Map([["signup", signup], ["login", login], ["load", load], ["save", save], ["logout", logout]]);
  const lock = LockService.getScriptLock();
  let answer;
  try {
    lock.waitLock(10000);                       // one request at a time
    const action = actions.get(e.parameter.action);
    if (!action) throw new Error("Unknown action.");
    answer = { ok: true, ...action(e.parameter) };
  } catch (error) {
    answer = { ok: false, error: error.message };
  } finally {
    lock.releaseLock();
  }
  return ContentService.createTextOutput(JSON.stringify(answer)).setMimeType(ContentService.MimeType.JSON);
}

// ----- What the page can ask for -----
function signup({ username, proof }) {
  const name = checkName(username);
  checkProof(proof);
  if (tries("signups") >= 30) throw new Error("Too many new accounts. Try again later.");
  if (find("Users", name)) throw new Error("That username is taken.");
  addTry("signups");
  const salt = Utilities.getUuid();
  table("Users").appendRow([text(name), text(salt), text(hash(proof, salt)), "", new Date()]);
  return startSession(name);
}

function login({ username, proof }) {
  const name = checkName(username);
  checkProof(proof);
  if (tries("login-" + name) >= 5) throw new Error("Too many tries. Wait 15 minutes.");
  const user = find("Users", name);
  if (!user || user.cells[2] !== hash(proof, user.cells[1])) {
    addTry("login-" + name);
    throw new Error("Wrong username or password.");
  }
  CacheService.getScriptCache().remove("tries-login-" + name);
  return startSession(name);
}

function load({ token }) {
  const user = whoIs(token);
  return { username: user.cells[0], note: String(user.cells[3]) };
}

function save({ token, note }) {
  const user = whoIs(token);
  table("Users").getRange(user.row, 4).setValue(text(String(note || "").slice(0, 2000)));
  return {};
}

function logout({ token }) {
  const session = find("Sessions", hash(token, "session"));
  if (session) table("Sessions").deleteRow(session.row);
  return {};
}

// ----- Logins -----
function startSession(name) {
  const sheet = table("Sessions");
  const rows = sheet.getDataRange().getValues();
  for (let i = rows.length - 1; i > 0; i--) {
    if (rows[i][2] < Date.now()) sheet.deleteRow(i + 1);   // remove old logins
  }
  const token = Utilities.getUuid() + Utilities.getUuid();
  sheet.appendRow([text(hash(token, "session")), text(name), Date.now() + DAYS * 24 * 60 * 60 * 1000]);
  return { token, username: name };
}

function whoIs(token) {
  const session = find("Sessions", hash(token, "session"));
  const user = session && session.cells[2] > Date.now() && find("Users", session.cells[1]);
  if (!user) throw new Error("Please log in again.");
  return user;
}

// ----- Checks -----
function checkName(username) {
  const name = String(username || "").trim().toLowerCase();
  if (!/^[a-z][a-z0-9_]{2,19}$/.test(name)) throw new Error("Usernames need 3 to 20 letters, numbers or _, starting with a letter.");
  return name;
}

function checkProof(proof) {
  if (!/^[0-9a-f]{64}$/.test(proof || "")) throw new Error("The password didn't arrive correctly.");
}

// Counts tries for 15 minutes
function tries(key) {
  return Number(CacheService.getScriptCache().get("tries-" + key)) || 0;
}
function addTry(key) {
  CacheService.getScriptCache().put("tries-" + key, String(tries(key) + 1), 900);
}

// ----- Scrambling -----
function hash(value, salt) {
  const store = PropertiesService.getScriptProperties();
  let secret = store.getProperty("secret");
  if (!secret) {
    secret = Utilities.getUuid() + Utilities.getUuid();
    store.setProperty("secret", secret);
  }
  return Utilities.base64Encode(Utilities.computeHmacSha256Signature(String(value || ""), secret + salt));
}

// ----- The sheet -----
function table(name) {
  const file = SpreadsheetApp.getActiveSpreadsheet();
  let sheet = file.getSheetByName(name);
  if (!sheet) {
    sheet = file.insertSheet(name);
    sheet.appendRow(name === "Users" ? ["Username", "Salt", "Hash", "Note", "Joined"] : ["Token hash", "Username", "Ends"]);
  }
  return sheet;
}

function find(name, value) {
  const rows = table(name).getDataRange().getValues();
  const index = rows.findIndex((cells, i) => i > 0 && String(cells[0]) === value);
  return index < 0 ? null : { row: index + 1, cells: rows[index] };
}

// The ' makes Google keep it as plain text, not as a formula or a date
function text(value) {
  return "'" + value;
}
```

The script makes the **Users** and **Sessions** tabs by itself.

## Step 4: Turn it on
1. Click **Deploy > New deployment**, then the gear, then **Web app**.
2. Set **Execute as** to **Me**, and **Who has access** to **Anyone**. This lets visitors use the script. It doesn't let them open your sheet.
3. Click **Deploy**, and allow access when Google asks. Google may warn that it hasn't checked the app. That's expected, because you wrote it yourself.
4. Copy the **Web app URL**, which ends in `/exec`. Paste it between the quotes in `scriptLink` below.

## Try it
Without a link, the accounts are only saved in your own browser, so you can try it offline. Sign up, write a note, log out, and log in again.

```html try
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>My site</title>
<style>
  body { margin: 0; font-family: system-ui, sans-serif; color: #222; }
  nav { display: flex; flex-wrap: wrap; gap: 6px; align-items: center; padding: 12px 20px; background: #1f3a5f; color: white; }
  nav strong { margin-right: auto; }
  nav a { padding: 8px 12px; border-radius: 8px; color: white; text-decoration: none; }
  nav a[aria-current] { background: white; color: #1f3a5f; }
  main { max-width: 420px; margin: auto; padding: 20px; }
  h1:focus { outline: none; }
  form { display: grid; gap: 14px; }
  label { display: grid; gap: 4px; }
  input, textarea, button { font: inherit; padding: 9px; }
  small { color: #555; }
  #status { min-height: 1.5em; font-weight: bold; }
  [hidden] { display: none !important; }
</style>
</head>
<body>
  <nav aria-label="Main">
    <strong>My site</strong>
    <a href="#home">Home</a>
    <a href="#signup" data-when="out">Sign up</a>
    <a href="#login" data-when="out">Log in</a>
    <a href="#me" data-when="in">My page</a>
    <button id="logout" data-when="in">Log out</button>
  </nav>

  <main>
    <section id="home">
      <h1 tabindex="-1">Welcome!</h1>
      <p>Everyone can see this part.</p>
    </section>

    <section id="signup">
      <h1 tabindex="-1">Sign up</h1>
      <form data-action="signup">
        <label>Username <input name="username" autocomplete="username" minlength="3" maxlength="20" required></label>
        <label>Password <input name="password" type="password" autocomplete="new-password" minlength="10" required>
          <small>At least 10 characters. Don't use one from another site.</small></label>
        <button>Make my account</button>
      </form>
    </section>

    <section id="login">
      <h1 tabindex="-1">Log in</h1>
      <form data-action="login">
        <label>Username <input name="username" autocomplete="username" required></label>
        <label>Password <input name="password" type="password" autocomplete="current-password" required></label>
        <button>Log in</button>
      </form>
    </section>

    <section id="me">
      <h1 tabindex="-1">Hi, <span id="who"></span>!</h1>
      <form id="note-form">
        <label>Your private note <textarea id="note" rows="5" maxlength="2000"></textarea></label>
        <button>Save</button>
      </form>
    </section>

    <p id="status" role="status"></p>
  </main>

  <script>
    const scriptLink = ""; // paste your web app address here (it ends in /exec)

    const $ = (selector) => document.querySelector(selector);
    const say = (text) => { $("#status").textContent = text; };
    let user = null;        // { username, note } when logged in

    // ----- Talking to the script -----
    async function ask(action, data = {}) {
      const token = sessionStorage.getItem("lesson-token") ?? "";
      const message = { action, token, ...data };
      let answer;
      if (scriptLink) {
        const response = await fetch(scriptLink, { method: "POST", body: new URLSearchParams(message) });
        answer = await response.json();
      } else {
        answer = pretendScript(message);
      }
      if (!answer.ok) throw new Error(answer.error);
      return answer;
    }

    // The password never leaves this page. Only this slow scramble of it does.
    async function scramble(username, password) {
      const bytes = (text) => new TextEncoder().encode(text);
      const key = await crypto.subtle.importKey("raw", bytes(password), "PBKDF2", false, ["deriveBits"]);
      const salt = bytes("my-site:" + username.trim().toLowerCase());
      const bits = await crypto.subtle.deriveBits({ name: "PBKDF2", hash: "SHA-256", salt, iterations: 600000 }, key, 256);
      return Array.from(new Uint8Array(bits), (byte) => byte.toString(16).padStart(2, "0")).join("");
    }

    // ----- Sections -----
    const sections = [...document.querySelectorAll("main section")];
    function show() {
      let id = location.hash.slice(1);
      if (id === "me" && !user) id = "login";
      if ((id === "login" || id === "signup") && user) id = "me";
      const current = sections.find((section) => section.id === id) ?? sections[0];
      for (const section of sections) section.hidden = section !== current;
      for (const item of document.querySelectorAll("[data-when]")) item.hidden = (item.dataset.when === "in") !== Boolean(user);
      for (const link of document.querySelectorAll("nav a")) {
        if (link.getAttribute("href") === "#" + current.id) link.setAttribute("aria-current", "page");
        else link.removeAttribute("aria-current");
      }
      $("#who").textContent = user?.username ?? "";
      return current;
    }
    let nextMessage = "";    // shown after the section has changed
    function go(id, message = "") {
      if (location.hash === "#" + id) {
        show();
        say(message);
      } else {
        nextMessage = message;
        location.hash = id;
      }
    }
    addEventListener("hashchange", () => {
      say(nextMessage);
      nextMessage = "";
      show().querySelector("h1").focus();
    });

    // ----- Logging in and out -----
    function setUser(newUser) {
      user = newUser;
      $("#note").value = user?.note ?? "";
      if (!user) sessionStorage.removeItem("lesson-token");
    }

    // Turns the button off while waiting, and shows any error
    async function busy(button, work) {
      button.disabled = true;
      say("One moment…");
      try {
        await work();
      } catch (error) {
        if (error.message === "Please log in again.") {
          setUser(null);
          show();
        }
        say(error.message);
      }
      button.disabled = false;
    }

    for (const form of document.querySelectorAll("[data-action]")) {
      form.addEventListener("submit", (event) => {
        event.preventDefault();
        busy(form.querySelector("button"), async () => {
          const username = form.username.value;
          const proof = await scramble(username, form.password.value);
          const answer = await ask(form.dataset.action, { username, proof });
          sessionStorage.setItem("lesson-token", answer.token);
          setUser(await ask("load"));
          form.reset();
          go("me");
        });
      });
    }

    $("#note-form").addEventListener("submit", (event) => {
      event.preventDefault();
      busy(event.target.querySelector("button"), async () => {
        await ask("save", { note: $("#note").value });
        say("Saved!");
      });
    });

    $("#logout").addEventListener("click", () => busy($("#logout"), async () => {
      try {
        await ask("logout");
      } finally {
        setUser(null);      // log out here, even without internet
        go("home", "You're logged out.");
      }
    }));

    // ----- Offline practice: does the script's job, but only in this browser -----
    function pretendScript({ action, token, username = "", proof, note }) {
      const data = JSON.parse(localStorage.getItem("lesson-accounts")) ?? { users: {}, sessions: {} };
      const name = username.trim().toLowerCase();
      const me = data.sessions[token];
      const problem = (error) => ({ ok: false, error });
      let answer = { ok: true };
      if (action === "signup" || action === "login") {
        if (!/^[a-z][a-z0-9_]{2,19}$/.test(name)) return problem("Usernames need 3 to 20 letters, numbers or _, starting with a letter.");
        const exists = Object.hasOwn(data.users, name);
        if (action === "signup" && exists) return problem("That username is taken.");
        if (action === "login" && !(exists && data.users[name].proof === proof)) return problem("Wrong username or password.");
        if (action === "signup") data.users[name] = { proof, note: "" };
        answer.token = crypto.randomUUID();
        data.sessions[answer.token] = name;
      } else if (action === "logout") {
        delete data.sessions[token];
      } else if (!me) {
        return problem("Please log in again.");
      } else if (action === "load") {
        answer = { ok: true, username: me, note: data.users[me].note };
      } else if (action === "save") {
        data.users[me].note = note;
      }
      localStorage.setItem("lesson-accounts", JSON.stringify(data));
      return answer;
    }

    // ----- Start: still logged in from before? -----
    show();
    if (sessionStorage.getItem("lesson-token")) {
      busy($("#logout"), async () => {
        setUser(await ask("load"));
        say("");
        show();
      });
    }
  </script>
</body>
</html>
```

## Make it your own
1. Add a "Type your password again" box and check that both match.
2. Add a button that shows the password while you type.
3. Save more than a note, like a favorite color. You need a new column, and changes in `load` and `save`.
4. Add password reset, pictures and an admin page with [Login extras](67-project-login-extras.html).

## Good to know
- **Hiding a section doesn't protect it.** The private note is safe because the script only sends it to someone with the right token. Never write secrets into the page itself.
- **You can see people's notes** in your sheet. Tell your visitors.
- **Forgotten passwords:** there's no reset here. [Login extras](67-project-login-extras.html) adds one.
- **Closing the tab logs you out,** because the token is in `sessionStorage`.
- **It's a bit slow.** Each request can take a second or two, and it's meant for a few people at a time.
- **Don't change** `"my-site:"` or `600000` once people have accounts, or their passwords stop working.

## If something goes wrong
- **You changed the script but nothing is different:** choose **Deploy > Manage deployments**, click the pencil, set **Version** to **New version**, and click **Deploy**.
- **"Failed to fetch":** check your internet, that the address ends in `/exec`, and that access is **Anyone**.
- **"Cannot read properties of undefined (reading 'importKey')":** the page must be on `https://`, on `localhost`, or opened from your computer.
- **"Too many tries":** wait 15 minutes. This slows down people who guess passwords.
