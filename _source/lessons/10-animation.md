# Animation
Make things move: on hover, on their own, and while scrolling.

## What you'll learn
- **Transitions:** smooth changes from one look to another
- **Keyframes:** animations with several steps
- Starting an animation when something scrolls into view

## Step 1: Transitions
A transition makes a change smooth. Put it on the element itself, not on `:hover`, so it's smooth in both directions:

```css
.button { transition: transform 0.2s, background 0.2s; }
.button:hover { transform: scale(1.1); background: crimson; }
```

## Step 2: Keyframes
For movement that runs on its own, describe the stages and then use them:

```css
@keyframes bounce {
  0%, 100% { transform: translateY(0); }
  50%      { transform: translateY(-30px); }
}
.ball { animation: bounce 1s ease-in-out infinite; }
```

That reads: use `bounce`, take 1 second, start and end gently, and repeat forever.

## Step 3: Show things while scrolling
`IntersectionObserver` tells you when something becomes visible:

```js
const observer = new IntersectionObserver((entries) => {
  for (const entry of entries) {
    if (entry.isIntersecting) entry.target.classList.add("visible");
  }
});
document.querySelectorAll(".reveal").forEach((box) => observer.observe(box));
```

## Step 4: Respect people who get motion sick
Some people turn off animation in their system settings. Always include this:

```css
@media (prefers-reduced-motion: reduce) {
  * { animation: none !important; transition: none !important; }
}
```

## Try it
Hover over the button, then scroll down in the preview.

```html try
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Animation</title>
<style>
  body { margin: 0; padding: 20px; font-family: system-ui, sans-serif; }

  /* 1. Transition */
  .button {
    font: inherit; padding: 12px 20px; border: 0; border-radius: 8px;
    background: #1f5fbf; color: white; cursor: pointer;
    transition: transform 0.2s, background 0.2s;
  }
  .button:hover { transform: scale(1.1); background: crimson; }

  /* 2. Keyframes */
  @keyframes bounce {
    0%, 100% { transform: translateY(0); }
    50%      { transform: translateY(-30px); }
  }
  .ball {
    width: 50px; height: 50px; margin: 60px 0 20px; border-radius: 50%;
    background: orange;
    animation: bounce 1s ease-in-out infinite;
  }

  @keyframes spin { to { transform: rotate(360deg); } }
  .loader {
    width: 32px; height: 32px; border-radius: 50%;
    border: 4px solid #ccc; border-top-color: #1f5fbf;
    animation: spin 0.8s linear infinite;
  }

  /* 3. Appear on scroll */
  .reveal {
    margin: 120px 0; padding: 30px; border-radius: 12px;
    background: #dbe7f5; color: #222;
    opacity: 0; transform: translateY(40px);
    transition: opacity 0.6s, transform 0.6s;
  }
  .reveal.visible { opacity: 1; transform: none; }

  @media (prefers-reduced-motion: reduce) {
    * { animation: none !important; transition: none !important; }
  }
</style>
</head>
<body>
  <button class="button">Hover over me</button>
  <div class="ball"></div>
  <div class="loader"></div>

  <div class="reveal">I appear when you scroll here.</div>
  <div class="reveal">So do I.</div>

  <script>
    const observer = new IntersectionObserver((entries) => {
      for (const entry of entries) {
        if (entry.isIntersecting) entry.target.classList.add("visible");
      }
    });
    document.querySelectorAll(".reveal").forEach((box) => observer.observe(box));
  </script>
</body>
</html>
```

## Practice
1. Make the ball move sideways with `translateX`.
2. Add a color change halfway through `bounce`.
3. Make the second box slide in from the left.

## If something goes wrong
- **It jumps instead of moving smoothly:** browsers can't animate `display: none`. Animate `opacity` instead.
- **It feels slow or jerky:** animate only `transform` and `opacity`. Changing `width`, `top` or `margin` makes the browser redo the layout many times a second.
