# Project: a club page with your login
Make a page for a club or class, where members say which events they're coming to.

## What you'll build
- **Everyone** sees the events and how many people are coming.
- **Members** log in, click **I'm coming**, and see who else is.
- **Admins** add and delete events.

It uses the accounts from [Login extras](67-project-login-extras.html), so do that lesson first.

## Step 1: Decide who can do what
Make this list before you write any code:

| Action | Who |
|---|---|
| See events and numbers | Everyone |
| See names, say "I'm coming" | Members |
| Add and delete events | Admins |

Each line becomes a check **in the script**. The page only hides buttons that wouldn't work anyway.

## Step 2: Add this to your script
Open **Extensions > Apps Script** in your sheet. Paste this at the **end**, under everything else:

```js
// ----- Events -----
// The Events tab: Id, Title, Date, Going (usernames with commas between them)
function eventsTable() {
  const file = SpreadsheetApp.getActiveSpreadsheet();
  let sheet = file.getSheetByName("Events");
  if (!sheet) {
    sheet = file.insertSheet("Events");
    sheet.appendRow(["Id", "Title", "Date", "Going"]);
  }
  return sheet;
}

const names = (cell) => String(cell).split(",").filter(Boolean);

function events({ token }) {
  let me = null;
  try {
    me = whoIs(token).cells[0];
  } catch (error) {
    // Not logged in. That's fine, but they don't get to see names.
  }
  const rows = eventsTable().getDataRange().getValues().slice(1);
  return {
    events: rows.map(([id, title, date, cell]) => {
      const going = names(cell);
      return { id, title, date, count: going.length, mine: going.includes(me), going: me ? going : [] };
    }),
  };
}

function going({ token, id }) {
  const me = whoIs(token).cells[0];
  eventsTable();   // makes the tab if it isn't there yet
  const event = find("Events", String(id));
  if (!event) throw new Error("That event is gone.");
  const list = names(event.cells[3]);
  const next = list.includes(me) ? list.filter((name) => name !== me) : [...list, me];
  eventsTable().getRange(event.row, 4).setValue(text(next.join(",")));
  return {};
}

function addEvent({ token, title, date }) {
  checkAdmin(token);
  title = String(title || "").trim();
  if (!title || title.length > 100) throw new Error("Titles need 1 to 100 characters.");
  if (!/^\d{4}-\d{2}-\d{2}$/.test(date || "")) throw new Error("Pick a date.");
  eventsTable().appendRow([text(Utilities.getUuid()), text(title), text(date), ""]);
  return {};
}

function removeEvent({ token, id }) {
  checkAdmin(token);
  eventsTable();
  const event = find("Events", String(id));
  if (event) eventsTable().deleteRow(event.row);
  return {};
}
```

## Step 3: Let the page use it
At the top of `doPost`, find `["people", people]` and add the four new actions before it:

```js
["events", events], ["going", going], ["addEvent", addEvent], ["removeEvent", removeEvent],
["people", people], ["removePerson", removePerson]]);
```

Then choose **Deploy > Manage deployments**, click the pencil, pick **New version** and click **Deploy**.

## Step 4: Use the same address
Put your web app address in `scriptLink` below. People log in with the account they already have. Keep `"my-site:"` the same as in your login page, or the passwords won't match.

## Try it
Without a link, this is pretend. Log in as `member` or `admin`, with any password.

