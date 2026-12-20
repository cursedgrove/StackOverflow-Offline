# Drag and drop
Build a task board where cards move between columns.

## What you'll learn
- The drag events built into the browser
- Giving people another way to do it, without dragging

## Step 1: Make something draggable
```html
<div class="card" draggable="true">Buy milk</div>
```

## Step 2: Know the four events
| Event | Happens on | When |
|---|---|---|
| `dragstart` | The card | You pick it up |
| `dragover` | The column | You move over it |
| `drop` | The column | You let go |
| `dragend` | The card | It's finished, dropped or not |

## Step 3: Remember the card
```js
let dragged = null;
card.addEventListener("dragstart", () => { dragged = card; });
card.addEventListener("dragend", () => { dragged = null; });
```

## Step 4: Allow the drop
Browsers refuse drops by default. `preventDefault` in `dragover` says "yes, you can drop here":

```js
column.addEventListener("dragover", (event) => event.preventDefault());

column.addEventListener("drop", (event) => {
  event.preventDefault();
  column.append(dragged);   // moves the card
});
```

`append` **moves** a card that's already on the page. It doesn't make a copy.

## Step 5: Add buttons too
Built-in dragging doesn't work with a keyboard, and it's unreliable on phones. The finished board has a ▶ button on every card that does the same job.

## Try it

```html try
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Task board</title>
<style>
  * { box-sizing: border-box; }
  body { font-family: system-ui, sans-serif; padding: 20px; color: #222; background: white; }
  .board { display: grid; grid-template-columns: repeat(3, 1fr); gap: 12px; }
  .column { background: #e8eef5; border-radius: 10px; padding: 10px; min-height: 260px; border: 2px dashed transparent; }
  .column.over { border-color: royalblue; background: #d6e4f7; }
  .column h2 { font-size: 1rem; margin: 4px 0 10px; }
  .card {
    display: flex; justify-content: space-between; align-items: center; gap: 6px;
    background: white; padding: 10px; margin-bottom: 8px; border-radius: 8px;
    cursor: grab; box-shadow: 0 1px 3px rgb(0 0 0 / 20%);
  }
  .card.dragging { opacity: 0.4; }
  .card button { border: 0; background: #e8eef5; border-radius: 6px; padding: 6px 8px; cursor: pointer; }
</style>
</head>
<body>
  <div class="board">
    <section class="column"><h2>To do</h2></section>
    <section class="column"><h2>Doing</h2></section>
    <section class="column"><h2>Done</h2></section>
  </div>

  <script>
    const columns = [...document.querySelectorAll(".column")];
    let dragged = null;

    function addCard(text, column) {
      const card = document.createElement("div");
      const move = document.createElement("button");
      card.className = "card";
      card.draggable = true;
      card.append(text, move);
      move.textContent = "▶";
      move.setAttribute("aria-label", `Move ${text} to the next column`);

      card.addEventListener("dragstart", () => {
        dragged = card;
        card.classList.add("dragging");
      });
      card.addEventListener("dragend", () => {
        dragged = null;
        card.classList.remove("dragging");
      });

      // The same move, without dragging
      move.addEventListener("click", () => {
        const next = (columns.indexOf(card.parentElement) + 1) % columns.length;
        columns[next].append(card);
        move.focus();
      });

      column.append(card);
    }

    for (const column of columns) {
      column.addEventListener("dragover", (event) => {
        event.preventDefault();          // allow dropping here
        column.classList.add("over");
      });
      column.addEventListener("dragleave", () => column.classList.remove("over"));
      column.addEventListener("drop", (event) => {
        event.preventDefault();
        column.classList.remove("over");
        if (dragged) column.append(dragged);
      });
    }

    addCard("Learn HTML", columns[2]);
    addCard("Learn CSS", columns[1]);
    addCard("Learn JavaScript", columns[0]);
    addCard("Build a site", columns[0]);
  </script>
</body>
</html>
```

## Practice
1. Add a form for new cards. The **Saving data** lesson has one you can copy.
2. Save the board with `localStorage`, so it's still there after a refresh.
3. Add a "Trash" column that deletes cards dropped on it.

## If something goes wrong
- **Nothing drops:** `dragover` is missing `event.preventDefault()`.
- **It won't drag at all:** check for `draggable="true"` in the HTML, or `card.draggable = true` in JavaScript.
- **A card disappears:** it was dropped somewhere that removes it, or `dragged` was changed before the drop.
