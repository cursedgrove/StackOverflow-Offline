# Changing the page
Connect JavaScript to your HTML, and react when people click and type.

## Step 1: Find something on the page
```js
const title = document.querySelector("h1");        // the first <h1>
const button = document.querySelector("#save");    // id="save"
const cards = document.querySelectorAll(".card");  // every class="card"
```

It uses the same `#id` and `.class` style as CSS.

## Step 2: Change it
```js
title.textContent = "New title";       // the text
title.classList.add("big");            // its CSS class
image.src = "cat.jpg";                 // an attribute
box.hidden = true;                     // hide it
```

Change how things look by adding and removing classes. It keeps your colors and sizes in the CSS, where they're easy to find.

## Step 3: Wait for something to happen
An **event** is anything that happens on the page: a click, typing, scrolling.

```js
button.addEventListener("click", () => {
  title.textContent = "You clicked!";
});
```

It reads: when `button` gets a `click`, run this function.

| Event | Happens when |
|---|---|
| `click` | Something is clicked |
| `input` | Someone types or changes a value |
| `submit` | A form is sent |
| `keydown` | A key is pressed |

## Step 4: Create something new
```js
const item = document.createElement("li");
item.textContent = "Milk";
list.append(item);
```

## Try it

```html try
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Counter</title>
<style>
  body { font-family: system-ui, sans-serif; padding: 20px; }
  button, input { font: inherit; padding: 8px 14px; }
  #number { font-size: 4rem; margin: 10px 0; }
  .low { color: crimson; }
</style>
</head>
<body>
  <div id="number">0</div>
  <button id="minus">−1</button>
  <button id="plus">+1</button>

  <p>
    <label>Your name: <input id="name"></label>
  </p>
  <p id="greeting"></p>

  <script>
    const number = document.querySelector("#number");
    const name = document.querySelector("#name");
    const greeting = document.querySelector("#greeting");
    let count = 0;

    function show() {
      number.textContent = count;
      number.classList.toggle("low", count < 0);
    }

    document.querySelector("#plus").addEventListener("click", () => {
      count++;
      show();
    });
    document.querySelector("#minus").addEventListener("click", () => {
      count--;
      show();
    });

    name.addEventListener("input", () => {
      greeting.textContent = name.value ? `Hello, ${name.value}!` : "";
    });
  </script>
</body>
</html>
```

## Practice
1. Add a "Reset" button that sets the count back to 0.
2. Make the number green when it's above 10.
3. Show how many letters the name has.

<details><summary>Show the answer for 1</summary>

```html
<button id="reset">Reset</button>
```

```js
document.querySelector("#reset").addEventListener("click", () => {
  count = 0;
  show();
});
```

</details>

## If something goes wrong
- **"Cannot read properties of null":** `querySelector` found nothing. Check the spelling and the `#` or `.`. Also make sure your `<script>` comes **after** the HTML it uses.
- **The code runs right away instead of on click:** you wrote `addEventListener("click", show())`. Remove the `()` so you pass the function instead of running it.
