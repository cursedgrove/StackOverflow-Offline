# Final project: a dashboard
Put it all together: navbar, side panel, data, animation, saving and dark mode on one page.

## What you'll build
A money tracker. You add what you earned or spent, and it shows your balance and a chart. Your entries stay saved in your browser.

## How it fits together
| Part | Lesson it comes from |
|---|---|
| Top bar with a menu button | Navbar |
| Side panel that slides in | Side panel |
| Number cards | Cards and galleries |
| Form for adding entries | Forms and buttons |
| List and chart | Data: lists and tables |
| Entries that stay saved | Saving data |
| Growing bars | Animation |
| Light and dark | Colors and dark mode |

## Step 1: Decide what data you need
Everything on the page comes from one array:

```js
const entries = [
  { text: "Allowance", amount: 20 },
  { text: "Snacks", amount: -5 },
];
```

Money spent is a negative number, so adding everything up gives the balance.

## Step 2: Work out the totals
`reduce` goes through a list and builds up one result:

```js
const balance = entries.reduce((total, entry) => total + entry.amount, 0);
```

## Step 3: Draw a chart without a library
Each bar is a `<div>` whose width is a percentage of the biggest amount:

```js
bar.style.width = `${(Math.abs(entry.amount) / biggest) * 100}%`;
```

## Step 4: Read the finished code
Before changing anything, find each part from the table above in the code below. Then change one thing at a time.

## Try it

