# First steps: text and variables
Write your first JavaScript, and store information in variables.

## Before you start
You don't need to know anything yet. Every lesson here has a box where you can type code. What your code prints appears on the right.

## Step 1: Print something
`console.log` shows a message. It's how programmers look at what their code is doing.

```js
console.log("Hello!");
```

- Text goes inside quotes. Programmers call text a **string**.
- The `;` ends an instruction, like a period ends a sentence.

## Step 2: Store things in variables
A **variable** is a named box that holds a value.

```js
const name = "Sam";
let score = 0;
score = 10;
```

| Word | Use it when |
|---|---|
| `const` | The value won't be replaced. Use this most of the time. |
| `let` | The value will change later. |

You'll see `var` in old code. It's the old way, so use `let` or `const` instead.

## Step 3: Put variables inside text
Use backticks (the key under Esc on many keyboards) and `${ }`:

```js
console.log(`${name} has ${score} points`);
```

## Step 4: Leave notes with comments
JavaScript ignores everything after `//` on a line.

```js
// This is a note for humans
```

## Try it

```js try
const name = "Sam";
let score = 0;

console.log(`Welcome, ${name}!`);

score = score + 10;
console.log(`Your score is ${score}`);

// Text has useful tools built in:
console.log(name.toUpperCase());
console.log(name.length);
```

## Practice
1. Change the name to yours.
2. Add 5 more points and print the score again.
3. Make a variable for your favorite food and print a sentence with it.

<details><summary>Show an answer for 2 and 3</summary>

```js
score = score + 5;
console.log(`Your score is ${score}`);

const food = "pizza";
console.log(`My favorite food is ${food}`);
```

</details>

## If something goes wrong
- **"name is not defined":** the name is spelled differently from where you made it. Capital letters count, so `Name` and `name` are different.
- **"Assignment to constant variable":** you changed a `const`. Use `let`.
- **You see `${name}` instead of the name:** you used normal quotes. You need backticks.
