# Colors and text
Pick your own colors and make text nice to read.

## Writing colors
| Way | Example | Good for |
|---|---|---|
| Name | `tomato` | Trying things quickly |
| Hex | `#ff6347` | Copying a color from somewhere |
| HSL | `hsl(9 100% 64%)` | Making a color lighter or darker |

**HSL** has three numbers:

1. **Hue**, from 0 to 360: 0 is red, 120 is green, 240 is blue.
2. **Saturation**: 0% is gray, 100% is full color.
3. **Lightness**: 0% is black, 100% is white.

To get a lighter version of a color, only change the last number.

## Text
```css
p {
  font-family: Georgia, serif;   /* if Georgia is missing, use any serif font */
  font-size: 18px;
  font-weight: bold;
  line-height: 1.6;              /* space between lines */
  text-align: center;
}
```

## Try it

```html try
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Colors and text</title>
<style>
  body {
    background: hsl(210 60% 95%);
    color: hsl(210 40% 20%);
    font-family: Georgia, serif;
    line-height: 1.6;
  }
  h1 {
    color: hsl(210 80% 35%);
    text-align: center;
  }
  blockquote {
    font-style: italic;
    font-size: 20px;
  }
  small {
    color: hsl(210 20% 40%);
  }
</style>
</head>
<body>
  <h1>The sea</h1>
  <p>Waves come in, and waves go out. Nobody has to tell them.</p>
  <blockquote>Listen first. Then swim.</blockquote>
  <small>Written on a beach</small>
</body>
</html>
```

## Practice
1. Change every `210` to `120`. The whole page turns green, but still matches.
2. Make the heading a lighter version of the same color.
3. Make the quote bold and centered.

<details>
<summary>Show the answer for 3</summary>

```css
blockquote {
  font-style: italic;
  font-size: 20px;
  font-weight: bold;
  text-align: center;
}
```

</details>

## Good to know
Light gray text on white looks stylish, but it's hard to read. Use dark text on light backgrounds, or light text on dark ones.
