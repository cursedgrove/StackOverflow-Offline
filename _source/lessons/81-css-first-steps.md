# CSS first steps: change how things look
Write your first CSS rules and see what they do.

## What CSS does
HTML says **what** is on the page. CSS says **how it looks**. A rule has three parts:

```css
h1 {
  color: purple;
}
```

- **`h1`** is the **selector**. It picks what to style.
- **`color`** is the **property**. It's the thing you want to change.
- **`purple`** is the **value**. A `;` ends the line.

## Where it goes
Put your rules inside `<style>` in the `<head>` of your page. On a bigger site, put them in their own file, `style.css`, and connect it like this:

```html
<link rel="stylesheet" href="style.css">
```

## Try it
Change `purple` to `green` and watch the right side.

```html try
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>First CSS</title>
<style>
  body {
    background: lavender;
    font-family: sans-serif;
  }
  h1 {
    color: purple;
  }
  p {
    font-size: 20px;
  }
</style>
</head>
<body>
  <h1>My cat</h1>
  <p>She sleeps all day.</p>
  <p>She wakes up for <strong>food</strong>.</p>
</body>
</html>
```

## Practice
1. Make the page background `lightyellow`.
2. Make the paragraphs bigger.
3. Make only the word **food** `red`. Hint: it's inside `<strong>`.

<details>
<summary>Show the answer for 3</summary>

```css
strong {
  color: red;
}
```

</details>

## If something goes wrong
- **Nothing changes:** look for a missing `}` or `;` just **above** the rule.
- **Only one line does nothing:** check the spelling. CSS skips what it doesn't understand, without an error. It's `color`, never `colour`.
