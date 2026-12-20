# Charts
Draw a bar chart and a line chart from your data, without a library.

## What you'll learn
- Turning numbers into sizes
- The basics of SVG, for drawing shapes

## Step 1: The main idea
Every chart does the same thing: it turns a **value** into a **size**. Divide each value by the biggest one, and you get its share of the full height:

```js
const biggest = Math.max(...data.map((item) => item.value));
const height = (item.value / biggest) * 100;   // a percentage
```

## Step 2: Bars are just boxes
```css
.bars { display: flex; align-items: flex-end; gap: 10px; height: 200px; }
.bar  { flex: 1; background: royalblue; }
```

```js
bar.style.height = `${(item.value / biggest) * 100}%`;
```

## Step 3: Lines need SVG
SVG draws shapes using positions. **x** goes right, and **y** goes **down** from the top, so you have to flip it:

```js
const x = (index / (data.length - 1)) * 300;
const y = 100 - (item.value / biggest) * 100;
```

A `<polyline>` connects the points: `points="0,80 60,40 120,55"`.

## Step 4: Make it clear
- Start bars at zero. Cutting off the bottom makes small differences look huge.
- Show the numbers, or at least label them.
- Don't depend on color alone, because some people can't tell colors apart.

## Try it
Change a number in `data` and watch both charts update.

```html try
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Charts</title>
<style>
  body { font-family: system-ui, sans-serif; padding: 20px; max-width: 600px; margin: auto; }
  .bars { display: flex; gap: 10px; height: 220px; }
  .column { flex: 1; display: flex; flex-direction: column; justify-content: flex-end; text-align: center; }
  .space { flex: 1; display: flex; flex-direction: column; justify-content: flex-end; }
  .bar { background: royalblue; border-radius: 4px 4px 0 0; transition: background 0.2s; }
  .column:hover .bar { background: orange; }
  svg { width: 100%; overflow: visible; }
  polyline { fill: none; stroke: royalblue; stroke-width: 3; }
  circle { fill: royalblue; }
  text { font-size: 10px; text-anchor: middle; fill: currentColor; }
</style>
</head>
<body>
  <h2>Hours of sleep</h2>
  <div class="bars" id="bars"></div>

  <h2>The same data as a line</h2>
  <svg id="line" viewBox="-15 -15 330 140" role="img" aria-label="Line chart of hours of sleep"></svg>

  <script>
    const data = [
      { label: "Mon", value: 7 },
      { label: "Tue", value: 6 },
      { label: "Wed", value: 8 },
      { label: "Thu", value: 5 },
      { label: "Fri", value: 9 },
    ];
    const biggest = Math.max(...data.map((item) => item.value));

    // ----- Bar chart -----
    for (const item of data) {
      const column = document.createElement("div");
      const space = document.createElement("div");
      const number = document.createElement("span");
      const bar = document.createElement("div");
      const label = document.createElement("span");

      column.className = "column";
      space.className = "space";
      bar.className = "bar";
      number.textContent = item.value;
      label.textContent = item.label;
      bar.style.height = `${(item.value / biggest) * 85}%`;   // leave room for the number

      space.append(number, bar);
      column.append(space, label);
      document.querySelector("#bars").append(column);
    }

    // ----- Line chart -----
    const svg = document.querySelector("#line");
    function draw(tag, attributes, text = "") {
      const shape = document.createElementNS("http://www.w3.org/2000/svg", tag);
      for (const name in attributes) shape.setAttribute(name, attributes[name]);
      shape.textContent = text;
      svg.append(shape);
    }

    const points = data.map((item, index) => ({
      x: (index / (data.length - 1)) * 300,
      y: 100 - (item.value / biggest) * 100,
      label: item.label,
      value: item.value,
    }));

    draw("polyline", { points: points.map((point) => `${point.x},${point.y}`).join(" ") });
    for (const point of points) {
      draw("circle", { cx: point.x, cy: point.y, r: 4 });
      draw("text", { x: point.x, y: point.y - 8 }, point.value);
      draw("text", { x: point.x, y: 120 }, point.label);
    }
  </script>
</body>
</html>
```

## Practice
1. Add Saturday and Sunday.
2. Make bars under 7 hours a different color, and add a mark to them too.
3. Turn the bars sideways: use `width` instead of `height`.

## Good to know
For bigger projects, people use libraries like Chart.js or D3. They do this same math for you, so now you know what's happening inside.

## If something goes wrong
- **The line is upside down:** you forgot to flip y with `100 - ...`.
- **The bars have no height:** percentages need a parent with a set height.
- **SVG shapes don't appear:** create them with `createElementNS`, not `createElement`.
