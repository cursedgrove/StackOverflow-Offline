# Making decisions
Run different code depending on what's true.

## Step 1: Ask yes-or-no questions
A comparison gives `true` or `false`:

| Code | Meaning |
|---|---|
| `a === b` | Are they the same? |
| `a !== b` | Are they different? |
| `a > b`, `a < b` | Is it bigger, or smaller? |
| `a >= b`, `a <= b` | Bigger or equal, smaller or equal? |

One `=` **stores** a value. Three `===` **compare** two values. Mixing them up is a very common mistake.

## Step 2: if and else
```js
const age = 15;

if (age >= 18) {
  console.log("Adult ticket");
} else if (age >= 13) {
  console.log("Teen ticket");
} else {
  console.log("Child ticket");
}
```

JavaScript checks from the top and runs only the **first** match.

## Step 3: Combine questions
```js
if (age >= 13 && age < 20) { }   // && means AND: both must be true
if (day === "Saturday" || day === "Sunday") { }   // || means OR: one is enough
if (!isRaining) { }              // ! means NOT
```

## Step 4: Short version
To choose between two values, use `question ? yes : no`:

```js
const message = score > 50 ? "You win!" : "Try again";
```

## Try it

```js try
const temperature = 72;
const isRaining = false;

if (temperature > 85) {
  console.log("It's hot. Bring water.");
} else if (temperature > 60) {
  console.log("It's nice out.");
} else {
  console.log("Bring a jacket.");
}

if (temperature > 60 && !isRaining) {
  console.log("Good day for a walk!");
}

const umbrella = isRaining ? "Yes" : "No";
console.log(`Umbrella? ${umbrella}`);
```

## Practice
1. Change the temperature and `isRaining`, and guess the result before you look.
2. Print a letter grade for a score: A from 90, B from 80, C from 70, otherwise F.
3. Print whether a number is even or odd. Hint: `%`.

<details><summary>Show the answers for 2 and 3</summary>

```js
const score = 84;
if (score >= 90) console.log("A");
else if (score >= 80) console.log("B");
else if (score >= 70) console.log("C");
else console.log("F");

const number = 7;
console.log(number % 2 === 0 ? "even" : "odd");
```

</details>

## If something goes wrong
- **The wrong branch runs:** print the value just before the `if`. It may be text instead of a number.
- **Order matters:** if you check `score >= 70` before `score >= 90`, a score of 95 gets a C.
