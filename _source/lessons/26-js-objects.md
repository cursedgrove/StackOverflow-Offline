# Objects
Describe one thing with many details.

## Step 1: Make an object
An object holds pairs of a **name** and a **value**:

```js
const player = {
  name: "Sam",
  level: 3,
  items: ["map", "lamp"],
};
```

## Step 2: Read and change it
```js
player.name            // "Sam"
player.items[0]        // "map"
player.level = 4;      // change
player.coins = 50;     // add a new detail
```

If the name of the detail is stored in a variable, use square brackets:

```js
const detail = "level";
player[detail]         // 4
```

## Step 3: A list of objects
Most real data looks like this:

```js
const players = [
  { name: "Sam", level: 4 },
  { name: "Ana", level: 7 },
];

for (const player of players) {
  console.log(`${player.name} is level ${player.level}`);
}
```

## Step 4: Find one
```js
const ana = players.find((player) => player.name === "Ana");
```

`find` gives you the first match, or `undefined` if there isn't one.

## Step 5: Objects can do things too
A function inside an object is called a **method**. You've already used some: in `console.log`, `console` is an object and `log` is its method.

## Try it

```js try
const books = [
  { title: "Dune", pages: 412, read: true },
  { title: "Emma", pages: 474, read: false },
  { title: "Holes", pages: 233, read: true },
];

for (const book of books) {
  const mark = book.read ? "✔" : " ";
  console.log(`[${mark}] ${book.title} (${book.pages} pages)`);
}

const finished = books.filter((book) => book.read);
console.log(`Finished ${finished.length} of ${books.length}`);

const emma = books.find((book) => book.title === "Emma");
emma.read = true;
console.log(emma);
```

## Practice
1. Add a book of your own.
2. Print only the titles of books longer than 300 pages.
3. Count the total pages of all the books.

<details><summary>Show the answers for 2 and 3</summary>

```js
for (const book of books) {
  if (book.pages > 300) console.log(book.title);
}

let pages = 0;
for (const book of books) pages += book.pages;
console.log(pages);
```

</details>

## If something goes wrong
- **"Cannot read properties of undefined":** the thing before the dot doesn't exist. Often `find` found nothing, or a name is misspelled.
- **You can avoid that error** with `?.`, which gives `undefined` instead of crashing: `ana?.level`.
