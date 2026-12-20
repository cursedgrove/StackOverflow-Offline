# Project: a chat page
Build a chat page, and see messages go from one tab to another.

## What you'll build
A chat with names, times and message bubbles. It works between tabs of the same browser. At the end, you'll see what it needs to work between computers.

## Step 1: What's in a message?
```js
const message = { name: "Sam", text: "Hi!", time: Date.now() };
```

`Date.now()` is the time in milliseconds. It's just a number, so it's easy to save.

## Step 2: Show it safely
Other people write the messages, so always use `textContent`. With `innerHTML`, someone could send code that runs on everyone's page.

## Step 3: Tell the other tabs
Tabs of the same site share `localStorage`. When one tab changes it, every **other** tab gets a `storage` event:

```js
addEventListener("storage", (event) => {
  if (event.key === "chat") draw();
});
```

The tab that made the change doesn't get the event, so it has to draw by itself.

## Step 4: Scroll down, but politely
Only jump to the newest message if the person was already at the bottom. Otherwise, you'd interrupt someone who is reading older ones:

```js
const atBottom = box.scrollHeight - box.scrollTop - box.clientHeight < 40;
```

## Try it
Click **Download as index.html**, then open the file in two tabs. Pick a different name in each one and start chatting.

```html try
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Chat</title>
<style>
  * { box-sizing: border-box; }
  body { margin: 0; height: 100vh; display: flex; flex-direction: column; font-family: system-ui, sans-serif; color: #222; background: #eef1f5; }
  header { display: flex; flex-wrap: wrap; gap: 10px; align-items: center; padding: 10px 14px; background: #1f3a5f; color: white; }
  header label { margin-left: auto; }
  input, button { font: inherit; padding: 8px 12px; border: 1px solid #bbb; border-radius: 8px; }
  #name { width: 110px; }
  #messages { flex: 1; overflow-y: auto; padding: 14px; display: flex; flex-direction: column; gap: 10px; }
  .message { max-width: 75%; align-self: flex-start; padding: 8px 12px; border-radius: 14px; background: white; overflow-wrap: anywhere; white-space: pre-wrap; }
  .message.mine { align-self: flex-end; background: #1f5fbf; color: white; }
  .message small { display: block; opacity: 0.85; }
  form { display: flex; gap: 8px; padding: 10px 14px; background: white; }
  #text { flex: 1; min-width: 0; }
</style>
</head>
<body>
  <header>
    <strong>Chat</strong>
    <label>Your name <input id="name" maxlength="20"></label>
    <button id="clear">Clear</button>
  </header>
  <div id="messages" role="log" aria-label="Messages" tabindex="0"></div>
  <form id="form">
    <input id="text" aria-label="Message" placeholder="Write a message" maxlength="500" autocomplete="off" required>
    <button>Send</button>
  </form>

  <script>
    const $ = (selector) => document.querySelector(selector);
    const box = $("#messages");
    const load = () => JSON.parse(localStorage.getItem("lesson-chat")) ?? [];

    // Each tab keeps its own name and its own id
    const me = sessionStorage.getItem("lesson-chat-id") ?? String(Math.random());
    sessionStorage.setItem("lesson-chat-id", me);
    $("#name").value = sessionStorage.getItem("lesson-chat-name") ?? "Guest " + Math.floor(Math.random() * 100);
    $("#name").addEventListener("input", () => sessionStorage.setItem("lesson-chat-name", $("#name").value));

    function draw() {
      const atBottom = box.scrollHeight - box.scrollTop - box.clientHeight < 40;
      box.replaceChildren(...load().map((message) => {
        const bubble = document.createElement("div");
        const about = document.createElement("small");
        const time = new Date(message.time).toLocaleTimeString([], { hour: "numeric", minute: "2-digit" });
        bubble.className = message.from === me ? "message mine" : "message";
        about.textContent = `${message.name}, ${time}`;
        bubble.append(about, message.text);
        return bubble;
      }));
      if (box.childElementCount === 0) box.textContent = "No messages yet. Say hi!";
      if (atBottom) box.scrollTop = box.scrollHeight;
    }

    $("#form").addEventListener("submit", (event) => {
      event.preventDefault();
      const text = $("#text").value.trim();
      if (!text) return;
      const message = { from: me, name: $("#name").value.trim() || "Guest", text, time: Date.now() };
      localStorage.setItem("lesson-chat", JSON.stringify([...load(), message].slice(-200)));   // keep the last 200
      $("#text").value = "";
      draw();
      box.scrollTop = box.scrollHeight;   // you always want to see your own message
    });

    $("#clear").addEventListener("click", () => {
      localStorage.removeItem("lesson-chat");
      draw();
    });

    // Another tab sent or cleared something. The key is null if everything was cleared.
    addEventListener("storage", (event) => {
      if (event.key === "lesson-chat" || event.key === null) draw();
    });
    draw();
  </script>
</body>
</html>
```

## Make it your own
1. Add buttons that send 👍 or 😂.
2. Give every name its own color.
3. Show "Today" and "Yesterday" between messages.

## Chatting between computers
A web page can't send a message straight to a stranger's computer. Both need a **server** in the middle that passes messages on:

1. Each page opens a connection that stays open, called a **WebSocket**.
2. You send a message to the server.
3. The server sends it to everyone who is connected.

On the page, the code stays small:

```js
const socket = new WebSocket("wss://your-server.example/chat");
socket.addEventListener("message", (event) => show(JSON.parse(event.data)));
socket.send(JSON.stringify(message));
```

The server is the bigger job. A public chat also needs logins, limits on how fast people can send, and a way to remove bad messages. Press `/` and search for "WebSocket" to learn more.
