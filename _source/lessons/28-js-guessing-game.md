# Project: a guessing game
Use everything from this section to build a game.

## What you'll build
The computer picks a secret number from 1 to 100. You guess, and it tells you to go higher or lower.

## Step 1: Plan it in plain words
Write down what should happen before you write any code:

1. Pick a secret number.
2. Wait for a guess.
3. Say "higher", "lower" or "you got it".
4. Count the guesses.
5. Let the player start again.

## Step 2: Decide what to remember
The game needs to remember two things:

```js
let secret;
let guesses;
```

## Step 3: Write one function for each job
```js
function newGame() {
  secret = Math.floor(Math.random() * 100) + 1;
  guesses = 0;
}
```

Because `newGame` sets everything, the same function works for the first game and for playing again.

## Step 4: Check the guess
```js
if (guess === secret) { /* they won */ }
else if (guess < secret) { /* too low */ }
else { /* too high */ }
```

Remember that a typed guess is text, so use `Number()` first.

## Try it

```html try
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Guessing game</title>
<style>
  body { font-family: system-ui, sans-serif; padding: 20px; max-width: 400px; margin: auto; text-align: center; }
  input, button { font: inherit; padding: 10px; }
  #message { font-size: 1.4rem; min-height: 2em; }
  #history { color: #666; }
</style>
</head>
<body>
  <h1>Guess the number</h1>
  <p>It's between 1 and 100.</p>

  <form id="form">
    <input id="guess" type="number" min="1" max="100" aria-label="Your guess" required>
    <button id="check">Guess</button>
  </form>

  <p id="message" role="status"></p>
  <p id="history"></p>
  <button id="again" hidden>Play again</button>

  <script>
    const form = document.querySelector("#form");
    const input = document.querySelector("#guess");
    const check = document.querySelector("#check");
    const message = document.querySelector("#message");
    const history = document.querySelector("#history");
    const again = document.querySelector("#again");

    let secret;
    let guesses;

    function newGame() {
      secret = Math.floor(Math.random() * 100) + 1;
      guesses = [];
      message.textContent = "";
      history.textContent = "";
      again.hidden = true;
      check.disabled = false;
      input.value = "";
      input.focus();
    }

    form.addEventListener("submit", (event) => {
      event.preventDefault();
      const guess = Number(input.value);
      guesses.push(guess);
      history.textContent = `Your guesses: ${guesses.join(", ")}`;

      if (guess === secret) {
        message.textContent = `🎉 You got it in ${guesses.length}!`;
        check.disabled = true;
        again.hidden = false;
      } else if (guess < secret) {
        message.textContent = "⬆️ Higher";
      } else {
        message.textContent = "⬇️ Lower";
      }
      input.select();
    });

    again.addEventListener("click", newGame);
    newGame();
  </script>
</body>
</html>
```

## Practice
1. Allow only 7 guesses, then show the answer.
2. Let the player choose the biggest number.
3. Remember the best score with `localStorage`. The **Saving data** lesson shows how.

## What's next
You now know enough JavaScript for all the website lessons. If something in your code breaks, go to **Fixing bugs with F12** next.
