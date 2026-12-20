# Sections: Home, About and Contact on one page
Make navbar links change what's on the page, without opening a new HTML file.

## What you'll learn
- Putting several "pages" in one file
- Showing one and hiding the rest
- Keeping the Back button and links working

## Step 1: One section for each "page"
Give every section an `id`. Each link points to one with `#`:

```html
<nav>
  <a href="#home">Home</a>
  <a href="#about">About</a>
</nav>
<main>
  <section id="home">…</section>
  <section id="about">…</section>
</main>
```

## Step 2: Know which one was clicked
Clicking `#about` changes the end of the address, but doesn't load a new page. The browser then sends a `hashchange` event, and `location.hash` is `"#about"`:

```js
addEventListener("hashchange", show);
show();   // also run it once at the start
```

Because the address changes, the Back button works. You can also send someone a link straight to `index.html#about`.

## Step 3: Show one, hide the rest
```js
for (const section of sections) {
  section.hidden = section !== current;
}
```

`hidden` removes a section from view, and screen readers skip it too.

## Step 4: Mark the current link
`aria-current="page"` tells everyone where they are, and CSS can use it:

```css
nav a[aria-current] { background: white; color: #1f3a5f; }
```

## Try it
Click the links. Only the middle of the page changes.

```html try
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Sam's Bakery</title>
<style>
  body { margin: 0; font-family: system-ui, sans-serif; color: #222; }
  nav { position: sticky; top: 0; display: flex; flex-wrap: wrap; gap: 6px; align-items: center; padding: 12px 20px; background: #1f3a5f; color: white; }
  nav strong { margin-right: auto; }
  nav a { padding: 8px 14px; border-radius: 8px; color: white; text-decoration: none; }
  nav a:hover { background: #ffffff33; }
  nav a[aria-current] { background: white; color: #1f3a5f; }
  main { max-width: 640px; margin: auto; padding: 20px; }
  section { animation: appear 0.3s; }
  h1:focus { outline: none; }
  form { display: grid; gap: 10px; max-width: 320px; }
  input, textarea, button { font: inherit; padding: 8px; }
  @keyframes appear { from { opacity: 0; transform: translateY(10px); } }
  @media (prefers-reduced-motion: reduce) { section { animation: none; } }
</style>
</head>
<body>
  <nav aria-label="Main">
    <strong>Sam's Bakery</strong>
    <a href="#home">Home</a>
    <a href="#about">About</a>
    <a href="#contact">Contact</a>
  </nav>

  <main>
    <section id="home">
      <h1 tabindex="-1">Welcome!</h1>
      <p>Fresh bread every morning. <a href="#about">Read our story</a>.</p>
    </section>

    <section id="about">
      <h1 tabindex="-1">About us</h1>
      <p>We started with one oven and a lot of flour.</p>
    </section>

    <section id="contact">
      <h1 tabindex="-1">Contact</h1>
      <form id="form">
        <label>Your message<br><textarea id="text" rows="3" required></textarea></label>
        <button>Send</button>
      </form>
      <p id="status" role="status"></p>
    </section>
  </main>

  <script>
    const sections = [...document.querySelectorAll("main section")];
    const links = document.querySelectorAll("nav a");

    function show() {
      const id = location.hash.slice(1);
      // No match (or no # at all) shows the first section
      const current = sections.find((section) => section.id === id) ?? sections[0];

      for (const section of sections) section.hidden = section !== current;
      for (const link of links) {
        if (link.getAttribute("href") === "#" + current.id) link.setAttribute("aria-current", "page");
        else link.removeAttribute("aria-current");
      }
      document.title = `${current.querySelector("h1").textContent} | Sam's Bakery`;
      return current;
    }

    addEventListener("hashchange", () => {
      const current = show();
      scrollTo(0, 0);
      current.querySelector("h1").focus();   // screen readers read the new heading
    });
    show();

    document.querySelector("#form").addEventListener("submit", (event) => {
      event.preventDefault();
      event.target.reset();
      document.querySelector("#status").textContent = "Thanks! (This is only practice, so nothing was sent.)";
    });
  </script>
</body>
</html>
```

## Practice
1. Add a **Menu** section with a list of breads, and a link to it.
2. Change the animation so sections slide in from the side.
3. Make the contact form real with [Save a form to Google Sheets](47-save-to-google-sheets.html).

## Good to know
- **What you typed stays there** when you switch sections, because the page never reloads.
- **Hiding isn't protecting.** Anyone can see hidden sections with F12. For private things, you need a [login](66-project-login.html).
- **Separate HTML files are better** for big sites, and when you want each page to show up in search engines.

## If something goes wrong
- **A link does nothing:** the word after `#` must match the section's `id` exactly.
- **All sections show at once:** there's an error in the script. Press F12 and look in **Console**. Also check that your CSS doesn't set `display` on `section`, because that beats `hidden`.
