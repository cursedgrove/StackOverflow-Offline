# Load more as you scroll
Show a long list a little at a time, with a button or by itself when someone reaches the end.

## What you'll learn
- Loading one piece at a time
- Noticing when someone reaches the bottom
- Stopping two loads from happening at once

## Step 1: Ask for one piece
Most websites give you data in pieces. You tell them where to start:

```js
const items = await getItems(shown, 10);   // skip the ones already shown, then give me 10
```

## Step 2: Notice the bottom
An `IntersectionObserver` tells you when something comes into view. Watch the button under the list, and start 300 pixels early so people rarely have to wait:

```js
const observer = new IntersectionObserver((entries) => {
  if (entries[0].isIntersecting) loadMore();
}, { rootMargin: "300px" });
observer.observe(button);
```

## Step 3: One at a time
Without this check, quick scrolling would load the same piece twice:

```js
if (loading || finished) return;
loading = true;
```

## Step 4: Button or automatic?
- **Button:** best for shops and search results. People can reach the bottom of the page and find their place again.
- **Automatic:** fine for endless things like photos.

The example has both, so you can compare.

## Try it

```html try
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Load more</title>
<style>
  body { margin: 0; padding: 20px; font-family: system-ui, sans-serif; }
  ul { list-style: none; padding: 0; }
  li { padding: 18px; margin: 10px 0; border-radius: 10px; background: #eef2f7; }
  button { font: inherit; padding: 10px 18px; }
  .options { position: sticky; top: 0; background: white; padding: 10px 0; }
</style>
</head>
<body>
  <label class="options"><input type="checkbox" id="automatic"> Load more by itself</label>
  <ul id="list"></ul>
  <button id="more">Load more</button>
  <p id="status" role="status"></p>

  <script>
    // A pretend website with 45 items that takes a moment to answer
    const everything = Array.from({ length: 45 }, (_, i) => `Post number ${i + 1}`);
    async function getItems(start, count) {
      await new Promise((done) => setTimeout(done, 400));
      return everything.slice(start, start + count);
    }

    const $ = (selector) => document.querySelector(selector);
    const pieceSize = 10;
    let shown = 0;
    let loading = false;
    let finished = false;

    async function loadMore() {
      if (loading || finished) return;
      loading = true;
      $("#status").textContent = "Loading…";
      try {
        const items = await getItems(shown, pieceSize);
        for (const text of items) {
          const item = document.createElement("li");
          item.textContent = text;
          $("#list").append(item);
        }
        shown += items.length;
        finished = items.length < pieceSize;
        $("#more").hidden = finished;
        $("#status").textContent = finished ? `That's all ${shown}.` : `Showing ${shown}.`;
      } catch (error) {
        $("#status").textContent = "Couldn't load more. Try the button again.";
      }
      loading = false;
      watch();
    }

    const observer = new IntersectionObserver((entries) => {
      if (entries[0].isIntersecting) loadMore();
    }, { rootMargin: "300px" });

    // Starting to watch again also checks whether the button is still in view
    function watch() {
      observer.disconnect();
      if ($("#automatic").checked && !finished) observer.observe($("#more"));
    }

    $("#more").addEventListener("click", loadMore);
    $("#automatic").addEventListener("change", watch);
    loadMore();
  </script>
</body>
</html>
```

## Practice
1. Load 5 items at a time.
2. Write "Showing 10 of 45" instead.
3. Use it for the cards from [Cards and galleries](05-cards.html).

## If something goes wrong
- **It loads once and then stops:** if the new items don't fill the screen, the button never leaves the view, so nothing is reported. Watch it again after each load, as `watch()` does.
- **Items appear twice:** check the `loading` part from step 3.
