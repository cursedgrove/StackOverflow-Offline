# Lists and loops
Keep many things in one variable, and do something with each of them.

## Step 1: Make a list
A list is called an **array**. Counting starts at **0**:

```js
const colors = ["red", "green", "blue"];

colors[0]        // "red"
colors[2]        // "blue"
colors.length    // 3
colors.at(-1)    // "blue" (the last one)
```

## Step 2: Change it
```js
colors.push("yellow");       // add to the end
colors.pop();                // remove the last one
colors[0] = "pink";          // replace one
colors.includes("green");    // true
```

## Step 3: Go through it
`for...of` runs the same code once for each item:

```js
for (const color of colors) {
  console.log(color);
}
```

To repeat something a certain number of times, use a counter:

```js
for (let i = 1; i <= 3; i++) {
  console.log(`Round ${i}`);
}
```

Read it as: start `i` at 1, continue while it's 3 or less, and add 1 each time.

## Step 4: Three tools worth knowing
```js
const numbers = [1, 2, 3, 4];

numbers.map((n) => n * 10)          // [10, 20, 30, 40]  change each one
numbers.filter((n) => n > 2)        // [3, 4]            keep some
numbers.reduce((sum, n) => sum + n, 0)   // 10           combine them all
```

None of these change the original list. They give you a new result.

## Try it

```js try
const scores = [70, 95, 88, 62];
scores.push(100);

for (const score of scores) {
  console.log(score >= 70 ? `${score} passed` : `${score} failed`);
}

let total = 0;
for (const score of scores) {
  total += score;
}
console.log(`Average: ${total / scores.length}`);

const best = scores.filter((score) => score >= 90);
console.log("Best scores:", best);
```

## Practice
1. Make a list of three foods and print "I like ..." for each.
2. Find the highest score using a loop.
3. Use `map` to add 5 points to every score.

<details><summary>Show the answers for 2 and 3</summary>

```js
let highest = scores[0];
for (const score of scores) {
  if (score > highest) highest = score;
}
console.log(highest);

console.log(scores.map((score) => score + 5));
```

</details>

## If something goes wrong
- **You get `undefined`:** that position is empty. In a list of 3, the last position is 2.
- **The page freezes:** your loop never ends. Make sure the counter changes, then reload the page.
