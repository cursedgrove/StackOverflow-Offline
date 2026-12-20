# Notifications: pop-up messages
Show short messages like "Saved!" in the corner, with an Undo button.

## What you'll learn
- Messages that go away by themselves
- Making sure screen readers read them out
- Undoing an action

## Step 1: A place for the messages
```html
<div id="messages" role="status"></div>
```

`role="status"` makes screen readers read new messages. The box has to be on the page from the start, even while it's empty.

## Step 2: Add a message, then remove it
```js
function notify(text) {
  const message = document.createElement("div");
  message.textContent = text;
  messages.append(message);
  setTimeout(() => message.remove(), 5000);
}
```

## Step 3: Don't rush people
- Give them at least 5 seconds, and more if there's a button.
- Wait while the mouse or keyboard is on the message.
- Leave errors open until they're closed.

## Step 4: Undo is better than "Are you sure?"
Remove the item right away, but remember it. If they click **Undo**, put it back in the same place:

```js
const [removed] = items.splice(index, 1);
notify(`Deleted ${removed}.`, { undo: () => items.splice(index, 0, removed) });
```

## Try it

```html try
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Messages</title>
<style>
  body { margin: 0; padding: 20px; font-family: system-ui, sans-serif; }
  button { font: inherit; padding: 6px 12px; }
  li { margin: 8px 0; }
  #messages { position: fixed; right: 16px; bottom: 16px; display: grid; gap: 10px; width: min(320px, calc(100vw - 32px)); }
  .message { display: flex; align-items: center; gap: 10px; padding: 12px 14px; border-radius: 10px; background: #222; color: white; box-shadow: 0 6px 20px rgb(0 0 0 / 30%); animation: arrive 0.25s; }
  .message.error { background: #a32020; }
  .message span { flex: 1; overflow-wrap: anywhere; }
  .message button { background: none; color: white; border: 1px solid #ffffff88; border-radius: 6px; }
  @keyframes arrive { from { transform: translateY(20px); opacity: 0; } }
  @media (prefers-reduced-motion: reduce) { .message { animation: none; } }
</style>
</head>
<body>
  <button id="save">Save</button>
  <button id="fail">Cause an error</button>
  <h2>Snacks</h2>
  <ul id="list"></ul>
  <div id="messages" role="status"></div>

  <script>
    const messages = document.querySelector("#messages");

    function notify(text, { error = false, undo, seconds = undo ? 8 : 5 } = {}) {
      const message = document.createElement("div");
      message.className = error ? "message error" : "message";
      const words = document.createElement("span");
      words.textContent = text;
      message.append(words);

      const addButton = (label, name, action) => {
        const button = document.createElement("button");
        button.textContent = label;
        button.setAttribute("aria-label", name);
        button.addEventListener("click", () => {
          stop();
          message.remove();
          action?.();
        });
        message.append(button);
      };
      if (undo) addButton("Undo", "Undo", undo);
      addButton("✕", "Close message");

      // Errors stay. Other messages wait while someone is using them.
      let timer;
      const stop = () => clearTimeout(timer);
      const start = () => {
        stop();
        if (!error) timer = setTimeout(() => message.remove(), seconds * 1000);
      };
      message.addEventListener("mouseenter", stop);
      message.addEventListener("mouseleave", start);
      message.addEventListener("focusin", stop);
      message.addEventListener("focusout", start);

      messages.append(message);
      start();
    }

    const snacks = ["Apples", "Popcorn", "Crackers"];
    function draw() {
      const list = document.querySelector("#list");
      list.replaceChildren(...snacks.map((snack, index) => {
        const item = document.createElement("li");
        const button = document.createElement("button");
        button.textContent = "Delete";
        button.setAttribute("aria-label", `Delete ${snack}`);
        button.addEventListener("click", () => {
          const [removed] = snacks.splice(index, 1);
          draw();
          notify(`Deleted ${removed}.`, { undo: () => { snacks.splice(index, 0, removed); draw(); } });
        });
        item.append(`${snack} `, button);
        return item;
      }));
    }
    draw();

    document.querySelector("#save").addEventListener("click", () => notify("Saved!"));
    document.querySelector("#fail").addEventListener("click", () => notify("Couldn't save. Check your internet.", { error: true }));
  </script>
</body>
</html>
```

## Practice
1. Move the messages to the top of the page.
2. Add a green "success" look.
3. Allow only three messages at once by removing the oldest.

## Good to know
These messages only show while your page is open. Messages from the computer itself need the person's permission. Search for "Notifications API" to read about those.
