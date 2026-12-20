# Dark mode switch: light, dark or automatic
Let people pick light, dark, or whatever their computer uses, without a white flash when the page opens.

## What you'll learn
- Writing both colors on one line with `light-dark()`
- An "Automatic" choice that follows the computer
- Setting the theme before the page appears

The [Colors and dark mode](12-dark-mode.html) lesson explains CSS variables and a simple on/off switch.

## Step 1: Both colors on one line
```css
:root {
  color-scheme: light dark;                  /* follow the computer */
  --background: light-dark(white, #16181d);  /* light first, then dark */
}
:root[data-theme="light"] { color-scheme: light; }
:root[data-theme="dark"]  { color-scheme: dark; }
```

`color-scheme` decides which of the two colors is used. It also changes scrollbars and form boxes. Automatic needs no JavaScript: just leave `data-theme` out.

## Step 2: Set the theme early
Put this small script in the `<head>`, before the styles. It runs before anything is drawn, so a dark page never flashes white:

```html
<script>
  const saved = localStorage.getItem("theme");
  if (saved) document.documentElement.dataset.theme = saved;
</script>
```

## Step 3: Use radio buttons
Only one choice can be on at a time, which is what radio buttons are for. A `<fieldset>` with a `<legend>` gives the group a name.

## Try it

```html try
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Theme switch</title>
<script>
  const saved = localStorage.getItem("lesson-theme-choice");
  if (saved) document.documentElement.dataset.theme = saved;
</script>
<style>
  :root {
    color-scheme: light dark;
    --background: light-dark(white, #16181d);
    --card: light-dark(#eef2f7, #252932);
    --text: light-dark(#222, #eee);
    --accent: light-dark(#1f5fbf, #7ab4ff);
  }
  :root[data-theme="light"] { color-scheme: light; }
  :root[data-theme="dark"] { color-scheme: dark; }

  body { margin: 0; padding: 20px; font-family: system-ui, sans-serif; background: var(--background); color: var(--text); }
  .card { background: var(--card); padding: 20px; border-radius: 12px; margin-top: 16px; }

  .switch { display: inline-flex; border: 1px solid var(--accent); border-radius: 99px; padding: 4px; margin: 0; }
  .switch legend { font-weight: bold; }
  .switch label { padding: 6px 14px; border-radius: 99px; cursor: pointer; }
  .switch label:has(:checked) { background: var(--accent); color: var(--background); }
  .switch label:has(:focus-visible) { outline: 3px solid var(--text); }
  .switch input { position: absolute; opacity: 0; }
</style>
</head>
<body>
  <fieldset class="switch">
    <legend>Theme</legend>
    <label><input type="radio" name="theme" value="light">☀️ Light</label>
    <label><input type="radio" name="theme" value="dark">🌙 Dark</label>
    <label><input type="radio" name="theme" value="">💻 Automatic</label>
  </fieldset>
  <div class="card">
    <h1>Hello!</h1>
    <p>Boxes follow the theme too: <input aria-label="Example box" placeholder="Type here"></p>
  </div>

  <script>
    const root = document.documentElement;
    for (const choice of document.querySelectorAll("[name=theme]")) {
      choice.checked = choice.value === (root.dataset.theme ?? "");
      choice.addEventListener("change", () => {
        if (choice.value) {
          root.dataset.theme = choice.value;
          localStorage.setItem("lesson-theme-choice", choice.value);
        } else {
          delete root.dataset.theme;   // automatic
          localStorage.removeItem("lesson-theme-choice");
        }
      });
    }
  </script>
</body>
</html>
```

## Practice
1. Change both accent colors.
2. Choose **Automatic**, then change your computer between light and dark. The page follows.

## If something goes wrong
- **The colors don't change:** `light-dark()` needs `color-scheme` on `:root`. It also needs a browser from 2024 or newer.
- **The page still flashes:** the small script must be inside `<head>`, not at the bottom.
