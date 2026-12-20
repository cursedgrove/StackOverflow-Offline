# Saving data: a to-do list
Build a to-do list that is still there after you close the browser.

## What you'll learn
- Adding and removing items
- `localStorage`, which keeps small amounts of data in the browser
- JSON, which turns data into text and back

## Step 1: How localStorage works
It only stores text, so turn your data into text first with JSON:

```js
localStorage.setItem("todos", JSON.stringify(todos));        // save
const todos = JSON.parse(localStorage.getItem("todos")) ?? []; // load
```

`?? []` means "use an empty list if nothing was saved yet".

## Step 2: Change, save, draw
Every action follows the same three steps:

```js
function update() {
  localStorage.setItem("todos", JSON.stringify(todos));
  draw();
}
```

To add an item, call `todos.push(...)` and then `update()`. To remove one, call `todos.splice(index, 1)` and then `update()`.

## Try it
Add a few things, then refresh this page. Your list is still there.

```html try
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>To-do list</title>
<style>
  body { margin: 0; padding: 20px; font-family: system-ui, sans-serif; }
  form { display: flex; gap: 8px; }
  input[type="text"] { flex: 1; min-width: 0; }
  input, button { font: inherit; padding: 8px; }
  ul { list-style: none; padding: 0; }
  li { display: flex; align-items: center; gap: 8px; padding: 8px 0; border-bottom: 1px solid #ccc; }
  li label { flex: 1; }
  .done { text-decoration: line-through; opacity: 0.6; }
</style>
</head>
<body>
  <h1>To-do</h1>
  <form id="form">
    <input id="text" type="text" aria-label="New task" placeholder="What do you need to do?" required>
    <button>Add</button>
  </form>
  <ul id="list"></ul>

  <script>
    const form = document.querySelector("#form");
    const text = document.querySelector("#text");
    const list = document.querySelector("#list");
    const todos = JSON.parse(localStorage.getItem("lesson-todos")) ?? [];

    function update() {
      localStorage.setItem("lesson-todos", JSON.stringify(todos));
      draw();
    }

    function draw() {
      list.replaceChildren();
      todos.forEach((todo, index) => {
        const item = document.createElement("li");
        const label = document.createElement("label");
        const box = document.createElement("input");
        const remove = document.createElement("button");

        box.type = "checkbox";
        box.checked = todo.done;
        box.addEventListener("change", () => {
          todo.done = box.checked;
          update();
        });

        label.append(box, " ", todo.text);
        label.classList.toggle("done", todo.done);

        remove.textContent = "Delete";
        remove.addEventListener("click", () => {
          todos.splice(index, 1);
          update();
        });

        item.append(label, remove);
        list.append(item);
      });
    }

    form.addEventListener("submit", (event) => {
      event.preventDefault();
      todos.push({ text: text.value, done: false });
      text.value = "";
      update();
    });

    draw();
  </script>
</body>
</html>
```

## Practice
1. Show how many tasks are left.
2. Add a "Clear finished" button. Hint: `filter`.
3. Save the date each task was added.

## Good to know
- The data stays in this one browser on this one computer.
- Anyone using the computer can read it, so never store passwords there.
- To share data between people or devices, you need a server with a database.
