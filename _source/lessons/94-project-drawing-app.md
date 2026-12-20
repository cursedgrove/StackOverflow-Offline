# Project: a drawing app
Draw with a mouse, finger or pen, undo mistakes and save your picture.

## What you'll build
A canvas with colors, brush sizes, an eraser, undo and a download button.

## Step 1: One kind of event for everything
**Pointer events** work for the mouse, fingers and pens:

- `pointerdown`: start a line
- `pointermove`: continue it
- `pointerup`: finish it

On touch screens, the page would scroll instead of drawing. This line of CSS stops that:

```css
canvas { touch-action: none; }
```

## Step 2: From the screen to the canvas
The canvas has its own size in pixels, and can look bigger or smaller on the screen. So convert the position:

```js
const box = canvas.getBoundingClientRect();
const x = (event.clientX - box.left) * (canvas.width / box.width);
```

## Step 3: Remember lines, not pixels
Save every line as data: its color, its size and its points. Then undo is easy. Remove the last line and draw the rest again:

```js
lines.pop();
drawAll();
```

## Step 4: Save the picture
`canvas.toBlob` turns the drawing into an image file. A hidden link with `download` saves it.

## Try it

```html try
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Draw</title>
<style>
  * { box-sizing: border-box; }
  body { margin: 0; padding: 14px; font-family: system-ui, sans-serif; background: #e8ebf0; color: #222; }
  .tools { display: flex; flex-wrap: wrap; align-items: center; gap: 10px; margin-bottom: 12px; }
  button { font: inherit; padding: 8px 14px; }
  .color { width: 34px; height: 34px; padding: 0; border: 3px solid white; border-radius: 50%; cursor: pointer; }
  .color[aria-pressed="true"] { outline: 3px solid #222; }
  canvas { display: block; width: 100%; max-width: 800px; border-radius: 10px; background: white; box-shadow: 0 2px 10px rgb(0 0 0 / 20%); touch-action: none; cursor: crosshair; }
</style>
</head>
<body>
  <div class="tools">
    <span id="colors" role="group" aria-label="Colors"></span>
    <label>Size <input id="size" type="range" min="2" max="50" value="8"></label>
    <button id="undo">Undo</button>
    <button id="redo">Redo</button>
    <button id="clear">Clear</button>
    <button id="save">Save picture</button>
  </div>
  <canvas id="canvas" width="800" height="600" role="img" aria-label="Your drawing"></canvas>

  <script>
    const $ = (selector) => document.querySelector(selector);
    const canvas = $("#canvas");
    const pen = canvas.getContext("2d");
    pen.lineCap = pen.lineJoin = "round";

    // White on white paper is the eraser
    const colors = { Black: "#222222", Red: "#e63946", Orange: "#f4a261", Green: "#2a9d8f", Blue: "#1d6fd1", Purple: "#8338ec", Eraser: "#ffffff" };
    let color = colors.Black;
    let lines = [];       // { color, size, points: [{ x, y }, ...] }
    let undone = [];
    let drawing = null;   // the line being drawn right now

    // ----- Drawing -----
    function drawPart(line, from) {
      if (line.points.length === 1) {        // a single tap makes a dot
        pen.fillStyle = line.color;
        pen.beginPath();
        pen.arc(line.points[0].x, line.points[0].y, line.size / 2, 0, 2 * Math.PI);
        pen.fill();
        return;
      }
      pen.strokeStyle = line.color;
      pen.lineWidth = line.size;
      pen.beginPath();
      pen.moveTo(line.points[from].x, line.points[from].y);
      for (const point of line.points.slice(from)) pen.lineTo(point.x, point.y);
      pen.stroke();
    }

    function drawAll() {
      pen.fillStyle = "white";
      pen.fillRect(0, 0, canvas.width, canvas.height);
      for (const line of lines) drawPart(line, 0);
      $("#undo").disabled = lines.length === 0;
      $("#redo").disabled = undone.length === 0;
    }

    function position(event) {
      const box = canvas.getBoundingClientRect();
      return {
        x: (event.clientX - box.left) * (canvas.width / box.width),
        y: (event.clientY - box.top) * (canvas.height / box.height),
      };
    }

    canvas.addEventListener("pointerdown", (event) => {
      if (drawing || event.button !== 0) return;       // one finger at a time, left button only
      drawing = { id: event.pointerId, color, size: Number($("#size").value), points: [position(event)] };
      try { canvas.setPointerCapture(event.pointerId); } catch {}   // keep going outside the canvas
      drawPart(drawing, 0);
    });

    canvas.addEventListener("pointermove", (event) => {
      if (event.pointerId !== drawing?.id) return;
      drawing.points.push(position(event));
      drawPart(drawing, drawing.points.length - 2);    // only the newest bit, so it stays fast
    });

    function finish(event) {
      if (event.pointerId !== drawing?.id) return;
      lines.push(drawing);
      drawing = null;
      undone = [];
      drawAll();
    }
    canvas.addEventListener("pointerup", finish);
    canvas.addEventListener("pointercancel", finish);

    // ----- Tools -----
    for (const [name, value] of Object.entries(colors)) {
      const button = document.createElement("button");
      button.className = "color";
      button.style.background = value;
      button.title = name;
      button.setAttribute("aria-label", name);
      button.setAttribute("aria-pressed", value === color);
      button.addEventListener("click", () => {
        color = value;
        for (const other of $("#colors").children) other.setAttribute("aria-pressed", other === button);
      });
      $("#colors").append(button, " ");
    }

    function undo() {
      if (lines.length) undone.push(lines.pop());
      drawAll();
    }
    function redo() {
      if (undone.length) lines.push(undone.pop());
      drawAll();
    }
    $("#undo").addEventListener("click", undo);
    $("#redo").addEventListener("click", redo);
    document.addEventListener("keydown", (event) => {
      if (!(event.ctrlKey || event.metaKey) || event.key.toLowerCase() !== "z") return;
      event.preventDefault();
      if (event.shiftKey) redo();
      else undo();
    });

    $("#clear").addEventListener("click", () => {
      undone = lines.reverse();      // Redo brings the lines back one by one
      lines = [];
      drawAll();
    });

    $("#save").addEventListener("click", () => {
      canvas.toBlob((blob) => {
        const link = document.createElement("a");
        link.href = URL.createObjectURL(blob);
        link.download = "drawing.png";
        link.click();
        setTimeout(() => URL.revokeObjectURL(link.href), 10000);
      });
    });

    drawAll();
  </script>
</body>
</html>
```

## Make it your own
1. Add a color box: `<input type="color">`.
2. Add stamps, like ⭐, with `pen.fillText`.
3. Save the lines in `localStorage`, so the drawing is still there tomorrow.
4. Add straight lines and rectangles.

## If something goes wrong
- **The line appears next to the mouse:** the position from step 2 isn't converted.
- **It scrolls on a phone instead of drawing:** `touch-action: none` is missing.
- **The saved picture is see-through:** paint the background white first, as `drawAll` does.
