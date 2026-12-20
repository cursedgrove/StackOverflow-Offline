# Side panel
Build a panel that slides in from the left, with a dark background behind it.

## What you'll learn
- `position: fixed`, for things that float above the page
- Moving things smoothly with `transform` and `transition`
- Closing with a button, a click outside, or the Esc key

## Step 1: The HTML
You need three parts: a button to open it, the panel, and the dark background.

```html
<button id="open">☰ Open panel</button>

<div class="backdrop" id="backdrop"></div>
<aside class="panel" id="panel" inert>
  <button id="close">✕ Close</button>
  <a href="#profile">Profile</a>
</aside>
```

`inert` means "ignore this". It stops people from tabbing into the panel while it's hidden.

## Step 2: Hide the panel off the screen
```css
.panel {
  position: fixed;
  top: 0;
  left: 0;
  width: 260px;
  height: 100%;
  transform: translateX(-100%);   /* push it left by its own width */
  transition: transform 0.3s;     /* move smoothly */
}
.panel.open { transform: translateX(0); }
```

Use `transform` to move things rather than changing `left`. Browsers animate it more smoothly.

## Step 3: Open and close it
Write one function that does both, so the parts can't get out of step:

```js
function setPanel(isOpen) {
  panel.classList.toggle("open", isOpen);
  backdrop.classList.toggle("open", isOpen);
  panel.inert = !isOpen;
}
```

## Step 4: Connect every way to close it
```js
openButton.addEventListener("click", () => setPanel(true));
closeButton.addEventListener("click", () => setPanel(false));
backdrop.addEventListener("click", () => setPanel(false));
document.addEventListener("keydown", (event) => {
  if (event.key === "Escape") setPanel(false);
});
```

## Try it

```html try
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Side panel</title>
<style>
  * { box-sizing: border-box; }
  body { margin: 0; padding: 20px; font-family: system-ui, sans-serif; }
  button { font-size: 1rem; padding: 8px 14px; cursor: pointer; }

  .panel {
    position: fixed;
    top: 0;
    left: 0;
    width: 260px;
    height: 100%;
    padding: 20px;
    background: #1f3a5f;
    transform: translateX(-100%);
    transition: transform 0.3s;
    z-index: 2;
  }
  .panel.open { transform: translateX(0); }
  .panel a { display: block; color: white; padding: 10px 0; text-decoration: none; }
  .panel a:hover { text-decoration: underline; }

  .backdrop {
    position: fixed;
    inset: 0;
    background: rgb(0 0 0 / 50%);
    opacity: 0;
    pointer-events: none;
    transition: opacity 0.3s;
    z-index: 1;
  }
  .backdrop.open { opacity: 1; pointer-events: auto; }
</style>
</head>
<body>
  <button id="open">☰ Open panel</button>
  <h1>My page</h1>
  <p>The panel slides over this text.</p>

  <div class="backdrop" id="backdrop"></div>
  <aside class="panel" id="panel" inert>
    <button id="close">✕ Close</button>
    <a href="#profile">Profile</a>
    <a href="#messages">Messages</a>
    <a href="#settings">Settings</a>
  </aside>

  <script>
    const panel = document.querySelector("#panel");
    const backdrop = document.querySelector("#backdrop");
    const openButton = document.querySelector("#open");
    const closeButton = document.querySelector("#close");

    function setPanel(isOpen) {
      panel.classList.toggle("open", isOpen);
      backdrop.classList.toggle("open", isOpen);
      panel.inert = !isOpen;
      if (isOpen) closeButton.focus();
      else openButton.focus();
    }

    openButton.addEventListener("click", () => setPanel(true));
    closeButton.addEventListener("click", () => setPanel(false));
    backdrop.addEventListener("click", () => setPanel(false));
    document.addEventListener("keydown", (event) => {
      if (event.key === "Escape" && panel.classList.contains("open")) setPanel(false);
    });
  </script>
</body>
</html>
```

## Practice
1. Make it slide in from the right: use `right: 0` and `translateX(100%)`.
2. Slow the animation down to `1s` to see how it works.
3. Close the panel when someone clicks one of its links.

## If something goes wrong
- **You can't click anything on the page:** the invisible background is in the way. It needs `pointer-events: none` while closed.
- **The panel is behind other things:** give it a higher `z-index`.
