# Grid: rows and columns
Make photo walls, calendars and whole page layouts.

## Flexbox or grid?
- **Flexbox** is for one direction: a row **or** a column.
- **Grid** is for both at once: rows **and** columns.

## Make columns
```css
.photos {
  display: grid;
  grid-template-columns: 1fr 1fr 1fr;
  gap: 10px;
}
```

**`fr`** means one share of the space. `1fr 2fr` makes the second column twice as wide. Children fill the grid from left to right, and new rows appear by themselves.

## Make one thing bigger
```css
.big {
  grid-column: span 2;   /* two columns wide */
  grid-row: span 2;      /* two rows tall */
}
```

## Try it

```html try
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Grid</title>
<style>
  body { margin: 0; padding: 20px; font-family: sans-serif; }
  .photos {
    display: grid;
    grid-template-columns: 1fr 1fr 1fr;
    grid-auto-rows: 90px;
    gap: 10px;
  }
  .photos div {
    display: flex;
    justify-content: center;
    align-items: center;
    background: #a8dadc;
    border-radius: 8px;
    font-size: 30px;
  }
  .photos .big {
    grid-column: span 2;
    grid-row: span 2;
    background: #f4a261;
  }
</style>
</head>
<body>
  <div class="photos">
    <div class="big">🏖️</div>
    <div>🐚</div>
    <div>🌴</div>
    <div>🐠</div>
    <div>⛵</div>
    <div>🦀</div>
  </div>
</body>
</html>
```

## Practice
1. Use four columns.
2. Make the first column twice as wide as the others.
3. Make the crab fill a whole row. Hint: `grid-column: 1 / -1` means "from the first line to the last".

<details>
<summary>Show the answers</summary>

```css
.photos { grid-template-columns: 2fr 1fr 1fr 1fr; }
.photos div:last-child { grid-column: 1 / -1; }
```

Put these lines **after** the others, so that they win.

</details>

## If something goes wrong
- **Everything is in one column:** `grid-template-columns` is missing.
- **There's an empty hole:** a big item didn't fit in the row. `grid-auto-flow: dense` lets smaller ones fill it.