```html try
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Money tracker</title>
<style>
  :root { --bg: #f2f4f7; --card: white; --text: #222; --bar: #1f3a5f; --good: #2e7d32; --bad: #c62828; }
  :root[data-theme="dark"] { --bg: #16181d; --card: #252932; --text: #eee; --bar: #0f1a2b; --good: #81c784; --bad: #ef9a9a; }
  * { box-sizing: border-box; }
  body { margin: 0; font-family: system-ui, sans-serif; background: var(--bg); color: var(--text); }
  button, input { font: inherit; padding: 8px 12px; }

  /* Top bar */
  .navbar { position: sticky; top: 0; display: flex; align-items: center; gap: 16px; padding: 12px 20px; background: var(--bar); color: white; }

  /* Side panel */
  .panel { position: fixed; inset: 0 auto 0 0; width: 240px; padding: 20px; background: var(--card); box-shadow: 0 0 30px rgb(0 0 0 / 40%); transform: translateX(-110%); transition: transform 0.3s; z-index: 2; display: grid; gap: 12px; align-content: start; }
  .panel.open { transform: none; }

  /* Content */
  main { max-width: 800px; margin: auto; padding: 20px; display: grid; gap: 16px; }
  .cards { display: grid; grid-template-columns: repeat(auto-fit, minmax(140px, 1fr)); gap: 16px; }
  .card { background: var(--card); padding: 16px; border-radius: 12px; }
  .number { font-size: 1.6rem; font-weight: bold; }
  form { display: flex; flex-wrap: wrap; gap: 8px; }
  form input { flex: 1 1 120px; min-width: 0; }

  /* Chart */
  .entry { display: grid; grid-template-columns: 110px 1fr 70px auto; gap: 10px; align-items: center; padding: 6px 0; }
  .entry span { overflow-wrap: anywhere; }
  .fill { height: 18px; border-radius: 4px; background: var(--good); animation: grow 0.5s; transform-origin: left; }
  .fill.spent { background: var(--bad); }
  @keyframes grow { from { transform: scaleX(0); } }
  @media (prefers-reduced-motion: reduce) { * { animation: none !important; transition: none !important; } }
</style>
</head>
<body>
  <nav class="navbar">
    <button id="menu" aria-expanded="false" aria-controls="panel">☰ Menu</button>
    <strong>Money tracker</strong>
  </nav>

  <aside class="panel" id="panel" inert>
    <button id="close">✕ Close</button>
    <button id="theme">Switch light/dark</button>
    <button id="clear">Delete all entries</button>
  </aside>

  <main>
    <div class="cards">
      <div class="card">Balance<div class="number" id="balance"></div></div>
      <div class="card">Earned<div class="number" id="earned"></div></div>
      <div class="card">Spent<div class="number" id="spent"></div></div>
    </div>

    <form class="card" id="form">
      <input id="text" aria-label="What was it?" placeholder="What was it?" required>
      <input id="amount" type="number" step="0.01" aria-label="Amount" placeholder="Amount (-5 if spent)" required>
      <button>Add</button>
    </form>

    <div class="card" id="list"></div>
  </main>

  <script>
    const $ = (selector) => document.querySelector(selector);
    const money = (number) => number.toLocaleString("en-US", { style: "currency", currency: "USD" });

    // ----- Data -----
    let entries = JSON.parse(localStorage.getItem("lesson-money")) ?? [
      { text: "Allowance", amount: 20 },
      { text: "Snacks", amount: -5 },
      { text: "Mowed lawn", amount: 15 },
    ];

    function update() {
      localStorage.setItem("lesson-money", JSON.stringify(entries));
      draw();
    }

    // ----- Show the data -----
    function draw() {
      const sum = (list) => list.reduce((total, entry) => total + entry.amount, 0);
      $("#balance").textContent = money(sum(entries));
      $("#earned").textContent = money(sum(entries.filter((entry) => entry.amount > 0)));
      $("#spent").textContent = money(-sum(entries.filter((entry) => entry.amount < 0)) || 0);

      const biggest = Math.max(1, ...entries.map((entry) => Math.abs(entry.amount)));
      $("#list").replaceChildren();
      if (entries.length === 0) $("#list").textContent = "Nothing here yet. Add your first entry above.";

      entries.forEach((entry, index) => {
        const row = document.createElement("div");
        const name = document.createElement("span");
        const track = document.createElement("div");
        const fill = document.createElement("div");
        const amount = document.createElement("span");
        const remove = document.createElement("button");

        row.className = "entry";
        name.textContent = entry.text;
        amount.textContent = money(entry.amount);
        fill.className = entry.amount < 0 ? "fill spent" : "fill";
        fill.style.width = `${(Math.abs(entry.amount) / biggest) * 100}%`;
        remove.textContent = "✕";
        remove.setAttribute("aria-label", `Delete ${entry.text}`);
        remove.addEventListener("click", () => {
          entries.splice(index, 1);
          update();
        });

        track.append(fill);
        row.append(name, track, amount, remove);
        $("#list").append(row);
      });
    }

    // ----- Form -----
    $("#form").addEventListener("submit", (event) => {
      event.preventDefault();
      entries.push({ text: $("#text").value, amount: Number($("#amount").value) });
      $("#form").reset();
      update();
    });

    // ----- Side panel -----
    function setPanel(isOpen) {
      $("#panel").classList.toggle("open", isOpen);
      $("#panel").inert = !isOpen;
      $("#menu").setAttribute("aria-expanded", isOpen);
    }
    $("#menu").addEventListener("click", () => setPanel(true));
    $("#close").addEventListener("click", () => setPanel(false));
    document.addEventListener("keydown", (event) => {
      if (event.key === "Escape") setPanel(false);
    });
    $("#clear").addEventListener("click", () => {
      entries = [];
      update();
      setPanel(false);
    });

    // ----- Theme -----
    const root = document.documentElement;
    root.dataset.theme = localStorage.getItem("lesson-theme") ?? "light";
    $("#theme").addEventListener("click", () => {
      root.dataset.theme = root.dataset.theme === "dark" ? "light" : "dark";
      localStorage.setItem("lesson-theme", root.dataset.theme);
    });

    draw();
  </script>
</body>
</html>
```

## Make it your own
1. Add a date to each entry.
2. Add a search box that filters the list.
3. Ask "Are you sure?" with a popup before deleting everything.
4. Change it into something else: a homework planner, a workout log or a reading list. Only the data and the labels need to change.
