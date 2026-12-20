# Dropdown menu
Open a small menu under a button, and close it when you click elsewhere.

## What you'll learn
- Placing one thing next to another
- Closing on an outside click or Esc

## Which kind do you need?
| You want | Use |
|---|---|
| Pick one option in a form | `<select>`, already built in |
| Show and hide extra text | `<details>`, already built in |
| A menu of links or actions | This lesson |

## Step 1: The HTML
```html
<div class="dropdown">
  <button aria-expanded="false" aria-controls="menu">Account ▾</button>
  <ul id="menu" hidden>
    <li><a href="#profile">Profile</a></li>
  </ul>
</div>
```

## Step 2: Place the menu under the button
```css
.dropdown { position: relative; display: inline-block; }
#menu { position: absolute; top: 100%; left: 0; }
```

An `absolute` box is placed relative to its closest parent that has a `position`. That's why the wrapper needs `relative`.

## Step 3: Open and close it
```js
function setOpen(isOpen) {
  menu.hidden = !isOpen;
  button.setAttribute("aria-expanded", isOpen);
}
button.addEventListener("click", () => setOpen(menu.hidden));
```

## Step 4: Close it when clicking elsewhere
```js
document.addEventListener("click", (event) => {
  if (!dropdown.contains(event.target)) setOpen(false);
});
```

`event.target` is the thing that was clicked. If it's not inside the dropdown, close the menu.

## Try it

```html try
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Dropdown</title>
<style>
  body { font-family: system-ui, sans-serif; padding: 20px; }
  .dropdown { position: relative; display: inline-block; }
  .dropdown > button { font: inherit; padding: 10px 16px; cursor: pointer; }
  #menu {
    position: absolute; top: 100%; left: 0;
    min-width: 180px; margin: 6px 0 0; padding: 6px;
    list-style: none;
    background: white; color: #222;
    border: 1px solid #ccc; border-radius: 8px;
    box-shadow: 0 8px 20px rgb(0 0 0 / 15%);
  }
  #menu a { display: block; padding: 10px; border-radius: 6px; color: inherit; text-decoration: none; }
  #menu a:hover, #menu a:focus { background: #e8eef5; }
</style>
</head>
<body>
  <div class="dropdown">
    <button aria-expanded="false" aria-controls="menu">Account ▾</button>
    <ul id="menu" hidden>
      <li><a href="#profile">Profile</a></li>
      <li><a href="#settings">Settings</a></li>
      <li><a href="#logout">Log out</a></li>
    </ul>
  </div>
  <p>Text under the menu isn't pushed down when it opens.</p>

  <script>
    const dropdown = document.querySelector(".dropdown");
    const button = dropdown.querySelector("button");
    const menu = document.querySelector("#menu");

    function setOpen(isOpen) {
      menu.hidden = !isOpen;
      button.setAttribute("aria-expanded", isOpen);
    }

    button.addEventListener("click", () => setOpen(menu.hidden));

    menu.addEventListener("click", () => setOpen(false));

    document.addEventListener("click", (event) => {
      if (!dropdown.contains(event.target)) setOpen(false);
    });

    document.addEventListener("keydown", (event) => {
      if (event.key === "Escape" && !menu.hidden) {
        setOpen(false);
        button.focus();
      }
    });
  </script>
</body>
</html>
```

## Practice
1. Line the menu up with the right side of the button: use `right: 0` instead of `left: 0`.
2. Make it appear smoothly with a `@keyframes` animation.
3. Put this dropdown inside the navbar from the **Navbar** lesson.

## If something goes wrong
- **The menu appears in a corner of the page:** the wrapper is missing `position: relative`.
- **The menu is cut off:** a parent has `overflow: hidden`.
- **It closes as soon as it opens:** your outside-click check is missing `dropdown.contains(...)`.
