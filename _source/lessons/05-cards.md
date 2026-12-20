# Cards and galleries
Build a grid of cards that fits any screen without media queries.

## What you'll learn
- A grid that picks its own number of columns
- Hover effects
- Keeping pictures the same size

## Step 1: The HTML
Each card is one `<article>` inside a shared container:

```html
<div class="cards">
  <article class="card">
    <div class="picture">🌊</div>
    <h2>Ocean</h2>
    <p>Deep and blue.</p>
  </article>
</div>
```

## Step 2: The automatic grid
This one line does most of the work:

```css
.cards {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
  gap: 16px;
}
```

It means: fit as many columns as you can, each at least `180px` wide, and share any extra space.

## Step 3: A hover effect
```css
.card { transition: transform 0.2s, box-shadow 0.2s; }
.card:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 20px rgb(0 0 0 / 20%);
}
```

## Using real pictures
Replace the emoji `<div>` with `<img src="ocean.jpg" alt="Waves on a beach">` and add this, so pictures of different shapes line up:

```css
.card img {
  width: 100%;
  aspect-ratio: 4 / 3;
  object-fit: cover;   /* crop instead of stretching */
}
```

## Try it

```html try
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Cards</title>
<style>
  body { margin: 0; padding: 20px; font-family: system-ui, sans-serif; background: #f2f4f7; color: #222; }
  .cards {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
    gap: 16px;
  }
  .card {
    background: white;
    border-radius: 12px;
    overflow: hidden;
    transition: transform 0.2s, box-shadow 0.2s;
  }
  .card:hover {
    transform: translateY(-4px);
    box-shadow: 0 8px 20px rgb(0 0 0 / 20%);
  }
  .card h2, .card p { margin: 12px 16px; }
  .picture { font-size: 3rem; text-align: center; padding: 24px; background: #dbe7f5; }
</style>
</head>
<body>
  <div class="cards">
    <article class="card"><div class="picture">🌊</div><h2>Ocean</h2><p>Deep and blue.</p></article>
    <article class="card"><div class="picture">🏔️</div><h2>Mountain</h2><p>Tall and cold.</p></article>
    <article class="card"><div class="picture">🌵</div><h2>Desert</h2><p>Dry and quiet.</p></article>
    <article class="card"><div class="picture">🌲</div><h2>Forest</h2><p>Green and calm.</p></article>
  </div>
</body>
</html>
```

## Practice
1. Add two more cards. You don't need to change any CSS.
2. Change `180px` to `300px` and see how many columns fit.
3. Make each picture a different background color.

## If something goes wrong
- **Pictures look squashed:** add `object-fit: cover`.
- **Corners of the picture stick out:** the card needs `overflow: hidden`.
