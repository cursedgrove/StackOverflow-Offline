# CSS project: a profile page
Use everything from this section to turn a plain page into a nice one.

## The plan
| Part | Lesson |
|---|---|
| Matching colors | Colors and text |
| Names for each part | Classes |
| Room to breathe | Spacing |
| Buttons in a row | Flexbox |
| Numbers in columns | Grid |
| The little green dot | Position |

## Step by step
Work from big to small. That's how many designers do it:

1. **Page:** background, font and text color.
2. **Boxes:** the card's width, padding and rounded corners.
3. **Layout:** what goes next to what.
4. **Details:** shadows, hover colors and small text.

Delete everything inside `<style>` to see the plain page. Then build it back up in your own way. **Start over** brings the finished version back.

## Try it

```html try
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Profile</title>
<style>
  /* Page */
  * { box-sizing: border-box; }
  body { margin: 0; padding: 40px 20px; background: hsl(260 50% 94%); color: hsl(260 30% 20%); font-family: sans-serif; line-height: 1.5; }

  /* Box */
  .card { max-width: 340px; margin: 0 auto; padding: 30px; border-radius: 20px; background: white; text-align: center; box-shadow: 0 10px 30px hsl(260 40% 50% / 25%); }

  /* Picture with a dot */
  .face { position: relative; width: 110px; height: 110px; margin: 0 auto; display: flex; justify-content: center; align-items: center; border-radius: 50%; background: hsl(260 60% 88%); font-size: 60px; }
  .online { position: absolute; right: 6px; bottom: 6px; width: 22px; height: 22px; border: 3px solid white; border-radius: 50%; background: limegreen; }

  h1 { margin: 14px 0 0; }
  .job { margin: 0 0 20px; color: hsl(260 15% 45%); }

  /* Numbers */
  .numbers { display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 10px; margin: 20px 0; padding: 0; list-style: none; }
  .numbers strong { display: block; font-size: 22px; }

  /* Buttons */
  .buttons { display: flex; gap: 10px; }
  .buttons a { flex: 1; padding: 12px; border-radius: 10px; background: hsl(260 60% 50%); color: white; text-decoration: none; }
  .buttons a:hover { background: hsl(260 60% 40%); }
  .buttons .light { background: hsl(260 60% 92%); color: hsl(260 60% 35%); }
  .buttons .light:hover { background: hsl(260 60% 86%); }
</style>
</head>
<body>
  <div class="card">
    <div class="face">🦊<span class="online"></span></div>
    <h1>Robin Fox</h1>
    <p class="job">Makes tiny websites</p>
    <ul class="numbers">
      <li><strong>12</strong> Projects</li>
      <li><strong>340</strong> Friends</li>
      <li><strong>5</strong> Prizes</li>
    </ul>
    <div class="buttons">
      <a href="#follow">Follow</a>
      <a href="#message" class="light">Message</a>
    </div>
  </div>
</body>
</html>
```

## Make it your own
1. Change every `260` to another hue.
2. Put your own name and numbers in.
3. Add a second card next to the first one.

## What next?
- [Page layout](02-page-layout.html) and [Navbar](03-navbar.html) use the same ideas for a whole site.
- [Animation](10-animation.html) makes things move.
- [JavaScript from zero](21-js-first-steps.html) makes the buttons do something.
