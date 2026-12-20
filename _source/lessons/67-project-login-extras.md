# Login extras: forgot password, pictures and an admin page
Add password reset by email, profile pictures, account deletion and an admin page to your login.

## What you'll build
A bigger version of [Project: login and signup with Google Sheets](66-project-login.html). Do that one first. This lesson has the full new script and the full new page.

## How a password reset works
Nobody can look up a forgotten password, because only a scrambled version is saved. So people prove who they are in another way:

1. They type their username.
2. The script emails a random code to the address they signed up with. The code works once, for 15 minutes.
3. They type the code and a new password.
4. All their old logins stop working, in case someone else was using the account.

The page always says "**If** that account exists, we sent it a code". Otherwise, strangers could use it to find out who has an account.

## How pictures fit in a sheet
A cell can only hold 50,000 characters, and a phone photo is millions. So the page draws the photo onto a small **canvas** first and saves it as a 96 by 96 pixel JPEG. That turns into a few thousand characters of text.

## How the admin page stays safe
The page hides the **Admin** link from normal people, but that's only for looks. The real check is `checkAdmin` in the script. It runs **every** time, before anything is sent or deleted.

## Step 1: Add three columns
Open your sheet and go to the **Users** tab. After **Joined**, add these names in the first row: **Email**, **Role** and **Picture**. Starting with a new sheet? Then skip this, because the script makes them.

Accounts from before have no email. You can type their addresses in yourself.

## Step 2: Replace the script
Choose **Extensions > Apps Script**, replace everything with this, and save:

