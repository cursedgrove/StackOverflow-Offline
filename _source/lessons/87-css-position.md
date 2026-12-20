# Position: put things on top of each other
Add badges, labels on pictures, and buttons that stay in the corner.

## The four positions
| Value | What it does |
|---|---|
| `relative` | Stays in its place, but things inside can be positioned from it |
| `absolute` | Comes loose and goes to a spot inside the nearest positioned parent |
| `fixed` | Sticks to the **window**, even when you scroll |
| `sticky` | Scrolls normally, then sticks at the edge |

Say where it goes with `top`, `right`, `bottom` and `left`.

## The pattern to remember
The parent is `relative`, and the child is `absolute`:

```css
.picture { position: relative; }
.badge   { position: absolute; top: 10px; right: 10px; }
```

Without `relative` on the parent, the badge goes to the corner of the whole page.

## What's on top?
Later things cover earlier ones. Use `z-index` to change that: a bigger number is closer to you.

## Try it
Scroll inside the preview to see what stays.

```html try
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Position</title>
<style>
  body { margin: 0; font-family: sans-serif; min-height: 1200px; }
  h1 { position: sticky; top: 0; margin: 0; padding: 12px 20px; background: #264653; color: white; z-index: 1; }
  .picture { position: relative; width: 240px; height: 160px; margin: 20px; border-radius: 12px; background: linear-gradient(skyblue, seagreen); }
  .badge { position: absolute; top: 10px; right: 10px; padding: 4px 10px; border-radius: 99px; background: crimson; color: white; }
  .help { position: fixed; right: 20px; bottom: 20px; padding: 14px 18px; border-radius: 99px; background: #264653; color: white; }
</style>
</head>
<body>
  <h1>Holiday photos</h1>
  <div class="picture"><span class="badge">New</span></div>
  <div class="picture"></div>
  <div class="help">Help</div>
</body>
</html>
```

## Practice
1. Move the badge to the bottom left of the picture.
2. Move the Help button to the left side.
3. Give the second picture a caption along its whole bottom edge.

<details>
<summary>Show the answer for 3</summary>

```css
.caption { position: absolute; left: 0; right: 0; bottom: 0; padding: 8px; background: rgb(0 0 0 / 50%); color: white; }
```

```html
<div class="picture"><span class="caption">The lake</span></div>
```

</details>

## If something goes wrong
- **It flies to the wrong corner:** the parent needs `position: relative`.
- **`z-index` does nothing:** it only works on things with a position, or inside flexbox and grid.
- **Use it sparingly.** For normal layouts, flexbox and grid are easier.
