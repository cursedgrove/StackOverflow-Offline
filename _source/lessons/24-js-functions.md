# Functions
Give a set of instructions a name, so you can use it again and again.

## Step 1: Make one and use it
```js
function sayHello() {
  console.log("Hello!");
}

sayHello();   // this runs it
sayHello();   // and again
```

Writing a function doesn't run it. The `()` after its name does.

## Step 2: Give it information
Values you pass in are called **parameters**:

```js
function sayHello(name) {
  console.log(`Hello, ${name}!`);
}

sayHello("Sam");
sayHello("Ana");
```

## Step 3: Get an answer back
`return` sends a value back to where the function was used:

```js
function add(a, b) {
  return a + b;
}

const total = add(2, 3);   // 5
```

- `console.log` **shows** something to you.
- `return` **gives** something to the rest of your code.

`return` also ends the function, so nothing after it runs.

## Step 4: Arrow functions
This is a shorter way to write a function. You'll see it everywhere:

```js
const add = (a, b) => a + b;
```

## Try it

```js try
function greet(name, hour) {
  if (hour < 12) return `Good morning, ${name}!`;
  if (hour < 18) return `Good afternoon, ${name}!`;
  return `Good evening, ${name}!`;
}

console.log(greet("Sam", 9));
console.log(greet("Ana", 20));

const double = (number) => number * 2;
console.log(double(21));

// Functions can use other functions
const quadruple = (number) => double(double(number));
console.log(quadruple(5));
```

## Practice
1. Write `area(width, height)` that returns the area of a rectangle.
2. Write `isEven(number)` that returns `true` or `false`.
3. Write `rollDice(sides)` that works for a dice of any size.

<details><summary>Show the answers</summary>

```js
const area = (width, height) => width * height;
const isEven = (number) => number % 2 === 0;
const rollDice = (sides) => Math.floor(Math.random() * sides) + 1;

console.log(area(3, 4), isEven(8), rollDice(20));
```

</details>

## If something goes wrong
- **You get `undefined`:** the function has no `return`.
- **You see the code of the function instead of its answer:** you forgot the `()`.
- **"is not a function":** the name is misspelled, or you gave a variable the same name.
