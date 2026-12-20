# Photo gallery with zoom
Click a small picture to see it big, move to the next one, and click again to zoom in.

## What you'll learn
- Opening a picture in a `<dialog>`
- Going through pictures with buttons and arrow keys
- Zooming in where the person clicked

## Step 1: Buttons with pictures
Put each small picture in a `<button>`, so it also works with a keyboard:

```html
<button><img src="beach.jpg" alt="Beach at sunset"></button>
```

## Step 2: One big viewer
You only need one `<dialog>`. Each click changes the picture inside it. `showModal()` darkens the page behind it, and Esc closes it without any extra code.

## Step 3: Next and previous
`%` gives the remainder of a division, so after the last picture you're back at the first. Adding `photos.length` first keeps the number from going below zero:

```js
current = (index + photos.length) % photos.length;
```

## Step 4: Zoom where they clicked
`transform-origin` is the point that stays still while the picture grows:

```js
big.style.transformOrigin = `${event.offsetX}px ${event.offsetY}px`;
big.classList.toggle("zoomed");
```

## Try it
The pictures here are drawn with code so that they work offline. For your own, put files next to your page and write `src: "beach.jpg"`.

```html try
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Gallery</title>
<style>
  body { margin: 0; padding: 20px; font-family: system-ui, sans-serif; }
  .gallery { display: grid; grid-template-columns: repeat(auto-fill, minmax(130px, 1fr)); gap: 10px; }
  .gallery button { padding: 0; border: 0; border-radius: 10px; overflow: hidden; cursor: zoom-in; }
  .gallery img { display: block; width: 100%; aspect-ratio: 4 / 3; object-fit: cover; transition: transform 0.3s; }
  .gallery button:hover img { transform: scale(1.08); }

  dialog { border: 0; padding: 0; background: none; color: white; width: min(90vw, 800px); max-width: none; }
  dialog::backdrop { background: rgb(0 0 0 / 85%); }
  .frame { overflow: hidden; border-radius: 10px; }
  #big { display: block; width: 100%; max-height: 70vh; object-fit: contain; cursor: zoom-in; transition: transform 0.3s; }
  #big.zoomed { transform: scale(2.5); cursor: zoom-out; }
  .controls { display: flex; align-items: center; gap: 10px; margin-top: 10px; }
  .controls p { flex: 1; text-align: center; margin: 0; }
  .controls button { font: inherit; padding: 8px 14px; }
  @media (prefers-reduced-motion: reduce) { img { transition: none !important; } }
</style>
</head>
<body>
  <h1>My photos</h1>
  <div class="gallery" id="gallery"></div>

  <dialog id="viewer" aria-label="Photo viewer">
    <div class="frame"><img id="big" alt=""></div>
    <div class="controls">
      <button id="previous" aria-label="Previous photo">←</button>
      <p id="caption" role="status"></p>
      <button id="next" aria-label="Next photo">→</button>
      <button id="close">Close</button>
    </div>
  </dialog>

  <script>
    // Draws a simple landscape, so this page needs no files
    const draw = (sky, sun, hill) => "data:image/svg+xml," + encodeURIComponent(
      `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 300"><rect width="400" height="300" fill="${sky}"/><circle cx="290" cy="90" r="38" fill="${sun}"/><path d="M0 220 Q100 120 200 210 T400 190 V300 H0Z" fill="${hill}"/></svg>`);

    const photos = [
      { src: draw("#8fd3f4", "#fff3b0", "#4f9d69"), text: "Green hills at noon" },
      { src: draw("#ff9a76", "#ffe066", "#7d3c58"), text: "Sunset" },
      { src: draw("#1b2a49", "#f4f1de", "#0d1526"), text: "Full moon" },
      { src: draw("#dfe9f3", "#ffffff", "#9fb4c7"), text: "Snowy morning" },
    ];

    const $ = (selector) => document.querySelector(selector);
    const big = $("#big");
    let current = 0;

    function show(index) {
      current = (index + photos.length) % photos.length;
      big.classList.remove("zoomed");
      big.src = photos[current].src;
      big.alt = photos[current].text;
      $("#caption").textContent = `${photos[current].text} (${current + 1} of ${photos.length})`;
    }

    photos.forEach((photo, index) => {
      const button = document.createElement("button");
      const image = document.createElement("img");
      image.src = photo.src;
      image.alt = photo.text;
      button.append(image);
      button.addEventListener("click", () => {
        show(index);
        $("#viewer").showModal();
      });
      $("#gallery").append(button);
    });

    $("#next").addEventListener("click", () => show(current + 1));
    $("#previous").addEventListener("click", () => show(current - 1));
    $("#close").addEventListener("click", () => $("#viewer").close());
    $("#viewer").addEventListener("keydown", (event) => {
      if (event.key === "ArrowRight") show(current + 1);
      if (event.key === "ArrowLeft") show(current - 1);
    });

    big.addEventListener("click", (event) => {
      if (!big.classList.contains("zoomed")) big.style.transformOrigin = `${event.offsetX}px ${event.offsetY}px`;
      big.classList.toggle("zoomed");
    });
  </script>
</body>
</html>
```

## Practice
1. Add two of your own photos.
2. Make the zoom stronger.
3. Close the viewer when someone clicks the dark area. Hint: there, `event.target` is the dialog itself.

## If something goes wrong
- **A broken picture icon:** the name in `src` must match the file exactly, including capital letters.
- **The page loads slowly:** photos from a phone are huge. Make them about 1600 pixels wide, and add `loading="lazy"` to the small ones.
