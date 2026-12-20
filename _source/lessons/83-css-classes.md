# Classes: style just some things
Give parts of your page a name, so that you can style them separately.

## The problem
`p { color: red; }` changes **every** paragraph. A **class** picks only the ones you want.

In the HTML, add a name:

```html
<p class="warning">Wet floor!</p>
```

In the CSS, write a **dot** before the name:

```css
.warning { color: red; }
```

## More ways to pick
| Selector | Picks |
|---|---|
| `.warning` | Everything with `class="warning"` |
| `p.warning` | Only paragraphs with that class |
| `.menu a` | Links **inside** something with the class `menu` |
| `h1, h2` | Both |
| `a:hover` | A link while the mouse is on it |

One element can have several classes, with a space between them: `class="note important"`.

## Which rule wins?
If two rules set the same thing:

1. The more **exact** one wins. A class beats a tag name.
2. If they're equally exact, the **later** one wins.

## Try it

```html try
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Classes</title>
<style>
  body { font-family: sans-serif; }
  .note { background: lightyellow; }
  .important { color: darkred; font-weight: bold; }
  .menu a { color: teal; }
  .menu a:hover { background: teal; color: white; }
</style>
</head>
<body>
  <p class="menu"><a href="#one">One</a> <a href="#two">Two</a></p>
  <p>A normal paragraph.</p>
  <p class="note">A note.</p>
  <p class="note important">An important note.</p>
  <p>Another paragraph with <a href="#link">a link</a>.</p>
</body>
</html>
```

## Practice
1. Make a class called `big` with a larger font, and use it on one paragraph.
2. Give "An important note." both `big` and its other classes.
3. Underline only the links in the menu when the mouse is on them.

<details>
<summary>Show the answers for 1 and 3</summary>

```css
.big { font-size: 28px; }
.menu a { color: teal; text-decoration: none; }
.menu a:hover { background: teal; color: white; text-decoration: underline; }
```

```html
<p class="big">A normal paragraph.</p>
```

</details>

## If something goes wrong
- **The class does nothing:** the dot only goes in the CSS. Write `class="note"`, not `class=".note"`.
- **Another rule keeps winning:** press F12 and pick the element. Rules that lost are crossed out. See [Fixing bugs with F12](31-fixing-bugs.html).
