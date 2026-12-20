# Put your site online
Put your site on the internet for free, change it later, and use your own address.

## What you'll learn
- Getting your folder ready
- Free hosting with GitHub Pages
- Using your own name, like `yourname.com`

You need internet for this one. Websites move their buttons around, so yours may look a little different from these steps (checked in December 2026).

## Step 1: Get your folder ready
- The first page must be called **`index.html`**, in small letters.
- Use small letters and no spaces in file names. `My Photo.JPG` and `my photo.jpg` can be the same file on your computer, but not online.
- Links must not point to your own computer. Write `photo.jpg`, never `/home/me/site/photo.jpg` or `C:\site\photo.jpg`.
- Remove anything private. **Everyone can see every file you upload.**

The checker below finds most of these problems.

## Step 2: Make a place for it
1. Make a free account on **github.com**. Your username will be part of the address.
2. Click **+** at the top, then **New repository**. A repository is an online folder.
3. Name it **`username.github.io`**, with your own username in small letters.
4. Choose **Public**, then click **Create repository**.

## Step 3: Upload your files
1. On the new page, click **uploading an existing file**. If you don't see it, choose **Add file > Upload files**.
2. Drag in everything **inside** your folder, not the folder itself.
3. Click **Commit changes**. That means "save".

## Step 4: Turn on the website
1. Open **Settings**, then **Pages**.
2. Under **Source**, choose **Deploy from a branch**.
3. Under **Branch**, pick **main** and **/ (root)**, then click **Save**.
4. Wait a few minutes, sometimes up to 10. Then open `https://username.github.io`.

## Changing your site later
Upload the changed files again in the same way. Files with the same name are replaced. You can also open a file on GitHub and click the pencil. If you still see the old page, wait a bit and press Ctrl+Shift+R.

Uploading by hand gets old quickly. Once you update often, learn **Git**, which sends only what changed.

## Using your own address
You pay for a name like `yourname.com` every year, at a company called a **registrar**. Check the price for the second year, because the first one is often cheaper.

1. On GitHub, go to **Settings > Pages > Custom domain**. Type `www.yourname.com` and click **Save**. Do this **before** step 2, so nobody else can claim your address there.
2. At your registrar, open the **DNS** settings and add these:

| Type | Name | Value |
|---|---|---|
| CNAME | `www` | `username.github.io` |
| A | `@` | `185.199.108.153` |
| A | `@` | `185.199.109.153` |
| A | `@` | `185.199.110.153` |
| A | `@` | `185.199.111.153` |

3. Wait. It can take up to a day.
4. Back on GitHub, turn on **Enforce HTTPS**. Visitors then get the safe `https://` version.

DNS is the internet's address book. These lines tell it which computers have your site.

## Other free places
- **Netlify** and **Cloudflare Pages** also let you drag in a folder.
- They can be a better fit for some sites. GitHub Pages **doesn't allow online shops** or other sites that are mainly for doing business.
- All of these only send files. Logins, private data and saving things for visitors need a server as well.

## Try it: is your page ready?
Paste the code of your page into the big box and click **Check**. Nothing is sent anywhere.

```html try
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Page checker</title>
<style>
  body { margin: 0; padding: 20px; font-family: system-ui, sans-serif; color: #222; }
  textarea { width: 100%; height: 200px; box-sizing: border-box; font: 13px/1.5 monospace; }
  button { font: inherit; padding: 8px 16px; margin-top: 8px; }
  li { margin: 8px 0; overflow-wrap: anywhere; }
</style>
</head>
<body>
  <h1>Is my page ready?</h1>
  <textarea id="code" aria-label="Your page's code" spellcheck="false">
&lt;html&gt;
&lt;body&gt;
  &lt;h1&gt;My trip&lt;/h1&gt;
  &lt;img src="C:\Pictures\Beach.JPG"&gt;
  &lt;a href="about me.html"&gt;About&lt;/a&gt;
&lt;/body&gt;
&lt;/html&gt;</textarea>
  <button id="check">Check</button>
  <p id="status" role="status"></p>
  <ul id="problems"></ul>

  <script>
    function findProblems(code) {
      const page = new DOMParser().parseFromString(code, "text/html");   // reads the page without running it
      const problems = [];

      if (!/^\s*<!doctype html>/i.test(code)) problems.push("Start the file with <!DOCTYPE html>.");
      if (!page.title.trim()) problems.push("Add a <title>. It's the text on the tab and in search results.");
      if (!page.documentElement.lang) problems.push('Add the language, like <html lang="en">.');
      if (!page.querySelector("meta[name=viewport]")) problems.push("Add the viewport tag, or the page will be tiny on phones.");
      if (!page.querySelector("meta[name=description]")) problems.push("Add a description. Search engines may show it.");

      for (const image of page.querySelectorAll("img:not([alt])")) {
        problems.push(`Describe this picture with alt="…": ${image.getAttribute("src")}`);
      }
      for (const element of page.querySelectorAll("[src], [href]")) {
        const address = element.getAttribute("src") ?? element.getAttribute("href");
        if (/^(file:|[a-z]:[\\/]|\/(home|users)\/)/i.test(address)) {
          problems.push(`This only works on your computer: ${address}`);
        } else if (/^http:/i.test(address)) {
          problems.push(`Use https:// instead of http://, if that site has it: ${address}`);
        } else if (!/^([a-z]+:|\/\/|#)/i.test(address)) {
          const file = address.split(/[?#]/)[0];
          if (/\s|[A-Z]/.test(file)) problems.push(`Use small letters and no spaces, here and in the file's name: ${address}`);
        }
      }
      return problems;
    }

    document.querySelector("#check").addEventListener("click", () => {
      const problems = findProblems(document.querySelector("#code").value);
      document.querySelector("#status").textContent =
        problems.length ? `Things to fix: ${problems.length}` : "Looks good! 🎉";
      document.querySelector("#problems").replaceChildren(...problems.map((text) => {
        const item = document.createElement("li");
        item.textContent = text;
        return item;
      }));
    });
  </script>
</body>
</html>
```

## Practice
1. Fix every problem in the example until the checker says it looks good.
2. Check your own page, then put it online.
3. Open your site on a phone.

## If something goes wrong
- **404, "There isn't a GitHub Pages site here":** check that `index.html` isn't inside another folder, and that Pages is turned on. Then wait 10 minutes.
- **The page has no colors or pictures:** a file name doesn't match. Press F12, open **Network**, and reload. Anything red wasn't found.
- **It works at home but not online:** look for capital letters that differ between the file name and the link.
