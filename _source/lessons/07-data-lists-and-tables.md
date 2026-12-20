# Data: lists and tables
Keep information in JavaScript, then show it, search it and sort it.

## What you'll learn
- Arrays and objects
- Building page content from data
- `filter` and `sort`

## Step 1: Describe your data
An **object** `{ }` describes one thing. An **array** `[ ]` holds many things.

```js
const games = [
  { name: "Chess",  players: 2, year: 1475 },
  { name: "Tetris", players: 1, year: 1985 },
];

games[0].name   // "Chess" (counting starts at 0)
games.length    // 2
```

## Step 2: Show it
Make one table row for each item:

```js
for (const game of games) {
  const row = table.insertRow();
  row.insertCell().textContent = game.name;
  row.insertCell().textContent = game.players;
}
```

Use `textContent`, not `innerHTML`, for information that people typed. With `innerHTML`, someone could type code that runs on your page.

## Step 3: Search it
`filter` keeps only the items that pass a test:

```js
const found = games.filter((game) => game.name.toLowerCase().includes("ch"));
```

## Step 4: Sort it
```js
const byYear = games.toSorted((a, b) => a.year - b.year);             // numbers
const byName = games.toSorted((a, b) => a.name.localeCompare(b.name)); // words
```

`toSorted` gives you a new sorted copy and leaves the original alone.

## Step 5: One function draws everything
Keep the data in variables, and have one `draw()` function rebuild the table from it. When anything changes, call `draw()` again. Frameworks like React are built around the same idea.

## Try it
Type in the box, and click the column names to sort.

```html try
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Data table</title>
<style>
  body { margin: 0; padding: 20px; font-family: system-ui, sans-serif; }
  input { font: inherit; padding: 8px; width: 100%; box-sizing: border-box; margin: 6px 0 12px; }
  table { border-collapse: collapse; width: 100%; }
  th, td { text-align: left; padding: 8px; border-bottom: 1px solid #ccc; }
  th button { font: inherit; font-weight: bold; border: 0; background: none; color: inherit; cursor: pointer; padding: 0; }
</style>
</head>
<body>
  <label for="search">Search games</label>
  <input id="search">
  <table>
    <thead>
      <tr>
        <th><button data-sort="name">Name</button></th>
        <th><button data-sort="players">Players</button></th>
        <th><button data-sort="year">Year</button></th>
      </tr>
    </thead>
    <tbody id="rows"></tbody>
  </table>
  <p id="count"></p>

  <script>
    const games = [
      { name: "Chess", players: 2, year: 1475 },
      { name: "Tetris", players: 1, year: 1985 },
      { name: "Monopoly", players: 8, year: 1935 },
      { name: "Pong", players: 2, year: 1972 },
      { name: "Scrabble", players: 4, year: 1938 },
    ];
    const search = document.querySelector("#search");
    const rows = document.querySelector("#rows");
    const count = document.querySelector("#count");
    let sortBy = "name";

    function draw() {
      const text = search.value.toLowerCase();
      const found = games
        .filter((game) => game.name.toLowerCase().includes(text))
        .toSorted((a, b) =>
          sortBy === "name" ? a.name.localeCompare(b.name) : a[sortBy] - b[sortBy]
        );

      rows.replaceChildren();          // empty the table
      for (const game of found) {
        const row = rows.insertRow();
        row.insertCell().textContent = game.name;
        row.insertCell().textContent = game.players;
        row.insertCell().textContent = game.year;
      }
      count.textContent = `${found.length} of ${games.length} games`;
    }

    search.addEventListener("input", draw);
    for (const button of document.querySelectorAll("[data-sort]")) {
      button.addEventListener("click", () => {
        sortBy = button.dataset.sort;
        draw();
      });
    }
    draw();
  </script>
</body>
</html>
```

## Practice
1. Add three games of your own.
2. Add a "Rating" column.
3. Clicking the same column twice should reverse the order. Hint: remember the direction in a variable.

## If something goes wrong
- **"Cannot read properties of undefined":** you asked for an item that doesn't exist, like `games[99].name`.
- **Numbers sort strangely (1, 10, 2):** they're being sorted as words. Use `a - b`.
