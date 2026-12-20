# Popup window
Build a popup that asks a question and gets the answer.

## What you'll learn
- The built-in `<dialog>` element
- Finding out which button was pressed

## Step 1: The HTML
`<dialog>` stays hidden until you open it. Buttons inside `<form method="dialog">` close it automatically.

```html
<dialog id="popup">
  <form method="dialog">
    <h2>Delete this photo?</h2>
    <button value="cancel">Cancel</button>
    <button value="delete">Delete</button>
  </form>
</dialog>
```

## Step 2: Open it
```js
popup.showModal();
```

The browser does the rest: it centers the popup, blocks the page behind it, and lets Esc close it.

## Step 3: Read the answer
```js
popup.addEventListener("close", () => {
  if (popup.returnValue === "delete") {
    // they pressed Delete
  }
});
```

## Step 4: Style it
The dark area behind a popup has its own name, `::backdrop`:

```css
dialog { border: 0; border-radius: 12px; padding: 24px; }
dialog::backdrop { background: rgb(0 0 0 / 60%); }
```

## Try it

```html try
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Popup</title>
<style>
  body { margin: 0; padding: 20px; font-family: system-ui, sans-serif; }
  button { font: inherit; padding: 8px 16px; border-radius: 6px; border: 1px solid #888; cursor: pointer; }
  dialog { border: 0; border-radius: 12px; padding: 24px; }
  dialog::backdrop { background: rgb(0 0 0 / 60%); }
  .danger { background: #c62828; color: white; border-color: #c62828; }
</style>
</head>
<body>
  <button id="open">Delete photo</button>
  <p id="result" role="status"></p>

  <dialog id="popup" aria-labelledby="title">
    <form method="dialog">
      <h2 id="title">Delete this photo?</h2>
      <p>You can't undo this.</p>
      <button value="cancel">Cancel</button>
      <button value="delete" class="danger">Delete</button>
    </form>
  </dialog>

  <script>
    const popup = document.querySelector("#popup");
    const result = document.querySelector("#result");

    document.querySelector("#open").addEventListener("click", () => {
      popup.returnValue = "";      // forget the last answer
      popup.showModal();
    });

    popup.addEventListener("close", () => {
      result.textContent =
        popup.returnValue === "delete" ? "Photo deleted." : "Nothing was deleted.";
    });
  </script>
</body>
</html>
```

## Practice
1. Make the popup fade in using `@keyframes` from the animation lesson.
2. Add a text box to the popup and show what was typed.
3. Close the popup when someone clicks outside it.

## If something goes wrong
- **The page behind still works while it's open:** you used `show()`. Use `showModal()`.
- **The popup is always visible:** your CSS sets `display` on `dialog`. Set it on `dialog[open]` instead.
