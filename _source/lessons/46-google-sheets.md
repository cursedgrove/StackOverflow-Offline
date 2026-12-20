# Live data from Google Sheets
Show a Google Sheet on your page, and update the page by itself when the sheet changes.

## What you'll learn
- Sharing a sheet so your page can read it
- Loading its rows with JavaScript
- Checking for changes every few seconds

## Step 1: Make the sheet
Put names in the first row and data below it:

| Name | Score |
|------|-------|
| Ana  | 12    |
| Sam  | 9     |

## Step 2: Share it
1. In the sheet, click **Share**.
2. Under **General access**, choose **Anyone with the link** and **Viewer**.
3. Click **Copy link**.

**Careful:** anyone who opens your page can find this link and read the whole sheet, including its other tabs. Never do this with private information.

## Step 3: Ask Google for the rows
Google can send a sheet as a small script that calls a function you choose. The address looks like this:

```
https://docs.google.com/spreadsheets/d/SHEET-ID/gviz/tq?headers=1&gid=0&tqx=out:json;responseHandler:myFunction
```

- `SHEET-ID` is the long code in your link, between `/d/` and `/edit`.
- `gid` is the tab. It's at the end of the address when you open that tab.
- `headers=1` says the first row holds the names.
- `responseHandler` is the function that gets the data.

**Why not `fetch`?** Google refuses `fetch` from a page you opened by double-clicking. A script works there and on a real website.

## Step 4: Keep it up to date
Google doesn't tell your page when the sheet changes, so the page asks again every few seconds:

```js
async function update() {
  // load the sheet and show it
  setTimeout(update, 5000); // then do it again in 5 seconds
}
update();
```

Starting the timer **after** loading means a slow connection never causes two loads at once.

## Try it
Without a link, this shows made-up scores that change every 5 seconds, so it works offline. To use your own sheet, paste its link between the quotes in `sheetLink`. Then change a cell in the sheet and watch the page. Changed cells flash yellow.

```html try
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Live sheet</title>
<style>
  body { margin: 0; padding: 20px; font-family: system-ui, sans-serif; }
  table { border-collapse: collapse; }
  th, td { padding: 8px 14px; border: 1px solid #ccc; text-align: left; }
  th { background: #1f3a5f; color: white; }
  .changed { animation: flash 2s; }
  @keyframes flash { from { background: gold; } }
</style>
</head>
<body>
  <h1>Scores</h1>
  <table>
    <thead><tr id="names"></tr></thead>
    <tbody id="rows"></tbody>
  </table>
  <p id="status">Loading…</p>

  <script>
    const sheetLink = ""; // paste your sheet's link here
    const seconds = 5;    // how often to check

    const names = document.querySelector("#names");
    const rows = document.querySelector("#rows");
    const status = document.querySelector("#status");

    // Load a sheet. Gives back { names: [...], rows: [[...], ...] }
    function readSheet(link) {
      return new Promise((resolve, reject) => {
        const id = link.match(/\/d\/([\w-]{20,})/)?.[1];
        const tab = link.match(/gid=(\d+)/)?.[1];
        if (!id) throw new Error("that isn't a Google Sheets link");

        const script = document.createElement("script");
        const finish = () => { clearTimeout(timer); script.remove(); };
        const fail = (message) => { finish(); reject(new Error(message)); };
        const timer = setTimeout(() => fail("Google took too long"), 15000);

        // Google's script calls this function with the data
        window.gotSheet = (answer) => {
          if (answer.status === "error") return fail(answer.errors[0].detailed_message || answer.errors[0].message);
          finish();
          // Keep only the columns that have a name in the first row
          const used = answer.table.cols.map((col, i) => i).filter((i) => answer.table.cols[i].label);
          resolve({
            names: used.map((i) => answer.table.cols[i].label),
            rows: answer.table.rows.map((row) => used.map((i) => String(row.c[i]?.f ?? row.c[i]?.v ?? ""))),
          });
        };
        script.onerror = () => fail("check your internet, and that anyone with the link can view the sheet");
        script.src = `https://docs.google.com/spreadsheets/d/${id}/gviz/tq?headers=1` +
          (tab ? `&gid=${tab}` : "") + `&tqx=out:json;responseHandler:gotSheet&time=${Date.now()}`;
        document.head.append(script);
      });
    }

    // Made-up data, used until you add a link
    const sample = { names: ["Name", "Score"], rows: [["Ana", "12"], ["Sam", "9"], ["Lee", "15"]] };
    function readSample() {
      const row = sample.rows[Math.floor(Math.random() * sample.rows.length)];
      row[1] = String(Number(row[1]) + 1);
      return structuredClone(sample);
    }

    let before = null;
    function show(sheet) {
      names.replaceChildren(...sheet.names.map((name) => {
        const th = document.createElement("th");
        th.textContent = name;
        return th;
      }));
      rows.replaceChildren(...sheet.rows.map((row, r) => {
        const tr = document.createElement("tr");
        row.forEach((text, c) => {
          const td = document.createElement("td");
          td.textContent = text;
          if (before && before.rows[r]?.[c] !== text) td.className = "changed";
          tr.append(td);
        });
        return tr;
      }));
      before = sheet;
    }

    async function update() {
      try {
        const sheet = sheetLink ? await readSheet(sheetLink) : readSample();
        // Only redraw when something is different
        if (JSON.stringify(sheet) !== JSON.stringify(before)) show(sheet);
        status.textContent = `${sheetLink ? "Live" : "Sample data"}. Last checked ${new Date().toLocaleTimeString()}`;
      } catch (error) {
        status.textContent = `Couldn't load the sheet: ${error.message}. Trying again…`;
      }
      setTimeout(update, seconds * 1000);
    }
    update();
  </script>
</body>
</html>
```

## Practice
1. Add a third column to your sheet. The page picks it up without new code.
2. Check every 30 seconds instead. That's kinder to Google if many people visit.
3. Show the scores as bars, using the [Charts](44-charts.html) lesson.

<details>
<summary>Show a hint for 3</summary>

Inside `show`, each row is a list, so `Number(row[1])` is the score. Set each bar's height from it, as the Charts lesson does.

</details>

## If something goes wrong
- **"Couldn't load the sheet":** open your sheet's link in a private window. If it asks you to sign in, repeat step 2.
- **"that isn't a Google Sheets link":** use the link from **Share**. The one from **File > Publish to web** (it has `/d/e/` in it) is a different kind.
- **The wrong tab shows:** open the right tab and copy the address from the top of the browser. It must include `gid=`.
- **A column is missing:** give it a name in the first row.
- **Some cells are empty:** Google expects each column to hold one kind of thing. In a column of numbers, words are left out. Select the column and choose **Format > Number > Plain text**.
- **It stopped updating:** very frequent checks can make Google refuse for a while. Use a bigger number for `seconds`.
- **You want to keep the sheet private, or write to it:** a page alone can't do that safely. You need a small server, or Google Apps Script.
