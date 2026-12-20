# Image slider
Show pictures one at a time, with buttons, dots and swiping.

## What you'll learn
- Scroll snapping, where CSS does most of the work
- Moving to the next picture with JavaScript

## Step 1: Put the slides in a row
```html
<div class="slides">
  <div class="slide">1</div>
  <div class="slide">2</div>
</div>
```

```css
.slides {
  display: flex;
  overflow-x: auto;
  scroll-snap-type: x mandatory;   /* always stop on a slide */
}
.slide {
  flex: 0 0 100%;                  /* each slide fills the width */
  scroll-snap-align: start;
}
```

You can already swipe or scroll between slides, without any JavaScript.

## Step 2: Add buttons
```js
function goTo(index) {
  const last = slides.children.length - 1;
  if (index < 0) index = last;      // before the first: go to the end
  if (index > last) index = 0;      // after the last: go to the start
  slides.scrollTo({ left: index * slides.clientWidth, behavior: "smooth" });
}
```

## Step 3: Find the current slide
Work it out from how far it has scrolled. It stays right even when someone swipes:

```js
const current = () => Math.round(slides.scrollLeft / slides.clientWidth);
```

## Using real pictures
Put `<img src="beach.jpg" alt="A sunny beach">` inside each slide, with `width: 100%`, a fixed `height` and `object-fit: cover`.

## Try it

```html try
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Slider</title>
<style>
  body { font-family: system-ui, sans-serif; padding: 20px; }
  .slider { position: relative; max-width: 600px; margin: auto; }
  .slides {
    display: flex;
    overflow-x: auto;
    scroll-snap-type: x mandatory;
    scrollbar-width: none;
    border-radius: 12px;
  }
  .slide {
    flex: 0 0 100%;
    scroll-snap-align: start;
    height: 260px;
    display: grid;
    place-items: center;
    font-size: 5rem;
  }
  .arrow {
    position: absolute; top: 110px;
    width: 40px; height: 40px;
    border: 0; border-radius: 50%;
    background: rgb(255 255 255 / 85%); font-size: 1.2rem; cursor: pointer;
  }
  #previous { left: 10px; }
  #next { right: 10px; }
  #dots { display: flex; justify-content: center; gap: 10px; padding: 12px; }
  #dots button { width: 14px; height: 14px; padding: 0; border: 0; border-radius: 50%; background: #bbb; cursor: pointer; }
  #dots button[aria-current="true"] { background: royalblue; }
</style>
</head>
<body>
  <div class="slider">
    <div class="slides" tabindex="0" aria-label="Pictures">
      <div class="slide" style="background: #bde0fe">🌊</div>
      <div class="slide" style="background: #d8f3dc">🌲</div>
      <div class="slide" style="background: #ffe5b4">🏜️</div>
      <div class="slide" style="background: #e0d4f7">🌌</div>
    </div>
    <button class="arrow" id="previous" aria-label="Previous picture">❮</button>
    <button class="arrow" id="next" aria-label="Next picture">❯</button>
    <div id="dots"></div>
  </div>

  <script>
    const slides = document.querySelector(".slides");
    const dots = document.querySelector("#dots");
    const count = slides.children.length;

    const current = () => Math.round(slides.scrollLeft / slides.clientWidth);

    function goTo(index) {
      if (index < 0) index = count - 1;
      if (index >= count) index = 0;
      slides.scrollTo({ left: index * slides.clientWidth, behavior: "smooth" });
    }

    for (let i = 0; i < count; i++) {
      const dot = document.createElement("button");
      dot.setAttribute("aria-label", `Picture ${i + 1}`);
      dot.addEventListener("click", () => goTo(i));
      dots.append(dot);
    }

    function showDots() {
      [...dots.children].forEach((dot, i) => dot.setAttribute("aria-current", i === current()));
    }

    document.querySelector("#previous").addEventListener("click", () => goTo(current() - 1));
    document.querySelector("#next").addEventListener("click", () => goTo(current() + 1));
    slides.addEventListener("scroll", showDots);
    showDots();
  </script>
</body>
</html>
```

## Practice
1. Add a fifth slide. The dots update by themselves.
2. Add a caption to each slide.
3. Move to the next slide every 5 seconds with `setInterval`. Add a pause button too, because moving content can be hard to read.

## If something goes wrong
- **Several slides show at once:** each slide needs `flex: 0 0 100%`.
- **The buttons do nothing:** the row needs `overflow-x: auto`, because it's the part that scrolls.
