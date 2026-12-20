# Navbar
Build a menu bar that stays at the top and turns into a menu button on phones.

## What you'll learn
- Flexbox, for lining things up in a row
- `position: sticky`
- Opening and closing a menu with JavaScript

## Step 1: The HTML
A menu is a list of links inside `<nav>`:

```html
<nav class="navbar">
  <a class="logo" href="#home">MySite</a>
  <button class="menu-button" aria-expanded="false" aria-controls="menu">☰ Menu</button>
  <ul class="menu" id="menu">
    <li><a href="#home">Home</a></li>
    <li><a href="#work">Work</a></li>
    <li><a href="#contact">Contact</a></li>
  </ul>
</nav>
```

`aria-expanded` tells screen readers whether the menu is open.

## Step 2: Line it up
```css
.navbar {
  display: flex;                   /* put the children in a row */
  justify-content: space-between;  /* logo left, menu right */
  align-items: center;             /* center them vertically */
  position: sticky;                /* stay visible when scrolling */
  top: 0;
}
.menu { display: flex; gap: 20px; list-style: none; }
```

## Step 3: Hide the menu on phones
On narrow screens, hide the list and show the button. The list appears only when it has the `open` class:

```css
.menu-button { display: none; }

@media (max-width: 600px) {
  .menu-button { display: block; }
  .menu { display: none; }
  .menu.open { display: flex; flex-direction: column; }
}
```

## Step 4: Make the button work
```js
button.addEventListener("click", () => {
  const isOpen = menu.classList.toggle("open");
  button.setAttribute("aria-expanded", isOpen);
});
```

`toggle` adds the class if it's missing and removes it if it's there. It also tells you which one it did.

## Try it
Scroll inside the preview to see the bar stay put. Make the preview narrow to see the menu button.

```html try
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Navbar</title>
<style>
  * { box-sizing: border-box; }
  body { margin: 0; font-family: system-ui, sans-serif; }
  .navbar {
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    align-items: center;
    position: sticky;
    top: 0;
    background: #1f3a5f;
    padding: 12px 20px;
  }
  .navbar a { color: white; text-decoration: none; }
  .navbar a:hover { text-decoration: underline; }
  .logo { font-weight: bold; font-size: 1.2rem; }
  .menu { display: flex; gap: 20px; list-style: none; margin: 0; padding: 0; }
  .menu-button { display: none; font-size: 1rem; padding: 6px 12px; }
  section { min-height: 300px; padding: 20px; }

  @media (max-width: 600px) {
    .menu-button { display: block; }
    .menu { display: none; width: 100%; padding-top: 12px; }
    .menu.open { display: flex; flex-direction: column; }
  }
</style>
</head>
<body>
  <nav class="navbar">
    <a class="logo" href="#home">MySite</a>
    <button class="menu-button" aria-expanded="false" aria-controls="menu">☰ Menu</button>
    <ul class="menu" id="menu">
      <li><a href="#home">Home</a></li>
      <li><a href="#work">Work</a></li>
      <li><a href="#contact">Contact</a></li>
    </ul>
  </nav>

  <section id="home"><h1>Home</h1><p>Scroll down.</p></section>
  <section id="work"><h1>Work</h1></section>
  <section id="contact"><h1>Contact</h1></section>

  <script>
    const button = document.querySelector(".menu-button");
    const menu = document.querySelector(".menu");

    button.addEventListener("click", () => {
      const isOpen = menu.classList.toggle("open");
      button.setAttribute("aria-expanded", isOpen);
    });
  </script>
</body>
</html>
```

## Practice
1. Add a fourth link.
2. Make the current page stand out: add `class="active"` to one link and style `.active`.
3. Close the menu when someone clicks a link.

**Next idea:** make the links switch between [sections on the same page](53-sections-on-one-page.html), without loading a new file.

## If something goes wrong
- **The bar doesn't stick:** `sticky` needs `top: 0`. It also fails if a parent element has `overflow: hidden`.
- **The links are stacked on a wide screen:** check that `display: flex` is on the `<ul>`, not only on the `<nav>`.
