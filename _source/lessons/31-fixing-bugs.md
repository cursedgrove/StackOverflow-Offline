# Fixing bugs with F12
Use the browser's built-in tools to find out what's wrong with a page.

## Step 1: Open the tools
Press **F12**, or right-click something on the page and choose **Inspect**. On a Mac, press **Cmd + Option + I**.

These are the tabs you'll use most. The names are from Chrome, and Firefox's are nearly the same:

| Tab | Use it to |
|---|---|
| **Console** | Read errors and test code |
| **Elements** (Firefox: Inspector) | See and change the HTML and CSS |
| **Sources** (Firefox: Debugger) | Pause your code and go line by line |
| **Network** | See which files failed to load |

## Step 2: Read the error
Open **Console**. An error looks like this:

```
Uncaught TypeError: Cannot read properties of null (reading 'addEventListener')
    at script.js:12
```

Read it in three parts:
1. **What happened:** something was `null`, meaning "nothing".
2. **What you tried to do:** use `addEventListener` on it.
3. **Where:** line 12 of `script.js`. Click it to jump there.

Fix the **first** error before the others. One mistake often causes several.

## Step 3: Know the common errors
| Error | Usually means |
|---|---|
| `x is not defined` | Misspelled name, or it was never created |
| `Cannot read properties of null` | `querySelector` found nothing |
| `Cannot read properties of undefined` | A detail or list item doesn't exist |
| `x is not a function` | Misspelled, or it's a different kind of value |
| `Unexpected token` | A missing or extra bracket, comma or quote |
| `Assignment to constant variable` | You changed a `const` |
| `404` in Network | The file name or folder is wrong |

## Step 4: Print what you have
When there's no error but the result is wrong, look at the values:

```js
console.log("price is", price, typeof price);
```

`typeof` tells you whether it's a `number` or a `string` (text). Labels like `"price is"` help when you print several things.

## Step 5: Pause your code
1. Open **Sources** and choose your file.
2. Click a line number. A marker appears. This is a **breakpoint**.
3. Do the thing that runs that code. It stops at your line.
4. Point at any variable to see its value.
5. Press **F10** to run one line at a time, or **F8** to continue.

You can also write `debugger;` in your code. It pauses there when the tools are open.

## Step 6: Fix CSS live
1. Right-click the thing that looks wrong and choose **Inspect**.
2. The **Styles** panel lists every rule for it. Rules that are ~~crossed out~~ lost to a stronger rule.
3. Click any value to change it. Use the arrow keys to move numbers up and down.
4. When it looks right, copy the change into your file. Changes here are lost when you refresh.

**Nothing in the list?** Your selector doesn't match. Check the spelling, and the `.` or `#`.

## Step 7: Test on a phone size
Press **Ctrl + Shift + M** with the tools open in Chrome or Firefox, then pick a phone.

## Try it: find 4 bugs
This page should add two numbers and show the result in blue. It has four mistakes. Open F12, choose **Console**, and fix them one at a time.

```html try
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Broken calculator</title>
<style>
  body { font-family: system-ui, sans-serif; padding: 20px; }
  input, button { font: inherit; padding: 8px; width: 100px; }
  #result { color: blue; font-size: 2rem; }
</style>
</head>
<body>
  <input id="first" type="number" value="2" aria-label="First number">
  <input id="second" type="number" value="3" aria-label="Second number">
  <button id="add">Add</button>
  <p class="result" id="answer"></p>

  <script>
    const first = document.querySelector("#first");
    const second = document.querySelector("#second");
    const answer = document.querySelector("#answer");
    const button = document.querySelector("#ad");

    button.addEventListener("click", () => {
      const total = first.value + second.value;
      answer.textContent = totl;
    });
  </script>
</body>
</html>
```

<details><summary>Hint</summary>

Two bugs cause errors, and you'll only see the second error after fixing the first one and clicking **Add**. The other two cause no error at all: look at the answer, and at its color.

</details>

<details><summary>Show the answers</summary>

1. `"#ad"` should be `"#add"`. The button wasn't found, so it was `null`.
2. `totl` should be `total`.
3. `first.value + second.value` joins text and gives `23`. Use `Number(first.value) + Number(second.value)`.
4. The CSS says `#result`, but `result` is a class. It should be `.result`.

</details>

## When you're stuck
1. Say out loud what each line should do. You'll often hear the mistake.
2. Remove code until it works, then add it back piece by piece.
3. Copy the error, without your own file and variable names, into the search bar at the top of this page.
