# Numbers and math
Do calculations, and avoid the most common number mistake.

## Step 1: Basic math
```js
console.log(7 + 3);   // 10
console.log(7 - 3);   // 4
console.log(7 * 3);   // 21
console.log(7 / 2);   // 3.5
console.log(7 % 3);   // 1
```

`%` gives the **remainder**: 3 fits into 7 twice, with 1 left over. Use it to check for even numbers, because `number % 2` is `0` when the number is even.

## Step 2: Shortcuts
```js
let score = 10;
score += 5;   // same as score = score + 5
score++;      // add 1
```

## Step 3: Math tools
```js
Math.round(4.6)       // 5
Math.floor(4.6)       // 4 (always down)
Math.max(3, 9, 5)     // 9
Math.random()         // a random number from 0 up to, but not including, 1
```

To roll a dice, combine them: `Math.floor(Math.random() * 6) + 1`.

## Step 4: Text that looks like a number
Anything typed into a web page arrives as **text**, even if it looks like a number. With text, `+` joins instead of adding:

```js
console.log("5" + 3);          // "53"
console.log(Number("5") + 3);  // 8
```

Turn it into a number first with `Number()`.

## Try it

```js try
const price = 12;
const count = 3;
const total = price * count;
console.log(`Total: $${total}`);

const withTax = total * 1.08;
console.log(`With tax: $${withTax.toFixed(2)}`);

const dice = Math.floor(Math.random() * 6) + 1;
console.log(`You rolled a ${dice}`);

console.log("5" + 3);
console.log(Number("5") + 3);
```

## Practice
1. Split the total between 4 friends.
2. Roll a dice with 20 sides.
3. Change 75 degrees Fahrenheit to Celsius: subtract 32, then multiply by 5 and divide by 9.

<details><summary>Show the answers</summary>

```js
console.log(total / 4);
console.log(Math.floor(Math.random() * 20) + 1);
console.log(((75 - 32) * 5) / 9);
```

</details>

## Good to know
- `NaN` means "not a number". You get it from things like `Number("hello")`.
- `0.1 + 0.2` gives `0.30000000000000004`. Computers store decimals with tiny errors. Use `toFixed(2)` when you show money.
