# Colors and dark mode
Use one set of colors everywhere, and let people switch to dark mode.

## What you'll learn
- CSS variables
- Following the computer's light or dark setting
- A switch that remembers the choice

## Step 1: Put your colors in variables
```css
:root {
  --background: white;
  --text: #222;
  --accent: #1f5fbf;
}
body { background: var(--background); color: var(--text); }
```

Now changing a color in one place changes it everywhere.

## Step 2: Add the dark colors
Give the same variables different values when the page is dark:

```css
:root[data-theme="dark"] {
  --background: #16181d;
  --text: #eee;
  --accent: #7ab4ff;
}
```

## Step 3: Choose the starting theme
Use the saved choice if there is one. Otherwise follow the computer's setting:

```js
const prefersDark = matchMedia("(prefers-color-scheme: dark)").matches;
const theme = localStorage.getItem("theme") ?? (prefersDark ? "dark" : "light");
document.documentElement.dataset.theme = theme;
```

## Try it

```html try
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Dark mode</title>
<style>
  :root {
    --background: white;
    --card: #eef2f7;
    --text: #222;
    --accent: #1f5fbf;
  }
  :root[data-theme="dark"] {
    --background: #16181d;
    --card: #252932;
    --text: #eee;
    --accent: #7ab4ff;
  }
  body {
    margin: 0; padding: 20px; font-family: system-ui, sans-serif;
    background: var(--background); color: var(--text);
    transition: background 0.3s, color 0.3s;
  }
  .card { background: var(--card); padding: 20px; border-radius: 12px; }
  a { color: var(--accent); }
  button { font: inherit; padding: 8px 14px; }
</style>
</head>
<body>
  <button id="switch"></button>
  <h1>My page</h1>
  <div class="card">A card with <a href="#link">a link</a>.</div>

  <script>
    const root = document.documentElement;
    const button = document.querySelector("#switch");

    function setTheme(theme) {
      root.dataset.theme = theme;
      button.textContent = theme === "dark" ? "☀️ Light mode" : "🌙 Dark mode";
    }

    const prefersDark = matchMedia("(prefers-color-scheme: dark)").matches;
    setTheme(localStorage.getItem("lesson-theme") ?? (prefersDark ? "dark" : "light"));

    button.addEventListener("click", () => {
      const next = root.dataset.theme === "dark" ? "light" : "dark";
      setTheme(next);
      localStorage.setItem("lesson-theme", next);
    });
  </script>
</body>
</html>
```

## Practice
1. Change `--accent` in both themes to your favorite color.
2. Add a third theme, like "ocean".

## Good to know
Text must stand out from its background. In Chrome, press F12, inspect some text, and click its color to see whether the contrast is high enough.
