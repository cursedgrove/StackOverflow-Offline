# Save a form to Google Sheets
Add a new row to your Google Sheet every time someone fills in a form on your page.

## What you'll learn
- Writing a small script that runs on Google's computers
- Sending a form to it
- Telling people whether it worked

## Step 1: Make the sheet
Make a new Google Sheet. Put these names in the first row: **Time**, **Name**, **Message**.

Unlike [Live data from Google Sheets](46-google-sheets.html), you **don't** need to share this one. Keep it private.

## Step 2: Add the script
In the sheet, choose **Extensions > Apps Script**. Delete what's there and paste this:

```js
function doPost(e) {
  const clean = (text) => {
    text = String(text || "").slice(0, 1000);            // no giant messages
    return /^[=+\-@]/.test(text) ? "'" + text : text;    // don't run text as a formula
  };
  const lock = LockService.getScriptLock();
  lock.waitLock(10000);                                  // one person at a time
  try {
    const sheet = SpreadsheetApp.getActiveSpreadsheet().getSheets()[0];
    sheet.appendRow([new Date(), clean(e.parameter.name), clean(e.parameter.message)]);
  } finally {
    lock.releaseLock();
  }
  return ContentService.createTextOutput(JSON.stringify({ ok: true }))
    .setMimeType(ContentService.MimeType.JSON);
}
```

Google runs `doPost` each time your form is sent. Click the **Save** icon.

## Step 3: Turn it on
1. Click **Deploy > New deployment**.
2. Click the gear next to **Select type** and choose **Web app**.
3. Set **Execute as** to **Me**, and **Who has access** to **Anyone**.
4. Click **Deploy**, and allow access when Google asks. Google may warn that it hasn't checked the app. That's expected, because you wrote it yourself.
5. Copy the **Web app URL**. It ends in `/exec`.

**Careful:** anyone can send rows to this address. They can't read your sheet with it, but you may get junk. Don't ask for passwords or other private information.

## Step 4: Send the form
```js
const response = await fetch(scriptLink, {
  method: "POST",
  body: new URLSearchParams(new FormData(form)),
});
const answer = await response.json();
```

`FormData` collects every box that has a `name`. Those names must match the script: `e.parameter.name` and `e.parameter.message`.

## Try it
Without a link, rows go into a pretend sheet under the form, so it works offline. To use your real sheet, paste the web app address between the quotes in `scriptLink`.

```html try
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Guest book</title>
<style>
  body { margin: 0; padding: 20px; font-family: system-ui, sans-serif; }
  form { display: grid; gap: 12px; max-width: 360px; }
  label { display: grid; gap: 4px; }
  input, textarea, button { font: inherit; padding: 8px; }
  table { border-collapse: collapse; margin-top: 12px; }
  th, td { border: 1px solid #ccc; padding: 6px 12px; text-align: left; overflow-wrap: anywhere; }
</style>
</head>
<body>
  <h1>Guest book</h1>
  <form id="form">
    <label>Your name <input name="name" maxlength="100" required></label>
    <label>Message <textarea name="message" maxlength="1000" rows="3" required></textarea></label>
    <button id="send">Send</button>
  </form>
  <p id="status" role="status"></p>

  <div id="pretend" hidden>
    <h2>Pretend sheet</h2>
    <table>
      <thead><tr><th>Time</th><th>Name</th><th>Message</th></tr></thead>
      <tbody id="rows"></tbody>
    </table>
  </div>

  <script>
    const scriptLink = ""; // paste your web app address here (it ends in /exec)

    const form = document.querySelector("#form");
    const send = document.querySelector("#send");
    const status = document.querySelector("#status");

    async function save(data) {
      if (!scriptLink) return pretendToSave(data);
      const response = await fetch(scriptLink, { method: "POST", body: new URLSearchParams(data) });
      const answer = await response.json();
      if (!answer.ok) throw new Error("the script didn't save it");
    }

    function pretendToSave(data) {
      const row = document.createElement("tr");
      for (const text of [new Date().toLocaleTimeString(), data.get("name"), data.get("message")]) {
        const cell = document.createElement("td");
        cell.textContent = text;
        row.append(cell);
      }
      document.querySelector("#rows").append(row);
      document.querySelector("#pretend").hidden = false;
    }

    form.addEventListener("submit", async (event) => {
      event.preventDefault();       // stay on this page
      send.disabled = true;         // no double clicks
      status.textContent = "Sending…";
      try {
        await save(new FormData(form));
        status.textContent = "Thanks! Your message was saved.";
        form.reset();
      } catch (error) {
        status.textContent = `Couldn't confirm that it was saved: ${error.message}`;
      }
      send.disabled = false;
    });
  </script>
</body>
</html>
```

## Practice
1. Add an **Email** box. You need a new `<input name="email">`, a new column, and `clean(e.parameter.email)` in the script.
2. Show the messages on your page using [Live data from Google Sheets](46-google-sheets.html). You'd have to share the sheet for that, so anyone could read it all.

## If something goes wrong
- **You changed the script but nothing is different:** saving isn't enough. Choose **Deploy > Manage deployments**, click the pencil, set **Version** to **New version**, and click **Deploy**.
- **"Couldn't confirm that it was saved":** look in the sheet first, because the row may be there. Then check that the address ends in `/exec` and that access is **Anyone**.
- **The row has empty cells:** the `name` of each box must match the word after `e.parameter.` in the script.
- **You want to stop it:** choose **Deploy > Manage deployments**, then archive the deployment.