```js
const DAYS = 7;   // how long a login lasts

function doPost(e) {
  const actions = new Map([["signup", signup], ["login", login], ["load", load], ["save", save], ["logout", logout],
    ["forgot", forgot], ["reset", reset], ["picture", picture], ["remove", remove],
    ["people", people], ["removePerson", removePerson]]);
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
function signup({ username, proof, email }) {
  const name = checkName(username);
  email = String(email || "").trim();
  if (email.length > 200 || !/^[^\s@,;]+@[^\s@,;]+\.[^\s@,;]+$/.test(email)) throw new Error("That email address doesn't look right.");
  checkProof(proof);
  if (tries("signups") >= 30) throw new Error("Too many new accounts. Try again later.");
  if (find("Users", name)) throw new Error("That username is taken.");
  addTry("signups");
  const salt = Utilities.getUuid();
  table("Users").appendRow([text(name), text(salt), text(hash(proof, salt)), "", new Date(), text(email), "", ""]);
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
  return {
    username: user.cells[0],
    note: String(user.cells[3]),
    admin: user.cells[6] === "admin",
    picture: String(user.cells[7] || ""),
  };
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

// ----- Forgotten password -----
function forgot({ username }) {
  const name = checkName(username);
  if (tries("forgot-" + name) >= 3 || tries("emails") >= 30) throw new Error("Too many emails. Wait 15 minutes.");
  addTry("forgot-" + name);
  const user = find("Users", name);
  if (user && user.cells[5]) {
    addTry("emails");
    const code = Utilities.getUuid().slice(0, 8).toUpperCase();
    CacheService.getScriptCache().put("code-" + name, hash(code, "code"), 900);   // works for 15 minutes
    MailApp.sendEmail(user.cells[5], "Your code", "Your code is " + code + ". It works for 15 minutes.\n\nIf you didn't ask for it, ignore this email.");
  }
  return {};   // the same answer, whether or not the account exists
}

function reset({ username, code, proof }) {
  const name = checkName(username);
  checkProof(proof);
  if (tries("code-" + name) >= 5) throw new Error("Too many tries. Wait 15 minutes.");
  const saved = CacheService.getScriptCache().get("code-" + name);
  const user = find("Users", name);
  if (!user || !saved || saved !== hash(String(code || "").trim().toUpperCase(), "code")) {
    addTry("code-" + name);
    throw new Error("That code is wrong or too old.");
  }
  CacheService.getScriptCache().remove("code-" + name);   // a code works once
  const salt = Utilities.getUuid();
  table("Users").getRange(user.row, 2).setValue(text(salt));
  table("Users").getRange(user.row, 3).setValue(text(hash(proof, salt)));
  endSessions(name);
  return startSession(name);
}

// ----- Picture and deleting -----
function picture({ token, picture }) {
  const user = whoIs(token);
  if (picture.length > 40000 || !/^data:image\/jpeg;base64,[A-Za-z0-9+\/=]+$/.test(picture)) throw new Error("That picture doesn't work.");
  table("Users").getRange(user.row, 8).setValue(text(picture));
  return {};
}

function remove({ token, proof }) {
  const user = whoIs(token);
  const name = user.cells[0];
  if (tries("login-" + name) >= 5) throw new Error("Too many tries. Wait 15 minutes.");
  if (user.cells[2] !== hash(proof, user.cells[1])) {
    addTry("login-" + name);
    throw new Error("Wrong password.");
  }
  endSessions(name);
  table("Users").deleteRow(user.row);
  return {};
}

// ----- Only for admins -----
function checkAdmin(token) {
  const user = whoIs(token);
  if (user.cells[6] !== "admin") throw new Error("Only admins can do that.");
  return user;
}

function people({ token }) {
  checkAdmin(token);
  const rows = table("Users").getDataRange().getValues().slice(1);
  return { people: rows.map((cells) => ({ username: cells[0], joined: cells[4], admin: cells[6] === "admin" })) };
}

function removePerson({ token, username }) {
  const admin = checkAdmin(token);
  const user = find("Users", checkName(username));
  if (!user) throw new Error("That person doesn't exist.");
  if (user.cells[0] === admin.cells[0]) throw new Error("Use My page to delete your own account.");
  endSessions(user.cells[0]);
  table("Users").deleteRow(user.row);
  return {};
}

// ----- Logins -----
function endSessions(name) {
  const rows = table("Sessions").getDataRange().getValues();
  for (let i = rows.length - 1; i > 0; i--) {
    if (String(rows[i][1]) === name) table("Sessions").deleteRow(i + 1);
  }
}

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
    sheet.appendRow(name === "Users" ? ["Username", "Salt", "Hash", "Note", "Joined", "Email", "Role", "Picture"] : ["Token hash", "Username", "Ends"]);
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

## Step 3: Put the new version online
1. In the script editor, choose **forgot** in the list next to **Run**, then click **Run**. Google asks for permission to send email as you. Allow it. An error about `username` afterwards is fine, because nobody typed one.
2. Choose **Deploy > Manage deployments** and click the pencil.
3. Set **Version** to **New version**, then click **Deploy**. The address stays the same.

## Step 4: Make yourself the admin
Sign up on your page. Then open the sheet and type `admin` in the **Role** column of your row. Reload the page, and **Admin** appears in the menu.

## Try it
Without a link, everything is pretend and stays in this browser. The first account you make is the admin, and the "email" shows up on the page.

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
  #picture { width: 96px; height: 96px; border-radius: 50%; object-fit: cover; background: #dde3ea; }
  #people { padding: 0; list-style: none; }
  #people li { display: flex; align-items: center; gap: 10px; padding: 8px 0; border-bottom: 1px solid #ddd; }
  #people span { flex: 1; }
  .danger { background: #a32020; color: white; border: 0; border-radius: 6px; }
  h2 { margin-top: 36px; }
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
    <a href="#admin" data-when="admin">Admin</a>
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
        <label>Email <input name="email" type="email" autocomplete="email" maxlength="200" required>
          <small>Only used if you forget your password.</small></label>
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
      <p><a href="#forgot">Forgot your password?</a></p>
    </section>

    <section id="forgot">
      <h1 tabindex="-1">Forgot your password?</h1>
      <form id="forgot-form">
        <label>Username <input name="username" autocomplete="username" required></label>
        <button>Email me a code</button>
      </form>
      <form id="reset-form" hidden>
        <label>Code from the email <input name="code" autocomplete="one-time-code" required></label>
        <label>New password <input name="password" type="password" autocomplete="new-password" minlength="10" required></label>
        <button>Change my password</button>
      </form>
    </section>

    <section id="me">
      <img id="picture" alt="Your picture">
      <h1 tabindex="-1">Hi, <span id="who"></span>!</h1>
      <label>Change picture <input id="file" type="file" accept="image/*"></label>
      <form id="note-form">
        <label>Your private note <textarea id="note" rows="5" maxlength="2000"></textarea></label>
        <button>Save</button>
      </form>

      <h2>Delete my account</h2>
      <form id="remove-form">
        <label>Password <input name="password" type="password" autocomplete="current-password" required>
          <small>This deletes your note and picture. You can't undo it.</small></label>
        <button class="danger">Delete my account</button>
      </form>
    </section>

    <section id="admin">
      <h1 tabindex="-1">Admin</h1>
      <ul id="people"></ul>
    </section>

    <p id="status" role="status"></p>
  </main>

  <script>
    const scriptLink = ""; // paste your web app address here (it ends in /exec)

    const $ = (selector) => document.querySelector(selector);
    const say = (text) => { $("#status").textContent = text; };
    let user = null;        // { username, note, admin, picture } when logged in

    // ----- Talking to the script -----
    async function ask(action, data = {}) {
      const token = sessionStorage.getItem("lesson-token-2") ?? "";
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
    const blank = "data:image/svg+xml," + encodeURIComponent('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 96 96"><rect width="96" height="96" fill="#dde3ea"/><circle cx="48" cy="38" r="17" fill="#8fa0b3"/><ellipse cx="48" cy="88" rx="31" ry="27" fill="#8fa0b3"/></svg>');
    const sections = [...document.querySelectorAll("main section")];
    function show() {
      let id = location.hash.slice(1);
      if ((id === "me" || id === "admin") && !user) id = "login";
      if (id === "admin" && !user.admin) id = "me";
      if (["login", "signup", "forgot"].includes(id) && user) id = "me";
      const current = sections.find((section) => section.id === id) ?? sections[0];
      for (const section of sections) section.hidden = section !== current;
      for (const item of document.querySelectorAll("[data-when]")) {
        const when = { in: Boolean(user), out: !user, admin: Boolean(user?.admin) };
        item.hidden = !when[item.dataset.when];
      }
      for (const link of document.querySelectorAll("nav a")) {
        if (link.getAttribute("href") === "#" + current.id) link.setAttribute("aria-current", "page");
        else link.removeAttribute("aria-current");
      }
      $("#who").textContent = user?.username ?? "";
      $("#picture").src = user?.picture || blank;
      if (current.id === "admin") drawPeople();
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
      if (!user) sessionStorage.removeItem("lesson-token-2");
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

    async function enter(answer) {
      sessionStorage.setItem("lesson-token-2", answer.token);
      setUser(await ask("load"));
      go("me");
    }

    for (const form of document.querySelectorAll("[data-action]")) {
      form.addEventListener("submit", (event) => {
        event.preventDefault();
        busy(form.querySelector("button"), async () => {
          const username = form.username.value;
          const proof = await scramble(username, form.password.value);
          const email = form.email?.value ?? "";
          await enter(await ask(form.dataset.action, { username, proof, email }));
          form.reset();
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

    // ----- Forgotten password -----
    const forgotForm = $("#forgot-form");
    const resetForm = $("#reset-form");
    forgotForm.addEventListener("submit", (event) => {
      event.preventDefault();
      busy(forgotForm.querySelector("button"), async () => {
        const answer = await ask("forgot", { username: forgotForm.username.value });
        resetForm.hidden = false;
        say(answer.pretendEmail ?? "If that account exists, we sent it a code. Check your spam folder too.");
      });
    });
    resetForm.addEventListener("submit", (event) => {
      event.preventDefault();
      busy(resetForm.querySelector("button"), async () => {
        const username = forgotForm.username.value;
        const proof = await scramble(username, resetForm.password.value);
        await enter(await ask("reset", { username, code: resetForm.code.value, proof }));
        resetForm.reset();
        resetForm.hidden = true;
      });
    });

    // ----- Picture: cut out a square and make it small before sending -----
    $("#file").addEventListener("change", () => busy($("#file"), async () => {
      const file = $("#file").files[0];
      if (!file) return say("");
      let photo;
      try {
        photo = await createImageBitmap(file);
      } catch {
        throw new Error("That file isn't a picture this browser can open.");
      }
      const side = Math.min(photo.width, photo.height);
      const canvas = document.createElement("canvas");
      canvas.width = canvas.height = 96;
      const pen = canvas.getContext("2d");
      pen.fillStyle = "white";
      pen.fillRect(0, 0, 96, 96);
      pen.drawImage(photo, (photo.width - side) / 2, (photo.height - side) / 2, side, side, 0, 0, 96, 96);
      const picture = canvas.toDataURL("image/jpeg", 0.8);
      await ask("picture", { picture });
      user.picture = picture;
      $("#picture").src = picture;
      $("#file").value = "";
      say("Picture saved!");
    }));

    // ----- Delete my account -----
    $("#remove-form").addEventListener("submit", (event) => {
      event.preventDefault();
      const form = event.target;
      busy(form.querySelector("button"), async () => {
        const proof = await scramble(user.username, form.password.value);
        await ask("remove", { proof });
        form.reset();
        setUser(null);
        go("home", "Your account is deleted.");
      });
    });

    // ----- Admin page -----
    async function drawPeople() {
      try {
        const { people } = await ask("people");
        $("#people").replaceChildren(...people.map((person) => {
          const item = document.createElement("li");
          const name = document.createElement("span");
          name.textContent = `${person.username}${person.admin ? " (admin)" : ""}, joined ${new Date(person.joined).toLocaleDateString()}`;
          item.append(name);
          if (person.username !== user.username) {
            const button = document.createElement("button");
            button.textContent = "Delete";
            button.setAttribute("aria-label", `Delete ${person.username}`);
            button.addEventListener("click", () => {
              if (button.textContent === "Delete") { button.textContent = "Really delete?"; return; }
              busy(button, async () => {
                await ask("removePerson", { username: person.username });
                await drawPeople();
                say(`${person.username} is deleted.`);
              });
            });
            item.append(button);
          }
          return item;
        }));
      } catch (error) {
        say(error.message);
      }
    }

    $("#logout").addEventListener("click", () => busy($("#logout"), async () => {
      try {
        await ask("logout");
      } finally {
        setUser(null);      // log out here, even without internet
        go("home", "You're logged out.");
      }
    }));

    // ----- Offline practice: does the script's job, but only in this browser -----
    function pretendScript({ action, token, username = "", proof, note, email, code, picture }) {
      const data = JSON.parse(localStorage.getItem("lesson-accounts-2")) ?? { users: {}, sessions: {} };
      const name = username.trim().toLowerCase();
      const me = data.sessions[token];
      const problem = (error) => ({ ok: false, error });
      let answer = { ok: true };
      if (action === "signup" || action === "login") {
        if (!/^[a-z][a-z0-9_]{2,19}$/.test(name)) return problem("Usernames need 3 to 20 letters, numbers or _, starting with a letter.");
        const exists = Object.hasOwn(data.users, name);
        if (action === "signup" && exists) return problem("That username is taken.");
        if (action === "login" && !(exists && data.users[name].proof === proof)) return problem("Wrong username or password.");
        // For practice, the first account is the admin
        if (action === "signup") data.users[name] = { proof, email, note: "", picture: "", joined: Date.now(), admin: Object.keys(data.users).length === 0 };
        answer.token = crypto.randomUUID();
        data.sessions[answer.token] = name;
      } else if (action === "logout") {
        delete data.sessions[token];
      } else if (action === "forgot") {
        const newCode = crypto.randomUUID().slice(0, 8).toUpperCase();
        if (Object.hasOwn(data.users, name)) data.users[name].code = newCode;
        answer.pretendEmail = `Pretend email: your code is ${newCode}`;
      } else if (action === "reset") {
        if (!Object.hasOwn(data.users, name) || !data.users[name].code || data.users[name].code !== code.trim().toUpperCase()) return problem("That code is wrong or too old.");
        data.users[name].proof = proof;
        delete data.users[name].code;
        answer.token = crypto.randomUUID();
        data.sessions = Object.fromEntries(Object.entries(data.sessions).filter(([, owner]) => owner !== name));
        data.sessions[answer.token] = name;
      } else if (!me || !Object.hasOwn(data.users, me)) {
        return problem("Please log in again.");
      } else if (action === "load") {
        const { note, admin, picture } = data.users[me];
        answer = { ok: true, username: me, note, admin, picture };
      } else if (action === "save") {
        data.users[me].note = note;
      } else if (action === "picture") {
        data.users[me].picture = picture;
      } else if (action === "remove") {
        if (data.users[me].proof !== proof) return problem("Wrong password.");
        delete data.users[me];
      } else if (!data.users[me].admin) {
        return problem("Only admins can do that.");
      } else if (action === "people") {
        answer.people = Object.entries(data.users).map(([username, { joined, admin }]) => ({ username, joined, admin }));
      } else if (action === "removePerson") {
        delete data.users[name];
      }
      localStorage.setItem("lesson-accounts-2", JSON.stringify(data));
      return answer;
    }

    // ----- Start: still logged in from before? -----
    show();
    if (sessionStorage.getItem("lesson-token-2")) {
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
1. Show the picture in the navbar.
2. Let admins write a message that everyone sees on Home.
3. Send a welcome email after signing up.

## Good to know
- **Emails come from your own address,** because the script runs as you. A normal Gmail account can email about 100 people a day this way.
- **Collect as little as you can.** You now have people's email addresses, so don't share the sheet, and don't use them for anything else.
- **Admins are powerful.** Use a long password for that account, and don't make more admins than you need.

## If something goes wrong
- **No email arrives:** look in the spam folder. Then check the **Email** cell in the sheet, and that you allowed email in step 3.
- **"Unknown action":** the old script is still online. Repeat step 3.
- **The picture doesn't work:** some phones make HEIC photos, which many browsers can't open. Save it as a JPEG first.
