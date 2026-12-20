# Git: save versions and publish with one command
Go back to any earlier version of your code, and update your online site from the terminal.

## What you'll learn
- Saving versions of your project
- Undoing mistakes
- Updating your GitHub Pages site with one command

## What is Git?
Git is like save points in a game. Each save is called a **commit**. You can look at old ones, compare them and go back. It works on your computer, without internet. **GitHub** is a website that keeps a copy online.

## Step 1: Install it
On CachyOS or another Arch-based system:

```sh
sudo pacman -S --needed git github-cli
```

Then tell Git who you are. This is written into every commit, and **everyone can see it** once you put a project online. To keep your email private, use the "noreply" address from GitHub under **Settings > Emails**:

```sh
git config --global user.name "Your Name"
git config --global user.email "your-noreply-address"
git config --global init.defaultBranch main
```

## Step 2: Start in your project
```sh
cd my-site
git init
```

You only do this once for each project.

## Step 3: Save a version
```sh
git add .                       # choose what to save (. means everything)
git commit -m "Add the navbar"  # save it, with a short note
```

Commit whenever something works. `git status` shows what changed since the last commit, and it's always safe to run.

## Step 4: Look back and undo
| I want to… | Command |
|---|---|
| See my commits | `git log --oneline` |
| See what I changed | `git diff` |
| Throw away changes in a file since the last commit | `git restore index.html` |
| Get a file back from an older commit | `git restore --source=a1b2c3d index.html` |
| Undo a whole commit, but keep the history | `git revert a1b2c3d` |

Replace `a1b2c3d` with the code from `git log --oneline`.

**Careful:** `git restore` really deletes your unsaved changes. If you're not sure, commit first.

## Try it: a practice terminal
This is a small pretend version, so you can't break anything. Edit the file, then type commands. Try this:

1. `git status`
2. `git add .` and then `git commit -m "First version"`
3. Change the file, then `git diff`
4. `git restore index.html`

```html try
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Practice Git</title>
<style>
  * { box-sizing: border-box; }
  body { margin: 0; padding: 16px; font-family: system-ui, sans-serif; }
  textarea, input { width: 100%; font: 14px/1.5 monospace; padding: 10px; }
  #screen { height: 220px; overflow: auto; margin: 12px 0 0; padding: 12px; background: #16181d; color: #d6f5d6; white-space: pre-wrap; font: 14px/1.5 monospace; }
</style>
</head>
<body>
  <label>index.html<textarea id="file" rows="4" spellcheck="false">&lt;h1&gt;My site&lt;/h1&gt;</textarea></label>
  <div id="screen" role="log" aria-label="Terminal" tabindex="0"></div>
  <form id="form"><input id="command" aria-label="Command" placeholder="git status" autocomplete="off" spellcheck="false"></form>

  <script>
    const $ = (selector) => document.querySelector(selector);
    const commits = [];       // { id, note, text }
    let chosen = null;        // what "git add" picked
    let number = 0;

    const lastText = () => commits.at(-1)?.text ?? null;
    const print = (text) => {
      $("#screen").append(text + "\n");
      $("#screen").scrollTop = $("#screen").scrollHeight;
    };

    function save(note, text) {
      const id = (0xa1b2c3 + ++number * 7919).toString(16).padStart(7, "0").slice(-7);
      commits.push({ id, note, text });
      return `[main ${id}] ${note}`;
    }

    function status() {
      const now = $("#file").value;
      const before = chosen ?? lastText();
      const lines = [];
      if (chosen !== null && chosen !== lastText()) lines.push("Ready to commit:  index.html");
      if (now !== before) lines.push(before === null ? "New file:  index.html   (use git add)" : "Changed:  index.html   (use git add)");
      return lines.join("\n") || "Nothing to commit. Everything is saved.";
    }

    function diff() {
      const before = (chosen ?? lastText() ?? "").split("\n");
      const now = $("#file").value.split("\n");
      const removed = before.filter((line) => !now.includes(line)).map((line) => "- " + line);
      const added = now.filter((line) => !before.includes(line)).map((line) => "+ " + line);
      return [...removed, ...added].join("\n") || "No changes.";
    }

    function run(command) {
      let match;
      if (command === "clear") { $("#screen").textContent = ""; return ""; }
      if (command === "git status") return status();
      if (command === "git diff") return diff();
      if (/^git add (\.|-A|index\.html)$/.test(command)) { chosen = $("#file").value; return ""; }
      if ((match = command.match(/^git commit -m (["'])(.+)\1$/))) {
        if (chosen === null || chosen === lastText()) return "Nothing to commit. Use git add first.";
        const answer = save(match[2], chosen);
        chosen = null;
        return answer;
      }
      if (/^git log( --oneline)?$/.test(command)) {
        return [...commits].reverse().map((commit) => `${commit.id} ${commit.note}`).join("\n") || "No commits yet.";
      }
      if ((match = command.match(/^git restore (?:--source=(\w+) )?index\.html$/))) {
        const text = match[1] ? commits.find((commit) => commit.id === match[1])?.text : chosen ?? lastText();
        if (text == null) return "There's no such version.";
        $("#file").value = text;
        return "";
      }
      if ((match = command.match(/^git revert (\w+)$/))) {
        const index = commits.findIndex((commit) => commit.id === match[1]);
        if (index < 0) return "There's no such commit.";
        if (index !== commits.length - 1 || index === 0) return "This practice version can only undo the newest commit, and not the first one.";
        $("#file").value = commits[index - 1].text;
        return save(`Revert "${commits[index].note}"`, $("#file").value);
      }
      return "I don't know that one. Try: git status, git add ., git commit -m \"note\", git log --oneline, git diff, git restore index.html";
    }

    $("#form").addEventListener("submit", (event) => {
      event.preventDefault();
      const command = $("#command").value.trim();
      if (!command) return;
      print("$ " + command);
      const answer = run(command);
      if (answer) print(answer);
      $("#command").value = "";
    });
  </script>
</body>
</html>
```

## Step 5: Connect it to GitHub
Log in once. Choose **GitHub.com** and **HTTPS**, and log in with the browser:

```sh
gh auth login
```

**If you already uploaded your site** in [Put your site online](71-put-your-site-online.html), download that copy and work in it from now on:

```sh
gh repo clone yourname.github.io
cd yourname.github.io
```

**If you haven't,** go to your project folder, where you already made a commit, and run this. Then turn on Pages, as in step 4 of that lesson:

```sh
gh repo create yourname.github.io --public --source=. --push
```

## Step 6: Publish with one command
After changing your site, three commands put it online: `git add`, `git commit` and `git push`. Make your own command that does all three:

```sh
git config --global alias.publish '!f() { git add -A && git commit -m "${1:-Update site}" && git push; }; f'
```

From now on:

```sh
git publish "Add photos"
```

Your site updates a few minutes later.

## Never commit secrets
Passwords and keys stay in the history, even if you delete them later. List files that Git should skip in a file called `.gitignore`:

```
.env
*.db
target/
```

If a secret does go online, change it right away. Deleting it isn't enough.

## If something goes wrong
- **"nothing to commit":** you haven't saved the file in your editor, or it's already committed.
- **"rejected … fetch first":** the online copy has changes you don't have. Run `git pull --rebase`, then publish again.
- **A strange text editor opens:** Git wants a note. In Vim, type `:wq` and press Enter. Next time, add `-m "note"`.
- **"not a git repository":** you're in the wrong folder. Use `cd` to go to your project.
