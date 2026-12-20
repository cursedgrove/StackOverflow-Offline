# Project: a calendar
Build a month calendar where you click a day to add events.

## What you'll build
A calendar for any month. Your events stay saved in your browser.

## Step 1: Find out where the month starts
JavaScript counts months from **0**, so January is 0 and December is 11.

```js
const first = new Date(year, month, 1);
first.getDay();     // 0 is Sunday, 6 is Saturday
```

If the 1st is a Wednesday, the grid begins three days earlier. `Date` works this out for you, because day `-2` of a month just means a few days before it:

```js
const start = new Date(year, month, 1 - first.getDay());
```

## Step 2: Draw six weeks
Six rows of seven days fit every month, so always draw 42 boxes. CSS grid makes the weeks:

```css
.days { display: grid; grid-template-columns: repeat(7, 1fr); }
```

## Step 3: Give each day a key
Events are stored by date, like `"2026-12-25"`. `padStart` adds the missing zero:

```js
const key = (date) =>
  `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, "0")}-${String(date.getDate()).padStart(2, "0")}`;
```

Don't use `toISOString()` for this. It uses London's winter time, so it can give you the wrong day.

## Step 4: Add events in a popup
The [Popup window](11-popup.html) lesson explains `<dialog>`. This one lists the day's events and has a small form.

## Try it

```html try
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Calendar</title>
<style>
  * { box-sizing: border-box; }
  body { margin: 0; padding: 16px; font-family: system-ui, sans-serif; color: #222; }
  button, input { font: inherit; padding: 8px 12px; }
  .top { display: flex; align-items: center; gap: 8px; }
  .top h1 { flex: 1; font-size: 1.3rem; }
  .names, .days { display: grid; grid-template-columns: repeat(7, minmax(0, 1fr)); gap: 4px; }
  .names { text-align: center; font-weight: bold; margin-bottom: 4px; }
  .day { display: block; min-height: 70px; padding: 6px; text-align: left; vertical-align: top; border: 1px solid #ccc; border-radius: 8px; background: white; color: #222; cursor: pointer; overflow: hidden; }
  .day.other { background: #f1f2f4; color: #666; }
  .day.today { border: 2px solid #1f5fbf; font-weight: bold; }
  .event { display: block; margin-top: 3px; padding: 1px 5px; border-radius: 4px; background: #1f5fbf; color: white; font-size: 0.75rem; font-weight: normal; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
  dialog { border: 0; border-radius: 12px; padding: 20px; width: min(360px, 90vw); }
  dialog::backdrop { background: rgb(0 0 0 / 50%); }
  dialog li { margin: 8px 0; overflow-wrap: anywhere; }
  form { display: flex; gap: 8px; margin: 12px 0; }
  form input { flex: 1; min-width: 0; }
</style>
</head>
<body>
  <div class="top">
    <button id="previous" aria-label="Previous month">←</button>
    <h1 id="title" aria-live="polite"></h1>
    <button id="today">Today</button>
    <button id="next" aria-label="Next month">→</button>
  </div>
  <div class="names" aria-hidden="true"><span>S</span><span>M</span><span>T</span><span>W</span><span>T</span><span>F</span><span>S</span></div>
  <div class="days" id="days"></div>

  <dialog id="popup" aria-labelledby="popup-title">
    <h2 id="popup-title"></h2>
    <ul id="events"></ul>
    <form id="form">
      <input id="text" aria-label="New event" placeholder="New event" maxlength="100" required>
      <button>Add</button>
    </form>
    <button id="close">Close</button>
  </dialog>

  <script>
    const $ = (selector) => document.querySelector(selector);
    const key = (date) =>
      `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, "0")}-${String(date.getDate()).padStart(2, "0")}`;
    const longDate = (date) => date.toLocaleDateString("en-US", { weekday: "long", month: "long", day: "numeric" });

    // Looks like { "2026-12-25": ["Dinner at 6"] }
    const events = JSON.parse(localStorage.getItem("lesson-calendar")) ?? {};
    const now = new Date();
    let year = now.getFullYear();
    let month = now.getMonth();
    let chosen = null;      // the day that is open in the popup

    function draw() {
      const first = new Date(year, month, 1);
      $("#title").textContent = first.toLocaleDateString("en-US", { month: "long", year: "numeric" });

      const boxes = [];
      for (let i = 0; i < 42; i++) {
        const date = new Date(year, month, 1 - first.getDay() + i);
        const list = events[key(date)] ?? [];
        const box = document.createElement("button");
        box.className = "day";
        box.dataset.date = key(date);
        box.classList.toggle("other", date.getMonth() !== month);
        box.classList.toggle("today", key(date) === key(new Date()));
        box.setAttribute("aria-label", `${longDate(date)}, ${list.length} events`);
        box.append(date.getDate());
        for (const text of list.slice(0, 2)) {
          const label = document.createElement("span");
          label.className = "event";
          label.textContent = text;
          box.append(label);
        }
        if (list.length > 2) box.append(`+${list.length - 2} more`);
        box.addEventListener("click", () => open(date));
        boxes.push(box);
      }
      $("#days").replaceChildren(...boxes);
    }

    function move(months) {
      const date = new Date(year, month + months, 1);   // also handles a new year
      year = date.getFullYear();
      month = date.getMonth();
      draw();
    }

    function open(date) {
      chosen = key(date);
      $("#popup-title").textContent = longDate(date);
      drawEvents();
      $("#popup").showModal();
      $("#text").focus();
    }

    function drawEvents() {
      const list = events[chosen] ?? [];
      $("#events").replaceChildren(...list.map((text, index) => {
        const item = document.createElement("li");
        const remove = document.createElement("button");
        remove.textContent = "✕";
        remove.setAttribute("aria-label", `Delete ${text}`);
        remove.addEventListener("click", () => {
          list.splice(index, 1);
          if (list.length === 0) delete events[chosen];
          save();
        });
        item.append(`${text} `, remove);
        return item;
      }));
    }

    function save() {
      localStorage.setItem("lesson-calendar", JSON.stringify(events));
      drawEvents();
      draw();
    }

    $("#form").addEventListener("submit", (event) => {
      event.preventDefault();
      const text = $("#text").value.trim();
      if (!text) return;
      (events[chosen] ??= []).push(text);
      $("#form").reset();
      save();
    });
    $("#close").addEventListener("click", () => $("#popup").close());
    $("#previous").addEventListener("click", () => move(-1));
    $("#next").addEventListener("click", () => move(1));
    $("#today").addEventListener("click", () => {
      year = new Date().getFullYear();
      month = new Date().getMonth();
      draw();
    });
    draw();
  </script>
</body>
</html>
```

## Make it your own
1. Start the week on Monday. Hint: use `(first.getDay() + 6) % 7`, and move the first letter to the end.
2. Give events a time and sort them by it.
3. Let people pick a color for each event.
4. Make birthdays repeat every year.

## If something goes wrong
- **It shows the wrong month:** months start at 0, so `new Date(2026, 12, 1)` is January **2027**.
- **Events are gone:** they're saved in one browser on one computer. Private windows forget them.
