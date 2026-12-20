# Forms and buttons
Build a sign-up form that checks what people type and shows helpful messages.

## What you'll learn
- Input types and labels
- Letting the browser check the answers
- Reading a form with JavaScript

## Step 1: Every input needs a label
Connect them by giving the label's `for` the same value as the input's `id`. Then clicking the label also selects the input.

```html
<label for="email">Email</label>
<input id="email" name="email" type="email" required>
```

Useful types: `text`, `email`, `password`, `number`, `date`, `checkbox`, `color`.

## Step 2: Let the browser check
Add rules right in the HTML:

| Rule | Meaning |
|---|---|
| `required` | Can't be empty |
| `minlength="3"` | At least 3 characters |
| `type="email"` | Must look like an email address |
| `min="13" max="120"` | A number in this range |

## Step 3: Handle the form
```js
form.addEventListener("submit", (event) => {
  event.preventDefault();               // don't reload the page
  const data = new FormData(form);      // collect the answers
  message.textContent = `Thanks, ${data.get("name")}!`;
});
```

`submit` runs only if every rule passes, so you don't need to check again here.

## Try it
Press **Sign up** with the boxes empty, then fill them in.

```html try
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Form</title>
<style>
  * { box-sizing: border-box; }
  body { margin: 0; padding: 20px; font-family: system-ui, sans-serif; }
  form { max-width: 340px; display: grid; gap: 8px; }
  input { font: inherit; padding: 10px; border: 1px solid #888; border-radius: 6px; }
  input:focus-visible, button:focus-visible { outline: 3px solid #7ab4ff; }
  button {
    font: inherit;
    margin-top: 8px;
    padding: 10px;
    border: 0;
    border-radius: 6px;
    background: #1f5fbf;
    color: white;
    cursor: pointer;
  }
  button:hover { background: #174a96; }
</style>
</head>
<body>
  <form id="signup">
    <label for="name">Name</label>
    <input id="name" name="name" required minlength="2">

    <label for="email">Email</label>
    <input id="email" name="email" type="email" required>

    <button>Sign up</button>
    <p id="message" role="status"></p>
  </form>

  <script>
    const form = document.querySelector("#signup");
    const message = document.querySelector("#message");

    form.addEventListener("submit", (event) => {
      event.preventDefault();
      const data = new FormData(form);
      message.textContent = `Thanks, ${data.get("name")}!`;
      form.reset();
    });
  </script>
</body>
</html>
```

## Practice
1. Add an age box that only accepts 13 to 120.
2. Add a checkbox that must be ticked before signing up.
3. Show the email in the thank-you message too.

## Good to know
This form doesn't send anything anywhere. To save sign-ups you need a server. The Rust website guide in your `Learn-Rust` folder shows how to make one. A server must also check the answers again, because visitors can skip the checks in the browser.
