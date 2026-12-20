# Big tables: sort, search and pages
Make a long list easy to use: click a heading to sort, type to search, and go through it page by page.

## What you'll learn
- Sorting by any column, in both directions
- Showing a few rows at a time
- Keeping sorting, searching and pages working together

The [Data: lists and tables](07-data-lists-and-tables.html) lesson covers the basics of sorting and searching.

## Step 1: Remember what the person chose
Three values describe everything about the view:

```js
let sortBy = "name";
let ascending = true;
let page = 0;        // the first page is 0
```

Clicks only change these values and then call `draw()`.

## Step 2: Search, then sort, then cut
The order matters. If you cut out a page first, you'd only search that page.

```js
const found = animals.filter((animal) => animal.name.toLowerCase().includes(words));
found.sort((a, b) => compare(a[sortBy], b[sortBy]) * (ascending ? 1 : -1));
const visible = found.slice(page * pageSize, (page + 1) * pageSize);
```

## Step 3: Compare text and numbers
Numbers can be subtracted. Text needs `localeCompare`, which handles capital letters and accents:

```js
const compare = (a, b) => typeof a === "number" ? a - b : a.localeCompare(b);
```

## Step 4: Use real buttons in the headings
A `<button>` inside the `<th>` works with a keyboard. `aria-sort` tells screen readers which column is sorted, and CSS can use it to draw the arrow:

```css
[aria-sort="ascending"] button::after { content: " ▲"; }
```

## Try it

```html try
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Big table</title>
<style>
  body { margin: 0; padding: 20px; font-family: system-ui, sans-serif; }
  input, .pages button { font: inherit; padding: 8px 12px; }
  table { border-collapse: collapse; margin: 14px 0; width: 100%; max-width: 480px; }
  th, td { border-bottom: 1px solid #ddd; padding: 8px 12px; text-align: left; }
  th { padding: 0; background: #1f3a5f; }
  th button { font: inherit; font-weight: bold; width: 100%; padding: 10px 12px; text-align: left; background: none; color: white; border: 0; cursor: pointer; }
  [aria-sort="ascending"] button::after { content: " ▲"; }
  [aria-sort="descending"] button::after { content: " ▼"; }
</style>
</head>
<body>
  <input id="search" type="search" placeholder="Search animals" aria-label="Search animals">
  <table>
    <thead>
      <tr>
        <th><button data-sort="name">Name</button></th>
        <th><button data-sort="speed">Speed (km/h)</button></th>
        <th><button data-sort="lives">Lives in</button></th>
      </tr>
    </thead>
    <tbody id="rows"></tbody>
  </table>
  <div class="pages">
    <button id="back">← Back</button>
    <span id="where" role="status"></span>
    <button id="next">Next →</button>
  </div>

  <script>
    // Speeds are rough
    const animals = [
      ["Cheetah", 100, "Africa"], ["Lion", 80, "Africa"], ["Horse", 70, "Worldwide"],
      ["Kangaroo", 70, "Australia"], ["Zebra", 65, "Africa"], ["Ostrich", 70, "Africa"],
      ["Hare", 70, "Europe"], ["Grizzly bear", 55, "North America"], ["Giraffe", 60, "Africa"],
      ["Elephant", 40, "Africa"], ["Emu", 50, "Australia"], ["Cat", 48, "Worldwide"],
      ["Squirrel", 20, "Worldwide"], ["Chicken", 14, "Worldwide"], ["Koala", 30, "Australia"],
    ].map(([name, speed, lives]) => ({ name, speed, lives }));

    const pageSize = 5;
    let sortBy = "name";
    let ascending = true;
    let page = 0;

    const $ = (selector) => document.querySelector(selector);
    const compare = (a, b) => typeof a === "number" ? a - b : a.localeCompare(b);

    function draw() {
      const words = $("#search").value.trim().toLowerCase();
      const found = animals.filter((animal) => `${animal.name} ${animal.lives}`.toLowerCase().includes(words));
      found.sort((a, b) => compare(a[sortBy], b[sortBy]) * (ascending ? 1 : -1));

      const lastPage = Math.max(0, Math.ceil(found.length / pageSize) - 1);
      page = Math.min(page, lastPage);
      const visible = found.slice(page * pageSize, (page + 1) * pageSize);

      $("#rows").replaceChildren(...visible.map((animal) => {
        const row = document.createElement("tr");
        for (const text of [animal.name, animal.speed, animal.lives]) {
          const cell = document.createElement("td");
          cell.textContent = text;
          row.append(cell);
        }
        return row;
      }));

      for (const button of document.querySelectorAll("[data-sort]")) {
        const heading = button.parentElement;
        if (button.dataset.sort === sortBy) heading.setAttribute("aria-sort", ascending ? "ascending" : "descending");
        else heading.removeAttribute("aria-sort");
      }
      $("#where").textContent = found.length ? `Page ${page + 1} of ${lastPage + 1}` : "Nothing found";
      $("#back").disabled = page === 0;
      $("#next").disabled = page === lastPage;
    }

    for (const button of document.querySelectorAll("[data-sort]")) {
      button.addEventListener("click", () => {
        ascending = button.dataset.sort === sortBy ? !ascending : true;
        sortBy = button.dataset.sort;
        page = 0;
        draw();
      });
    }
    $("#search").addEventListener("input", () => { page = 0; draw(); });
    $("#back").addEventListener("click", () => { page--; draw(); });
    $("#next").addEventListener("click", () => { page++; draw(); });
    draw();
  </script>
</body>
</html>
```

## Practice
1. Show 10 rows on each page.
2. Add a **Weight** column that can be sorted.
3. Add a menu that lets people pick how many rows they see.

## If something goes wrong
- **Numbers sort as 100, 14, 20:** they're stored as text. Use `20`, not `"20"`.
- **You get an empty page after searching:** go back to page 0 whenever the search changes.
