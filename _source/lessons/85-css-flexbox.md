# Flexbox: put things in a row
Line things up next to each other, and share the space between them.

## Turn it on
Put `display: flex` on the **parent**. Its children line up in a row:

```css
.row {
  display: flex;
  gap: 10px;
}
```

## The four you'll use most
| On the parent | What it does |
|---|---|
| `gap: 10px` | Space between the children |
| `justify-content` | Where they go along the row: `center`, `space-between`, `flex-end` |
| `align-items` | Where they go up and down: `center`, `flex-start`, `stretch` |
| `flex-wrap: wrap` | Continue on a new line when there's no room |

On a **child**, `flex: 1` means "take all the space that's left".

## Center anything
```css
.box {
  display: flex;
  justify-content: center;
  align-items: center;
}
```

## Try it

```html try
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Flexbox</title>
<style>
  * { box-sizing: border-box; }
  body { margin: 0; font-family: sans-serif; }
  .bar {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 10px 20px;
    background: #264653;
    color: white;
  }
  .row { display: flex; gap: 10px; padding: 20px; }
  .box { padding: 20px; background: #e9c46a; }
  .wide { flex: 1; }
</style>
</head>
<body>
  <div class="bar">
    <strong>My site</strong>
    <span>Menu</span>
  </div>
  <div class="row">
    <div class="box">1</div>
    <div class="box wide">2</div>
    <div class="box">3</div>
  </div>
</body>
</html>
```

## Practice
1. Put boxes 1, 2 and 3 in the middle of the row. Remove the `wide` class first.
2. Add six more boxes and let them continue on a new line.
3. Make the boxes go from top to bottom. Hint: `flex-direction`.

<details>
<summary>Show the answers</summary>

For 1 and 2:

```css
.row { display: flex; gap: 10px; padding: 20px; justify-content: center; flex-wrap: wrap; }
```

For 3:

```css
.row { display: flex; gap: 10px; padding: 20px; flex-direction: column; }
```

</details>

## If something goes wrong
- **Nothing happens:** `display: flex` goes on the parent, not on the things you want to move.
- **`align-items: center` does nothing:** the parent is only as tall as its content. Give it a `height` to see a difference.
