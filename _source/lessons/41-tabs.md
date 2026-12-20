# Tabs
Show one section at a time, and switch between them.

## What you'll learn
- Connecting buttons to sections
- Making it work with the keyboard

## Step 1: The HTML
Each button names the panel it opens with `aria-controls`:

```html
<div role="tablist" aria-label="Product">
  <button role="tab" aria-selected="true" aria-controls="about">About</button>
  <button role="tab" aria-selected="false" aria-controls="reviews">Reviews</button>
</div>

<div role="tabpanel" id="about">…</div>
<div role="tabpanel" id="reviews" hidden>…</div>
```

The `role` words tell screen readers that these are tabs.

## Step 2: Switch panels
Go through all the tabs. Turn on the chosen one and turn off the rest:

```js
function select(chosen) {
  for (const tab of tabs) {
    const isChosen = tab === chosen;
    tab.setAttribute("aria-selected", isChosen);
    document.getElementById(tab.getAttribute("aria-controls")).hidden = !isChosen;
  }
}
```

## Step 3: Style the chosen tab
Use the attribute you already set, so you don't need an extra class:

```css
[role="tab"][aria-selected="true"] { border-bottom-color: royalblue; }
```

## Step 4: Add arrow keys
People using a keyboard expect the left and right arrows to move between tabs. The finished code below includes this.

## Try it

```html try
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Tabs</title>
<style>
  body { font-family: system-ui, sans-serif; padding: 20px; }
  [role="tablist"] { display: flex; border-bottom: 1px solid #ccc; }
  [role="tab"] {
    font: inherit; padding: 10px 18px; cursor: pointer;
    border: 0; border-bottom: 3px solid transparent; background: none;
  }
  [role="tab"]:hover { background: #eef2f7; }
  [role="tab"][aria-selected="true"] { border-bottom-color: royalblue; font-weight: bold; }
  [role="tabpanel"] { padding: 20px 4px; }
</style>
</head>
<body>
  <div role="tablist" aria-label="Product">
    <button role="tab" aria-selected="true" aria-controls="about">About</button>
    <button role="tab" aria-selected="false" aria-controls="reviews" tabindex="-1">Reviews</button>
    <button role="tab" aria-selected="false" aria-controls="shipping" tabindex="-1">Shipping</button>
  </div>

  <div role="tabpanel" id="about">A very good lamp.</div>
  <div role="tabpanel" id="reviews" hidden>★★★★★ "It lights up!"</div>
  <div role="tabpanel" id="shipping" hidden>Arrives in 3 days.</div>

  <script>
    const tabs = [...document.querySelectorAll('[role="tab"]')];

    function select(chosen) {
      for (const tab of tabs) {
        const isChosen = tab === chosen;
        tab.setAttribute("aria-selected", isChosen);
        tab.tabIndex = isChosen ? 0 : -1;
        document.getElementById(tab.getAttribute("aria-controls")).hidden = !isChosen;
      }
      chosen.focus();
    }

    tabs.forEach((tab, index) => {
      tab.addEventListener("click", () => select(tab));
      tab.addEventListener("keydown", (event) => {
        if (event.key === "ArrowRight") select(tabs[(index + 1) % tabs.length]);
        if (event.key === "ArrowLeft") select(tabs.at(index - 1));
      });
    });
  </script>
</body>
</html>
```

## Practice
1. Add a fourth tab.
2. Make the panels fade in. The **Animation** lesson shows how.
3. Remember the last open tab with `localStorage`.

## If something goes wrong
- **Two panels show at once:** one is missing `hidden` in the HTML.
- **"Cannot set properties of null":** an `aria-controls` name doesn't match any `id`.
- **`hidden` doesn't hide it:** your CSS sets `display` on the panel, which wins over `hidden`.
