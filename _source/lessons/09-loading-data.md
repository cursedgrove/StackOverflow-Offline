# Loading data from the internet
Get information from another website and show it on yours.

## What you'll learn
- What an API is
- `fetch`, `async` and `await`
- Showing loading and error messages

## Step 1: What's an API?
An **API** is a web address that gives you data instead of a page. The data usually comes as JSON, which looks like JavaScript objects and arrays.

## Step 2: Ask for data
```js
async function load() {
  const response = await fetch("https://example.com/books.json");
  if (!response.ok) throw new Error(`Server said ${response.status}`);
  const books = await response.json();
  console.log(books);
}
```

- `await` waits for the answer without freezing the page.
- `await` only works inside an `async` function (or a module script).
- `fetch` doesn't treat "404 not found" as an error, so check `response.ok` yourself.

## Step 3: Plan for problems
The internet can be slow or missing. Always handle three situations: loading, success and failure.

```js
try {
  status.textContent = "Loading…";
  const books = await load();
  status.textContent = `${books.length} books`;
} catch (error) {
  status.textContent = `Couldn't load the books: ${error.message}`;
}
```

## Try it
So that this works offline, the "website" here is a `data:` address that contains its own JSON. Change `address` to a real API when you have internet. The second button shows what a failure looks like.

```html try
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Loading data</title>
<style>
  body { margin: 0; padding: 20px; font-family: system-ui, sans-serif; }
  button { font: inherit; padding: 8px 14px; }
</style>
</head>
<body>
  <button id="good">Load books</button>
  <button id="bad">Load from a broken address</button>
  <p id="status" role="status"></p>
  <ul id="books"></ul>

  <script>
    const books = [
      { title: "Dune", author: "Frank Herbert" },
      { title: "Emma", author: "Jane Austen" },
    ];
    const address = "data:application/json," + encodeURIComponent(JSON.stringify(books));

    const status = document.querySelector("#status");
    const list = document.querySelector("#books");

    async function show(url) {
      list.replaceChildren();
      status.textContent = "Loading…";
      try {
        const response = await fetch(url);
        if (!response.ok) throw new Error(`Server said ${response.status}`);
        const data = await response.json();

        for (const book of data) {
          const item = document.createElement("li");
          item.textContent = `${book.title} by ${book.author}`;
          list.append(item);
        }
        status.textContent = `Loaded ${data.length} books.`;
      } catch (error) {
        status.textContent = `Couldn't load the books: ${error.message}`;
      }
    }

    document.querySelector("#good").addEventListener("click", () => show(address));
    document.querySelector("#bad").addEventListener("click", () => show("data:application/json,oops"));
  </script>
</body>
</html>
```

## Practice
1. Add a third book to the data.
2. Turn off the button while loading: `button.disabled = true`.
3. With internet, search for "free public API" and load something real.
4. Show your own spreadsheet with [Live data from Google Sheets](46-google-sheets.html).

## If something goes wrong
- **"blocked by CORS policy":** that website doesn't allow other sites to read its data from a browser. Pick another API, or fetch it from your own server.
- **Loading your own `data.json` fails:** browsers block `fetch` for files opened by double-clicking. In the folder, run `python3 -m http.server`, then open `http://localhost:8000`.
- **"Unexpected token '<'":** the server sent a web page, not JSON. Check the address.
