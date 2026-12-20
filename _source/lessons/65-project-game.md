# Project: a snake game
Build Snake with a canvas, keyboard controls, buttons for phones and a high score.

## What you'll build
Steer the snake to the food. Each bite makes it longer. Don't hit the wall or yourself.

## Step 1: The snake is a list of squares
The board is 15 by 15 squares. The snake's head comes first:

```js
let snake = [{ x: 7, y: 7 }, { x: 6, y: 7 }, { x: 5, y: 7 }];
let direction = { x: 1, y: 0 };   // moving right
```

## Step 2: Move with a simple trick
You don't have to move every square. Add a new head at the front and remove the last square:

```js
snake.unshift(head);
snake.pop();
```

If the snake just ate, skip the `pop()`. That's how it grows.

## Step 3: Repeat
Games repeat the same three things: read the controls, change the data, draw. Snake does that a few times a second:

```js
timer = setInterval(step, 140);
```

## Step 4: Draw on a canvas
A `<canvas>` is an empty picture that JavaScript paints on. Paint over everything each time, then draw the snake and the food:

```js
pen.fillStyle = "#16181d";
pen.fillRect(0, 0, canvas.width, canvas.height);
```

## Step 5: Block U-turns
If the snake is moving right and you press left, it would hit its own neck. Check against the direction it **last moved**. Otherwise, two quick key presses could still turn it around.

## Try it
Click **Start**, then use the arrow keys or the buttons.

```html try
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Snake</title>
<style>
  body { margin: 0; padding: 14px; font-family: system-ui, sans-serif; text-align: center; background: #f2f4f7; color: #222; }
  h1 { margin: 0; font-size: 1.4rem; }
  canvas { width: min(300px, 90vw); border-radius: 10px; }
  button { font: inherit; padding: 8px 16px; }
  .pad { display: grid; grid-template-columns: repeat(3, 56px); justify-content: center; gap: 6px; margin-top: 10px; }
  .pad button { padding: 10px 0; touch-action: manipulation; }
</style>
</head>
<body>
  <h1>Snake</h1>
  <p>Score: <strong id="score">0</strong> · Best: <strong id="best">0</strong></p>
  <canvas id="board" width="300" height="300" role="img" aria-label="Snake game board"></canvas>
  <p id="message" role="status">Ready?</p>
  <button id="start">Start</button>
  <div class="pad">
    <span></span><button data-turn="ArrowUp" aria-label="Up">↑</button><span></span>
    <button data-turn="ArrowLeft" aria-label="Left">←</button>
    <button data-turn="ArrowDown" aria-label="Down">↓</button>
    <button data-turn="ArrowRight" aria-label="Right">→</button>
  </div>

  <script>
    const $ = (selector) => document.querySelector(selector);
    const canvas = $("#board");
    const pen = canvas.getContext("2d");
    const size = 15;                       // squares in each row
    const square = canvas.width / size;
    const turns = {
      ArrowUp: { x: 0, y: -1 },
      ArrowDown: { x: 0, y: 1 },
      ArrowLeft: { x: -1, y: 0 },
      ArrowRight: { x: 1, y: 0 },
    };

    let snake, food, direction, lastMove, score, timer = null;
    let best = Number(localStorage.getItem("lesson-snake-best")) || 0;

    function placeFood() {
      const free = [];
      for (let x = 0; x < size; x++) {
        for (let y = 0; y < size; y++) {
          if (!snake.some((part) => part.x === x && part.y === y)) free.push({ x, y });
        }
      }
      food = free[Math.floor(Math.random() * free.length)];   // undefined if the board is full
    }

    function reset() {
      snake = [{ x: 7, y: 7 }, { x: 6, y: 7 }, { x: 5, y: 7 }];
      direction = lastMove = turns.ArrowRight;
      score = 0;
      placeFood();
      draw();
    }

    function start() {
      clearInterval(timer);
      reset();
      $("#message").textContent = "Go!";
      timer = setInterval(step, 140);
    }

    function end(text) {
      clearInterval(timer);
      timer = null;
      $("#message").textContent = text;
    }

    function step() {
      const head = { x: snake[0].x + direction.x, y: snake[0].y + direction.y };
      const eats = head.x === food.x && head.y === food.y;
      // The tail moves away, unless the snake grows
      const body = eats ? snake : snake.slice(0, -1);
      const hitWall = head.x < 0 || head.y < 0 || head.x >= size || head.y >= size;
      const hitSelf = body.some((part) => part.x === head.x && part.y === head.y);
      if (hitWall || hitSelf) return end(`Game over! You got ${score}.`);

      lastMove = direction;
      snake = [head, ...body];
      if (eats) {
        score++;
        best = Math.max(best, score);
        localStorage.setItem("lesson-snake-best", best);
        placeFood();
        if (!food) end("You filled the whole board. You win!");
      }
      draw();
    }

    function draw() {
      const fill = (part, color) => {
        pen.fillStyle = color;
        pen.fillRect(part.x * square + 1, part.y * square + 1, square - 2, square - 2);
      };
      pen.fillStyle = "#16181d";
      pen.fillRect(0, 0, canvas.width, canvas.height);
      if (food) fill(food, "#ff5c5c");
      snake.forEach((part, index) => fill(part, index === 0 ? "#b6f09c" : "#5fbf4a"));
      $("#score").textContent = score;
      $("#best").textContent = best;
    }

    function turn(name) {
      const next = turns[name];
      if (next.x === -lastMove.x && next.y === -lastMove.y) return;   // no U-turns
      direction = next;
    }

    document.addEventListener("keydown", (event) => {
      if (!turns[event.key] || !timer) return;
      event.preventDefault();             // don't scroll the page
      turn(event.key);
    });
    for (const button of document.querySelectorAll("[data-turn]")) {
      button.addEventListener("click", () => turn(button.dataset.turn));
    }
    $("#start").addEventListener("click", start);
    reset();
  </script>
</body>
</html>
```

## Make it your own
1. Change the colors and the speed. A smaller number than `140` is faster.
2. Get faster with every bite.
3. Come out on the other side instead of hitting the wall. Hint: `(x + size) % size`.
4. Add a pause when someone presses the space bar.

## If something goes wrong
- **The arrow keys do nothing:** click the game first, so that it gets your key presses.
- **It gets faster each time you restart:** stop the old timer with `clearInterval` before starting a new one.
