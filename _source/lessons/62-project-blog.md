# Project: a blog
Build a blog with a list of posts, a page for each post, topics and search.

## What you'll build
One HTML file that acts like many pages. To add a post, you add it to a list.

## Step 1: Posts are data
```js
const posts = [
  {
    id: "first-post",
    title: "Hello, world",
    date: "2026-12-01",
    topics: ["news"],
    text: `First paragraph.

Second paragraph.`,
  },
];
```

Backticks let the text go over several lines. The empty line separates paragraphs.

## Step 2: Use the address to pick the page
The part after `#` in an address is called the **hash**. Changing it doesn't load a new page, but it does go in the browser's history, so the Back button and links to one post both work:

- `index.html` shows the list
- `index.html#first-post` shows that post

```js
addEventListener("hashchange", draw);
const post = posts.find((post) => post.id === location.hash.slice(1));
```

## Step 3: Turn text into paragraphs
```js
for (const part of post.text.split("\n\n")) {
  const paragraph = document.createElement("p");
  paragraph.textContent = part;
  article.append(paragraph);
}
```

## Step 4: Write dates for people
Save dates as `2026-12-01`, because they sort correctly as text. Turn them into words only when you show them. Adding `T00:00` keeps the right day in every time zone:

```js
new Date(post.date + "T00:00").toLocaleDateString("en-US", { dateStyle: "long" });
```

## Try it

```html try
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>My blog</title>
<style>
  body { margin: 0 auto; max-width: 640px; padding: 24px; font: 1.05rem/1.6 Georgia, serif; color: #222; }
  header { border-bottom: 2px solid #222; margin-bottom: 20px; }
  a { color: #1f5fbf; }
  input, button { font: inherit; padding: 6px 12px; }
  .date { color: #666; font-size: 0.9rem; }
  .topics { display: flex; flex-wrap: wrap; gap: 8px; margin: 14px 0; }
  .topics button { border: 1px solid #999; border-radius: 99px; background: white; color: #222; cursor: pointer; }
  .topics [aria-pressed="true"] { background: #222; color: white; }
  article h2 { margin-bottom: 0; }
</style>
</head>
<body>
  <header><h1>My blog</h1></header>

  <section id="home">
    <input id="search" type="search" placeholder="Search posts" aria-label="Search posts">
    <div class="topics" id="topics"></div>
    <div id="list"></div>
  </section>
  <article id="post" hidden></article>

  <script>
    const posts = [
      {
        id: "bread",
        title: "My first bread",
        date: "2026-12-12",
        topics: ["food"],
        text: `I baked bread for the first time, and it only burned a little.

Next time I'll set a timer.`,
      },
      {
        id: "blog-made",
        title: "How I made this blog",
        date: "2026-12-05",
        topics: ["coding", "news"],
        text: `This whole blog is one HTML file.

The posts are a list, and JavaScript draws them.

Adding a post takes about a minute.`,
      },
      {
        id: "hello",
        title: "Hello, world",
        date: "2026-12-01",
        topics: ["news"],
        text: `Welcome! I'll write here about cooking and code.`,
      },
    ];
    posts.sort((a, b) => b.date.localeCompare(a.date));   // newest first

    const $ = (selector) => document.querySelector(selector);
    const make = (tag, text, className = "") => {
      const element = document.createElement(tag);
      element.textContent = text;
      element.className = className;
      return element;
    };
    const niceDate = (date) => new Date(date + "T00:00").toLocaleDateString("en-US", { dateStyle: "long" });
    const linkTo = (id, text) => {
      const link = make("a", text);
      link.href = "#" + id;
      link.addEventListener("click", (event) => {
        event.preventDefault();
        location.hash = id;      // this calls draw, through hashchange
      });
      return link;
    };

    let topic = "all";

    function drawList() {
      const words = $("#search").value.trim().toLowerCase();
      const found = posts.filter((post) =>
        (topic === "all" || post.topics.includes(topic)) &&
        `${post.title} ${post.text}`.toLowerCase().includes(words));

      $("#list").replaceChildren(...found.map((post) => {
        const item = document.createElement("article");
        const title = document.createElement("h2");
        title.append(linkTo(post.id, post.title));
        item.append(title, make("p", niceDate(post.date), "date"), make("p", post.text.split("\n\n")[0]));
        return item;
      }));
      if (found.length === 0) $("#list").textContent = "No posts found.";

      const topics = ["all", ...new Set(posts.flatMap((post) => post.topics))];
      $("#topics").replaceChildren(...topics.map((name) => {
        const button = make("button", name);
        button.setAttribute("aria-pressed", name === topic);
        button.addEventListener("click", () => {
          topic = name;
          drawList();
          $("#topics [aria-pressed=true]").focus();
        });
        return button;
      }));
    }

    function drawPost(post) {
      $("#post").replaceChildren(
        linkTo("", "← All posts"),
        make("h2", post.title),
        make("p", `${niceDate(post.date)} · ${post.topics.join(", ")}`, "date"),
        ...post.text.split("\n\n").map((part) => make("p", part)),
      );
    }

    function draw() {
      const post = posts.find((post) => post.id === location.hash.slice(1));
      $("#home").hidden = Boolean(post);
      $("#post").hidden = !post;
      document.title = post ? `${post.title} – My blog` : "My blog";
      if (post) drawPost(post);
      else drawList();
      scrollTo(0, 0);
    }

    addEventListener("hashchange", draw);
    $("#search").addEventListener("input", drawList);
    draw();
  </script>
</body>
</html>
```

## Make it your own
1. Write your own first post.
2. Show how long each post takes to read: count the words and divide by 200.
3. Add a picture to each post.
4. Add "Newer" and "Older" links under each post.

## Good to know
- **Visitors can't add posts.** You change the file and upload it again. See [Put your site online](71-put-your-site-online.html).
- **You could write posts in a spreadsheet** with [Live data from Google Sheets](46-google-sheets.html).
- **For a big blog,** look up "static site generator". It makes a real page for each post, which search engines handle better.
