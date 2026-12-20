# Spacing: padding, border and margin
Control the space inside and around things. This is what makes a page look tidy.

## Everything is a box
From the inside out, every element has:

1. **Content:** the text or picture.
2. **Padding:** space **inside** the border. It gets the background color.
3. **Border:** the line around it.
4. **Margin:** space **outside**, between this box and the next.

```css
.card {
  padding: 20px;
  border: 2px solid black;
  margin: 30px;
}
```

## Pick the sides
```css
margin-top: 10px;        /* one side */
padding: 10px 20px;      /* top and bottom, then left and right */
margin: 0 auto;          /* centers a box that has a width */
```

## One line you want on every page
Normally `width` doesn't count the padding and border, so boxes end up wider than you asked. This fixes it:

```css
* { box-sizing: border-box; }
```

## Try it
Change one number at a time and watch which space grows.

```html try
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Spacing</title>
<style>
  * { box-sizing: border-box; }
  body { margin: 0; background: #e8edf3; font-family: sans-serif; }
  .card {
    width: 260px;
    padding: 20px;
    border: 3px solid steelblue;
    border-radius: 12px;
    margin: 30px auto;
    background: white;
  }
  .card h2 { margin: 0 0 10px; }
  .card p { margin: 0; }
</style>
</head>
<body>
  <div class="card">
    <h2>Monday</h2>
    <p>Soup and bread.</p>
  </div>
  <div class="card">
    <h2>Tuesday</h2>
    <p>Rice and beans.</p>
  </div>
</body>
</html>
```

## Practice
1. Give the cards more space **inside**.
2. Put the two cards closer together.
3. Add a thick orange line only on the **left** side of each card.

<details>
<summary>Show the answers</summary>

```css
.card {
  width: 260px;
  padding: 40px;
  border: 3px solid steelblue;
  border-left: 10px solid orange;
  border-radius: 12px;
  margin: 10px auto;
  background: white;
}
```

</details>

## If something goes wrong
- **The space between two boxes is smaller than expected:** margins above and below each other don't add up. The bigger one wins.
- **There's white space around the whole page:** browsers give `body` a margin. Use `body { margin: 0; }`.
