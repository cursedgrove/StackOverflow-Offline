# Page layout
Build the frame that most websites use: a header, a side column, the main content and a footer.

## What you'll learn
- Page sections that describe their purpose
- CSS Grid, for arranging big areas of a page
- How to switch to one column on phones

## Step 1: Name the parts
HTML has a tag for each common part of a page. They work like a `<div>`, but they also tell browsers and screen readers what each part is for.

```html
<header>My Site</header>
<aside>Links</aside>
<main>The important content</main>
<footer>Made by me</footer>
```

## Step 2: Draw the layout with Grid
With `grid-template-areas` you draw the layout using words:

```css
body {
  display: grid;
  grid-template-columns: 200px 1fr;
  grid-template-rows: auto 1fr auto;
  grid-template-areas:
    "header header"
    "side   main"
    "footer footer";
  min-height: 100vh;
}
header { grid-area: header; }
aside  { grid-area: side; }
main   { grid-area: main; }
footer { grid-area: footer; }
```

- `1fr` means "one share of the space that's left".
- `100vh` means the full height of the window, so the footer stays at the bottom.

## Step 3: One column on phones
A **media query** applies rules only when the screen matches:

```css
@media (max-width: 600px) {
  body {
    grid-template-columns: 1fr;
    grid-template-areas: "header" "main" "side" "footer";
  }
}
```

## Try it
Drag the preview's bottom-right corner to make it narrow, and watch the layout change.

```html try
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Layout</title>
<style>
  * { box-sizing: border-box; }
  body {
    margin: 0;
    font-family: system-ui, sans-serif;
    display: grid;
    grid-template-columns: 200px 1fr;
    grid-template-rows: auto 1fr auto;
    grid-template-areas:
      "header header"
      "side   main"
      "footer footer";
    min-height: 100vh;
  }
  header { grid-area: header; background: #1f3a5f; color: white; padding: 16px; }
  aside  { grid-area: side;   background: #e8eef5; color: #222; padding: 16px; }
  main   { grid-area: main;   padding: 16px; }
  footer { grid-area: footer; background: #ddd; color: #222; padding: 12px; text-align: center; }

  @media (max-width: 600px) {
    body {
      grid-template-columns: 1fr;
      grid-template-rows: auto 1fr auto auto;
      grid-template-areas: "header" "main" "side" "footer";
    }
  }
</style>
</head>
<body>
  <header><strong>My Site</strong></header>
  <aside>Side column</aside>
  <main>
    <h1>Main content</h1>
    <p>This area grows to fill the space.</p>
  </main>
  <footer>Made by me</footer>
</body>
</html>
```

## Practice
1. Move the side column to the right by swapping `side` and `main`. Swap the column sizes too.
2. Add `gap: 10px` to the body and see what it does.
3. Make the side column `25%` wide instead of `200px`.

## If something goes wrong
- **Everything is stacked on a wide screen:** look for a spelling difference between the names in `grid-template-areas` and the `grid-area` lines.
- **The layout breaks completely:** every row in `grid-template-areas` needs the same number of words.
