# Project: a shop with a cart
Build a small shop where people add things to a cart, change amounts and see the total.

## What you'll build
A list of products, a cart that stays saved, and a pretend checkout.

## Step 1: Products are data
Give every product an `id` that never changes. Write prices in **cents**, because computers make tiny mistakes with decimals (`0.1 + 0.2` is `0.30000000000000004`):

```js
const products = [
  { id: "mug", name: "Mug", picture: "☕", cents: 850 },
];
```

## Step 2: The cart only stores ids and amounts
```js
let cart = { mug: 2, cap: 1 };
```

Don't copy prices into the cart. If you change a price later, saved carts would still have the old one.

## Step 3: Work out the total
```js
const total = Object.entries(cart)
  .reduce((sum, [id, amount]) => sum + find(id).cents * amount, 0);
```

`Object.entries` turns the cart into pairs like `["mug", 2]`.

## Step 4: One function changes the cart
Every button calls `setAmount`. It changes the cart, saves it and draws it again, so the screen always matches the data:

```js
function setAmount(id, amount) {
  if (amount > 0) cart[id] = Math.min(amount, 99);
  else delete cart[id];
  localStorage.setItem("cart", JSON.stringify(cart));
  drawCart();
}
```

## Try it

```html try
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Little Shop</title>
<style>
  * { box-sizing: border-box; }
  body { margin: 0; font-family: system-ui, sans-serif; background: #f4f5f7; color: #222; }
  header { position: sticky; top: 0; display: flex; justify-content: space-between; align-items: center; padding: 12px 20px; background: #1f3a5f; color: white; }
  button { font: inherit; padding: 8px 14px; border: 0; border-radius: 8px; background: #1f5fbf; color: white; cursor: pointer; }
  button.small { background: #e3e7ec; color: #222; padding: 4px 11px; }
  main { padding: 20px; display: grid; gap: 20px; }
  .products { display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 14px; }
  .product, .cart { background: white; border-radius: 12px; padding: 16px; }
  .product { text-align: center; }
  .picture { font-size: 3rem; }
  .line { display: grid; grid-template-columns: 1fr auto auto; gap: 12px; align-items: center; padding: 8px 0; border-bottom: 1px solid #ddd; }
  .total { display: flex; justify-content: space-between; font-size: 1.2rem; font-weight: bold; margin: 14px 0; }
</style>
</head>
<body>
  <header>
    <strong>Little Shop</strong>
    <a href="#cart" style="color: white">🛒 Cart (<span id="count">0</span>)</a>
  </header>
  <main>
    <section class="products" id="products" aria-label="Products"></section>
    <section class="cart" id="cart">
      <h2>Your cart</h2>
      <div id="lines"></div>
      <div class="total"><span>Total</span><span id="total"></span></div>
      <button id="checkout">Check out</button>
      <p id="message" role="status"></p>
    </section>
  </main>

  <script>
    const products = [
      { id: "mug", name: "Mug", picture: "☕", cents: 850 },
      { id: "cap", name: "Cap", picture: "🧢", cents: 1499 },
      { id: "book", name: "Notebook", picture: "📓", cents: 525 },
      { id: "bag", name: "Backpack", picture: "🎒", cents: 3999 },
    ];

    const $ = (selector) => document.querySelector(selector);
    const find = (id) => products.find((product) => product.id === id);
    const money = (cents) => (cents / 100).toLocaleString("en-US", { style: "currency", currency: "USD" });
    const make = (tag, text, className = "") => {
      const element = document.createElement(tag);
      element.textContent = text;
      element.className = className;
      return element;
    };
    const makeButton = (text, name, action, className) => {
      const button = make("button", text, className);
      button.setAttribute("aria-label", name);
      button.addEventListener("click", action);
      return button;
    };

    // ----- Cart -----
    let cart = JSON.parse(localStorage.getItem("lesson-cart")) ?? {};
    for (const id in cart) if (!find(id)) delete cart[id];   // no longer sold

    function setAmount(id, amount) {
      if (amount > 0) cart[id] = Math.min(amount, 99);
      else delete cart[id];
      localStorage.setItem("lesson-cart", JSON.stringify(cart));
      $("#message").textContent = "";
      drawCart();
    }

    function drawCart() {
      const lines = Object.entries(cart);
      $("#lines").replaceChildren(...lines.map(([id, amount]) => {
        const product = find(id);
        const line = make("div", "", "line");
        const buttons = document.createElement("div");
        buttons.append(
          makeButton("−", `One less ${product.name}`, () => setAmount(id, amount - 1), "small"),
          ` ${amount} `,
          makeButton("+", `One more ${product.name}`, () => setAmount(id, amount + 1), "small"),
        );
        line.append(make("span", product.name), buttons, make("span", money(product.cents * amount)));
        return line;
      }));
      if (lines.length === 0) $("#lines").textContent = "Nothing here yet.";

      $("#count").textContent = lines.reduce((sum, [, amount]) => sum + amount, 0);
      $("#total").textContent = money(lines.reduce((sum, [id, amount]) => sum + find(id).cents * amount, 0));
      $("#checkout").disabled = lines.length === 0;
    }

    // ----- Products -----
    for (const product of products) {
      const card = make("article", "", "product");
      card.append(
        make("div", product.picture, "picture"),
        make("h3", product.name),
        make("p", money(product.cents)),
        makeButton("Add to cart", `Add ${product.name} to cart`, () => setAmount(product.id, (cart[product.id] ?? 0) + 1)),
      );
      $("#products").append(card);
    }

    $("#checkout").addEventListener("click", () => {
      const total = $("#total").textContent;
      cart = {};
      localStorage.removeItem("lesson-cart");
      drawCart();
      $("#message").textContent = `Thanks! This is only practice, so you didn't pay ${total}.`;
    });
    drawCart();
  </script>
</body>
</html>
```

## Make it your own
1. Add your own products.
2. Add a **Remove** button to each line.
3. Make delivery free for orders over $50, and $5 for the rest.
4. Add a search box and categories.

## Selling for real
- **Never collect card numbers on your own page.** Use a payment company, such as Stripe or PayPal. Its checkout page handles the card.
- **Never trust the total from the browser.** Visitors can change anything on a page with F12. A server has to look up the prices again.
- **Check your host's rules.** GitHub Pages, for example, doesn't allow online shops.
