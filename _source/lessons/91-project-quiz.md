# Project: a quiz game
Ask questions with answer buttons, a timer and a score at the end.

## What you'll build
A quiz that mixes the questions, counts down and shows which ones you missed.

## Step 1: Questions are data
Write the right answer **first**. The game mixes the answers before showing them:

```js
const questions = [
  { ask: "Which planet is the biggest?", answers: ["Jupiter", "Earth", "Mars"] },
];
```

## Step 2: Mix a list
Go from the end to the start, and swap each item with a random one before it. It's called the **Fisher-Yates shuffle**, and it gives every order the same chance:

```js
function shuffle(list) {
  const copy = [...list];
  for (let i = copy.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1));
    [copy[i], copy[j]] = [copy[j], copy[i]];
  }
  return copy;
}
```

## Step 3: Count down by the clock
Timers can run late, especially in a tab you aren't looking at. So save **when** the time is up, and work out what's left:

```js
const end = Date.now() + 15000;
const left = Math.max(0, end - Date.now());
```

## Step 4: Only count one answer
Stop the timer and turn off all the buttons right after the first click. Otherwise, people could click every answer.

## Try it

```html try
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Quiz</title>
<style>
  * { box-sizing: border-box; }
  body { margin: 0; min-height: 100vh; padding: 24px; font-family: system-ui, sans-serif; background: #2b2d5b; color: white; }
  main { max-width: 480px; margin: auto; }
  button { display: block; width: 100%; margin: 10px 0; padding: 14px; font: inherit; border: 2px solid transparent; border-radius: 12px; background: #474a8a; color: white; cursor: pointer; }
  button:hover:enabled { background: #5a5ea8; }
  button:disabled { cursor: default; color: white; }
  .right { background: #1f7a3f; }
  .wrong { background: #a32020; }
  .time { height: 8px; border-radius: 99px; background: #474a8a; overflow: hidden; }
  .time div { height: 100%; background: #ffd166; }
  h1:focus { outline: none; }
</style>
</head>
<body>
  <main id="game"></main>

  <script>
    // The first answer is the right one
    const questions = [
      { ask: "Which planet is the biggest?", answers: ["Jupiter", "Earth", "Mars"] },
      { ask: "How many legs does a spider have?", answers: ["8", "6", "10"] },
      { ask: "What does HTML describe?", answers: ["What is on a page", "How a page looks", "How fast a page is"] },
      { ask: "Which of these is a mammal?", answers: ["Dolphin", "Shark", "Penguin"] },
      { ask: "What is 7 × 8?", answers: ["56", "54", "64"] },
    ];
    const seconds = 15;

    const game = document.querySelector("#game");
    let round, score, missed, timer;

    const make = (tag, text = "", className = "") => {
      const element = document.createElement(tag);
      element.textContent = text;
      element.className = className;
      return element;
    };

    function shuffle(list) {
      const copy = [...list];
      for (let i = copy.length - 1; i > 0; i--) {
        const j = Math.floor(Math.random() * (i + 1));
        [copy[i], copy[j]] = [copy[j], copy[i]];
      }
      return copy;
    }

    function screen(title, ...content) {
      const heading = make("h1", title);
      heading.tabIndex = -1;
      game.replaceChildren(heading, ...content);
      heading.focus();      // keyboards and screen readers start at the new heading
    }

    function makeButton(text, action) {
      const button = make("button", text);
      button.addEventListener("click", action);
      return button;
    }

    function start() {
      round = shuffle(questions);
      score = 0;
      missed = [];
      ask(0);
    }

    function ask(number) {
      const question = round[number];
      const correct = question.answers[0];
      const result = make("p");
      result.setAttribute("role", "status");
      const bar = make("div", "", "time");
      const fill = make("div");
      bar.append(fill);

      const buttons = shuffle(question.answers).map((answer) => makeButton(answer, () => finish(answer)));
      screen(question.ask, make("p", `Question ${number + 1} of ${round.length} · Score ${score}`), bar, ...buttons, result);

      const end = Date.now() + seconds * 1000;
      timer = setInterval(() => {
        const left = Math.max(0, end - Date.now());
        fill.style.width = `${(left / (seconds * 1000)) * 100}%`;
        if (left === 0) finish(null);
      }, 100);

      function finish(answer) {
        clearInterval(timer);
        for (const button of buttons) {
          button.disabled = true;
          if (button.textContent === correct) button.classList.add("right");
          else if (button.textContent === answer) button.classList.add("wrong");
        }
        if (answer === correct) {
          score++;
          result.textContent = "✔ Right!";
        } else {
          missed.push(question);
          result.textContent = `${answer === null ? "Time's up!" : "✘ Not quite."} It's ${correct}.`;
        }
        const last = number === round.length - 1;
        const next = makeButton(last ? "See my score" : "Next question", () => last ? showScore() : ask(number + 1));
        game.append(next);
        next.focus();
      }
    }

    function showScore() {
      const best = Math.max(score, Number(localStorage.getItem("lesson-quiz-best")) || 0);
      localStorage.setItem("lesson-quiz-best", best);
      const list = make("ul");
      for (const question of missed) list.append(make("li", `${question.ask} ${question.answers[0]}`));
      screen(`You got ${score} of ${round.length}`,
        make("p", `Your best: ${best}`),
        missed.length ? make("h2", "Look at these again") : make("p", "Everything right! 🎉"),
        list,
        makeButton("Play again", start));
    }

    screen("Quiz time!", make("p", `${questions.length} questions, ${seconds} seconds each.`), makeButton("Start", start));
  </script>
</body>
</html>
```

## Make it your own
1. Write your own questions, like words from a language you're learning.
2. Give more points for fast answers.
3. Let people pick a topic first.
4. Load the questions from a [Google Sheet](46-google-sheets.html), so you can add more without changing the code.

## Good to know
The right answers are in the page's code, so anyone can find them with F12. That's fine for fun. For a real test, a server has to check the answers.