```html try
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Chess club</title>
<style>
  * { box-sizing: border-box; }
  body { margin: 0; font-family: system-ui, sans-serif; background: #f3efe7; color: #2b2320; }
  header { padding: 36px 20px; text-align: center; background: #4a3728; color: white; }
  header h1 { margin: 0; }
  main { max-width: 600px; margin: auto; padding: 20px; }
  .event { display: flex; gap: 16px; align-items: center; margin: 12px 0; padding: 16px; border-radius: 12px; background: white; }
  .event .day { width: 64px; text-align: center; font-weight: bold; color: #8a5a2b; }
  .event .about { flex: 1; min-width: 0; overflow-wrap: anywhere; }
  .event h3, .event p { margin: 0; }
  button, input { font: inherit; padding: 8px 12px; }
  button.yes { background: #2e7d32; color: white; border: 0; border-radius: 6px; }
  form { display: flex; flex-wrap: wrap; gap: 8px; margin: 12px 0; }
  form input { flex: 1 1 140px; min-width: 0; }
  #status { min-height: 1.5em; font-weight: bold; }
  [hidden] { display: none !important; }
</style>
</head>
<body>
  <header>
    <h1>♞ Chess club</h1>
    <p>Everyone is welcome, also beginners.</p>
  </header>
  <main>
    <p id="status" role="status"></p>
    <h2>Events</h2>
    <div id="events"></div>

    <form id="new-event" hidden>
      <input name="title" aria-label="Event" placeholder="New event" maxlength="100" required>
      <input name="date" type="date" aria-label="Date" required>
      <button>Add</button>
    </form>

    <h2>Members</h2>
    <form id="login">
      <input name="username" aria-label="Username" placeholder="Username" autocomplete="username" required>
      <input name="password" type="password" aria-label="Password" placeholder="Password" autocomplete="current-password" required>
      <button>Log in</button>
    </form>
    <p id="hello" hidden>Hi, <strong id="who"></strong>! <button id="logout">Log out</button></p>
  </main>

  <script>
    const scriptLink = ""; // paste your web app address here (it ends in /exec)

    const $ = (selector) => document.querySelector(selector);
    const say = (text) => { $("#status").textContent = text; };
    let user = null;

    async function ask(action, data = {}) {
      const token = sessionStorage.getItem("lesson-club-token") ?? "";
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

    // The same as on your login page
    async function scramble(username, password) {
      const bytes = (text) => new TextEncoder().encode(text);
      const key = await crypto.subtle.importKey("raw", bytes(password), "PBKDF2", false, ["deriveBits"]);
      const salt = bytes("my-site:" + username.trim().toLowerCase());
      const bits = await crypto.subtle.deriveBits({ name: "PBKDF2", hash: "SHA-256", salt, iterations: 600000 }, key, 256);
      return Array.from(new Uint8Array(bits), (byte) => byte.toString(16).padStart(2, "0")).join("");
    }

    // ----- Show everything -----
    const make = (tag, text = "", className = "") => {
      const element = document.createElement(tag);
      element.textContent = text;
      element.className = className;
      return element;
    };

    function drawEvent(event) {
      const date = new Date(event.date + "T00:00").toLocaleDateString("en-US", { month: "short", day: "numeric" });
      const about = make("div", "", "about");
      about.append(make("h3", event.title), make("p", `${event.count} coming${event.going.length ? ": " + event.going.join(", ") : ""}`));
      const row = make("article", "", "event");
      row.append(make("div", date, "day"), about);

      if (user) {
        const button = make("button", event.mine ? "✔ I'm coming" : "I'm coming", event.mine ? "yes" : "");
        button.setAttribute("aria-pressed", event.mine);
        button.addEventListener("click", () => change(button, "going", { id: event.id }));
        row.append(button);
      }
      if (user?.admin) {
        const button = make("button", "✕");
        button.setAttribute("aria-label", `Delete ${event.title}`);
        button.addEventListener("click", () => change(button, "removeEvent", { id: event.id }));
        row.append(button);
      }
      return row;
    }

    async function draw() {
      const { events } = await ask("events");
      events.sort((a, b) => a.date.localeCompare(b.date));
      $("#events").replaceChildren(...events.map(drawEvent));
      if (events.length === 0) $("#events").textContent = "Nothing planned yet.";
      $("#new-event").hidden = !user?.admin;
      $("#login").hidden = Boolean(user);
      $("#hello").hidden = !user;
      $("#who").textContent = user?.username ?? "";
    }

    // ----- Do things -----
    async function attempt(button, work) {
      if (button) button.disabled = true;
      say("One moment…");
      try {
        await work();
        say("");
      } catch (error) {
        if (error.message === "Please log in again.") {
          forgetLogin();
          await draw().catch(() => {});
        }
        say(error.message);
      }
      if (button) button.disabled = false;
    }
    const change = (button, action, data) => attempt(button, async () => {
      await ask(action, data);
      await draw();
    });
    function forgetLogin() {
      user = null;
      sessionStorage.removeItem("lesson-club-token");
    }

    $("#login").addEventListener("submit", (event) => {
      event.preventDefault();
      const form = event.target;
      attempt(form.querySelector("button"), async () => {
        const username = form.username.value;
        const proof = await scramble(username, form.password.value);
        const { token } = await ask("login", { username, proof });
        sessionStorage.setItem("lesson-club-token", token);
        user = await ask("load");
        form.reset();
        await draw();
      });
    });

    $("#new-event").addEventListener("submit", (event) => {
      event.preventDefault();
      const form = event.target;
      attempt(form.querySelector("button"), async () => {
        await ask("addEvent", { title: form.title.value, date: form.date.value });
        form.reset();
        await draw();
      });
    });

    $("#logout").addEventListener("click", () => attempt($("#logout"), async () => {
      try {
        await ask("logout");
      } finally {
        forgetLogin();
        await draw();
      }
    }));

    // ----- Only for the preview -----
    let list = [
      { id: "1", title: "Practice night", date: "2027-01-08", going: ["ana", "lee"] },
      { id: "2", title: "Winter tournament", date: "2027-01-23", going: ["ana"] },
    ];
    function pretendScript({ action, token, username = "", id, title, date }) {
      const me = ["member", "admin"].includes(token) ? token : null;
      const event = list.find((item) => item.id === id);
      if (action === "events") {
        return { ok: true, events: list.map((item) => ({ ...item, count: item.going.length, mine: item.going.includes(me), going: me ? item.going : [] })) };
      }
      if (action === "login") {
        const name = username.trim().toLowerCase();
        return ["member", "admin"].includes(name) ? { ok: true, token: name } : { ok: false, error: "Here, log in as member or admin." };
      }
      if (action === "logout") return { ok: true };
      if (!me) return { ok: false, error: "Please log in again." };
      if (action === "load") return { ok: true, username: me, admin: me === "admin" };
      if (action === "going" && event) event.going = event.going.includes(me) ? event.going.filter((name) => name !== me) : [...event.going, me];
      if (action === "addEvent") list.push({ id: String(Math.random()), title, date, going: [] });
      if (action === "removeEvent") list = list.filter((item) => item !== event);
      return { ok: true };
    }

    // ----- Start -----
    attempt(null, async () => {
      if (sessionStorage.getItem("lesson-club-token")) user = await ask("load");
      await draw();
    });
  </script>
</body>
</html>
```

## Make it your own
1. Change the name, the colors and the text at the top.
2. Hide events that are already over.
3. Add a place and a time to each event. You need two more columns.
4. Add a news part that only admins can write in.
5. Link to your login page, so new people can sign up.

## Good to know
- **Members can see each other's usernames.** Tell people that before they sign up.
- **If someone deletes their account,** their name stays in the events. You can remove it in the sheet.
- **For a class with children,** ask the school first. There are often rules about putting names online.
