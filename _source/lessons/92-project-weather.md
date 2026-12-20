# Project: a weather page
Search for a city and show its weather now and for the next days.

## What you'll build
A page that gets real weather from the internet. Without internet, it can show an example.

## Step 1: Two questions, two addresses
**Open-Meteo** gives weather for free, without an account, for projects that don't make money. It only understands positions on the map, so you need two requests:

1. **Where is it?** Turns "Paris" into a latitude and longitude.
2. **What's the weather there?** Turns that position into temperatures.

## Step 2: Build addresses safely
Names can have spaces and accents. `URLSearchParams` writes them correctly:

```js
const address = "https://geocoding-api.open-meteo.com/v1/search?" +
  new URLSearchParams({ name: "São Paulo", count: 1 });
```

## Step 3: Wait for both
The second request needs the answer of the first, so they go one after the other:

```js
const place = await findPlace("Paris");
const weather = await getWeather(place);
```

## Step 4: Codes to pictures
The weather comes as a number. `0` is a clear sky, and `61` is light rain. A small function turns the groups into a picture and a word.

## Step 5: Ignore old answers
If someone searches for "Rome" and then quickly for "Oslo", the answer for Rome might arrive **last**. Count the searches, and skip any answer that isn't for the newest one.

## Try it
Searching needs internet. The button below it shows the example.

```html try
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Weather</title>
<style>
  * { box-sizing: border-box; }
  body { margin: 0; min-height: 100vh; padding: 24px; font-family: system-ui, sans-serif; background: linear-gradient(#1d5b8f, #3c86b8); color: white; }
  main { max-width: 520px; margin: auto; text-align: center; }
  form { display: flex; gap: 8px; }
  input { flex: 1; min-width: 0; }
  input, button { font: inherit; padding: 10px 14px; border: 0; border-radius: 10px; }
  .now { font-size: 4rem; margin: 10px 0 0; }
  .days { display: grid; grid-template-columns: repeat(5, 1fr); gap: 8px; margin-top: 24px; padding: 0; list-style: none; }
  .days li { padding: 12px 4px; border-radius: 12px; background: rgb(0 0 0 / 25%); }
  .days .icon { font-size: 1.8rem; }
  footer { margin-top: 30px; font-size: 0.85rem; }
  footer a { color: white; }
</style>
</head>
<body>
  <main>
    <form id="form">
      <input id="city" aria-label="City" placeholder="City, like Paris" required>
      <button>Search</button>
    </form>
    <p><button id="example" type="button">Show an example</button></p>
    <p id="status" role="status"></p>

    <div id="result" hidden>
      <h1 id="place"></h1>
      <p class="now"><span id="icon"></span> <span id="temperature"></span></p>
      <p id="details"></p>
      <ul class="days" id="days"></ul>
    </div>
    <footer>Weather data by <a href="https://open-meteo.com/">Open-Meteo.com</a></footer>
  </main>

  <script>
    const $ = (selector) => document.querySelector(selector);

    async function getJson(address, options) {
      const response = await fetch(`${address}?${new URLSearchParams(options)}`);
      if (!response.ok) throw new Error(`the weather service said ${response.status}`);
      return response.json();
    }

    async function findPlace(name) {
      const { results } = await getJson("https://geocoding-api.open-meteo.com/v1/search", { name, count: 1 });
      if (!results?.length) throw new Error(`I can't find "${name}"`);
      return results[0];
    }

    function getWeather({ latitude, longitude }) {
      return getJson("https://api.open-meteo.com/v1/forecast", {
        latitude,
        longitude,
        current: "temperature_2m,weather_code,wind_speed_10m",
        daily: "weather_code,temperature_2m_max,temperature_2m_min",
        timezone: "auto",
        forecast_days: 5,
      });
    }

    function describe(code) {
      if (code === 0) return ["☀️", "Clear"];
      if (code <= 2) return ["🌤️", "Some clouds"];
      if (code === 3) return ["☁️", "Cloudy"];
      if (code <= 48) return ["🌫️", "Fog"];
      if (code <= 67) return ["🌧️", "Rain"];
      if (code <= 77) return ["🌨️", "Snow"];
      if (code <= 82) return ["🌦️", "Showers"];
      if (code <= 86) return ["🌨️", "Snow showers"];
      return ["⛈️", "Thunderstorm"];
    }

    function show(name, { current, daily }) {
      const [icon, words] = describe(current.weather_code);
      $("#place").textContent = name;
      $("#icon").textContent = icon;
      $("#temperature").textContent = `${Math.round(current.temperature_2m)}°C`;
      $("#details").textContent = `${words}, wind ${Math.round(current.wind_speed_10m)} km/h`;

      $("#days").replaceChildren(...daily.time.map((date, i) => {
        const [dayIcon, dayWords] = describe(daily.weather_code[i]);
        const item = document.createElement("li");
        const day = document.createElement("div");
        const picture = document.createElement("div");
        const numbers = document.createElement("div");
        day.textContent = new Date(date + "T00:00").toLocaleDateString("en-US", { weekday: "short" });
        picture.className = "icon";
        picture.textContent = dayIcon;
        picture.setAttribute("role", "img");
        picture.setAttribute("aria-label", dayWords);
        numbers.textContent = `${Math.round(daily.temperature_2m_max[i])}° / ${Math.round(daily.temperature_2m_min[i])}°`;
        item.append(day, picture, numbers);
        return item;
      }));
      $("#result").hidden = false;
    }

    let newest = 0;
    async function search(city) {
      const mine = ++newest;
      $("#status").textContent = "Looking outside…";
      try {
        const place = await findPlace(city);
        const weather = await getWeather(place);
        if (mine !== newest) return;        // a newer search has started
        show([place.name, place.country].filter(Boolean).join(", "), weather);
        $("#status").textContent = "";
      } catch (error) {
        if (mine !== newest) return;
        $("#result").hidden = true;
        $("#status").textContent = `That didn't work: ${error.message}. Are you online?`;
      }
    }

    $("#form").addEventListener("submit", (event) => {
      event.preventDefault();
      search($("#city").value.trim());
    });

    $("#example").addEventListener("click", () => {
      newest++;
      $("#status").textContent = "This is made-up weather.";
      show("Example Town", {
        current: { temperature_2m: 21.4, weather_code: 2, wind_speed_10m: 9 },
        daily: {
          time: ["2026-06-01", "2026-06-02", "2026-06-03", "2026-06-04", "2026-06-05"],
          weather_code: [2, 0, 61, 95, 3],
          temperature_2m_max: [23, 26, 18, 17, 20],
          temperature_2m_min: [12, 14, 11, 10, 11],
        },
      });
    });
  </script>
</body>
</html>
```

## Make it your own
1. Remember the last city with `localStorage`, and load it at the start.
2. Add a °C / °F switch. Add `temperature_unit: "fahrenheit"` to the request.
3. Change the background color with the weather.
4. Show several matches, because there's more than one Paris. Use a bigger `count`.

## If something goes wrong
- **"Failed to fetch":** you're offline, or something is blocking the address.
- **A number looks wrong:** open the full address in a browser tab to see exactly what came back.
