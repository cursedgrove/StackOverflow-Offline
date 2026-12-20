# Create your first site
Make a real website with two pages that link to each other.

## What you need
- A text editor (VS Code, Kate, or any other)
- A web browser

Every website is made from three languages:

| Language | What it does | Think of it as |
|---|---|---|
| **HTML** | The content: text, pictures, buttons | The walls of a house |
| **CSS** | The look: colors, sizes, positions | The paint and furniture |
| **JavaScript** | The behavior: what happens when you click | The electricity |

## Step 1: Make the files
Make a folder called `my-site`. Inside it, create these four empty files:

```
my-site/
├── index.html    ← the home page (always use this name)
├── about.html    ← a second page
├── style.css     ← the look of both pages
└── script.js     ← the behavior
```

## Step 2: Write the home page
Put this in `index.html`:

```html
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>My Site</title>
  <link rel="stylesheet" href="style.css">
</head>
<body>
  <h1>Welcome to my site</h1>
  <p>I made this myself.</p>
  <button id="hello">Say hello</button>
  <p><a href="about.html">About me</a></p>
  <script src="script.js"></script>
</body>
</html>
```

- `<head>` holds information *about* the page. Visitors don't see it, except the title in the tab.
- `<body>` holds everything visitors *do* see.
- The `viewport` line makes the page fit phone screens.
- `<link>` connects your CSS, and `<script>` connects your JavaScript.

## Step 3: Add the look
Put this in `style.css`:

```css
body {
  font-family: system-ui, sans-serif;
  max-width: 700px;
  margin: 40px auto;
  padding: 0 20px;
}
h1 { color: royalblue; }
```

A CSS rule says **what to style** (`h1`), then **how** (`color: royalblue`).

## Step 4: Add the behavior
Put this in `script.js`:

```js
const button = document.querySelector("#hello");

button.addEventListener("click", () => {
  button.textContent = "Hello, visitor!";
});
```

This finds the button by its id, waits for a click, then changes the button's text.

## Step 5: Make the second page
Copy everything from `index.html` into `about.html`. Change the heading and the text, remove the button and the `<script>` line, and make the link go back: `<a href="index.html">Home</a>`.

## Step 6: Open it
Double-click `index.html`. After each change, save the file and refresh the browser (F5).

## Try it
This is the same page in one file. Edit the code and watch the result change.

```html try
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>My Site</title>
<style>
  body {
    font-family: system-ui, sans-serif;
    max-width: 700px;
    margin: 40px auto;
    padding: 0 20px;
  }
  h1 { color: royalblue; }
</style>
</head>
<body>
  <h1>Welcome to my site</h1>
  <p>I made this myself.</p>
  <button id="hello">Say hello</button>

  <script>
    const button = document.querySelector("#hello");

    button.addEventListener("click", () => {
      button.textContent = "Hello, visitor!";
    });
  </script>
</body>
</html>
```

## Practice
1. Change the heading color to `crimson`.
2. Add a picture: `<img src="cat.jpg" alt="My cat">`, with `cat.jpg` in the same folder.
3. Add a third page, and link to it from the other two.

## If something goes wrong
- **The page has no colors:** check that `style.css` is in the same folder and spelled the same in the `<link>` line.
- **The button does nothing:** press F12, open **Console**, and read the red message.
- **Changes don't show up:** save the file first, then refresh.

## Put it online
When you're ready, free services like GitHub Pages, Netlify and Cloudflare Pages can host a folder like this one. You need internet for that step.
