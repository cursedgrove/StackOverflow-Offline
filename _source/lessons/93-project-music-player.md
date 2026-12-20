# Project: a music player
Play your own music files with a playlist, a progress bar and volume.

## What you'll build
A player for songs on your computer. The files stay on your computer, because nothing is uploaded.

## Step 1: The browser does the hard part
An `<audio>` element can already play, pause and jump. You only build the buttons:

```js
audio.play();
audio.pause();
audio.currentTime = 30;   // jump to 30 seconds
```

## Step 2: Follow the music, not the buttons
Music can also stop by itself, or with the keys on a keyboard or headset. So don't change the button when it's clicked. Change it when the **audio** says something happened:

```js
audio.addEventListener("play", () => { button.textContent = "⏸"; });
audio.addEventListener("pause", () => { button.textContent = "▶"; });
```

## Step 3: Open files from the computer
A file box gives you the files. `URL.createObjectURL` makes a temporary address for each one:

```js
songs.push({ name: file.name, address: URL.createObjectURL(file) });
```

## Step 4: Playing can fail
`play()` gives back a promise. It fails if the browser can't read that kind of file, or if the person hasn't clicked anything yet. Always handle that.

## Try it
It starts with three short tunes made by code. Add your own songs with the file box.

```html try
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Music player</title>
<style>
  * { box-sizing: border-box; }
  body { margin: 0; padding: 20px; font-family: system-ui, sans-serif; background: #17131f; color: white; }
  main { max-width: 420px; margin: auto; }
  input[type="range"] { width: 100%; accent-color: #c77dff; }
  .time { display: flex; justify-content: space-between; font-size: 0.85rem; }
  .buttons { display: flex; justify-content: center; gap: 12px; margin: 14px 0; }
  .buttons button { width: 60px; height: 60px; font-size: 1.4rem; border: 0; border-radius: 50%; background: #3c2a56; color: white; cursor: pointer; }
  #songs { padding: 0; list-style: none; }
  #songs button { width: 100%; padding: 12px; font: inherit; text-align: left; border: 0; border-bottom: 1px solid #3c2a56; background: none; color: white; cursor: pointer; overflow-wrap: anywhere; }
  #songs [aria-current] { background: #3c2a56; font-weight: bold; }
  label { display: block; margin: 14px 0; }
</style>
</head>
<body>
  <main>
    <h1 id="title">Pick a song</h1>
    <input id="place" type="range" min="0" max="100" step="0.1" value="0" aria-label="Place in the song">
    <div class="time"><span id="now">0:00</span><span id="length">0:00</span></div>
    <div class="buttons">
      <button id="previous" aria-label="Previous song">⏮</button>
      <button id="play" aria-label="Play">▶</button>
      <button id="next" aria-label="Next song">⏭</button>
    </div>
    <label>Volume <input id="volume" type="range" min="0" max="1" step="0.05" value="0.5"></label>
    <p id="status" role="status"></p>
    <ul id="songs"></ul>
    <label>Add songs <input id="files" type="file" accept="audio/*" multiple></label>
  </main>

  <script>
    const $ = (selector) => document.querySelector(selector);
    const audio = new Audio();
    audio.volume = 0.5;

    // Makes a small sound file from a list of notes (in Hz), so this page needs no music files
    function makeTune(notes) {
      const rate = 8000;
      const perNote = rate * 0.4;
      const data = new DataView(new ArrayBuffer(44 + notes.length * perNote * 2));
      const write = (at, text) => [...text].forEach((letter, i) => data.setUint8(at + i, letter.charCodeAt(0)));
      write(0, "RIFF"); data.setUint32(4, data.byteLength - 8, true);
      write(8, "WAVEfmt "); data.setUint32(16, 16, true);
      data.setUint16(20, 1, true); data.setUint16(22, 1, true);
      data.setUint32(24, rate, true); data.setUint32(28, rate * 2, true);
      data.setUint16(32, 2, true); data.setUint16(34, 16, true);
      write(36, "data"); data.setUint32(40, data.byteLength - 44, true);
      notes.forEach((note, n) => {
        for (let i = 0; i < perNote; i++) {
          const fade = 1 - i / perNote;
          data.setInt16(44 + (n * perNote + i) * 2, Math.sin((2 * Math.PI * note * i) / rate) * fade * 12000, true);
        }
      });
      return URL.createObjectURL(new Blob([data], { type: "audio/wav" }));
    }

    const songs = [
      { name: "Going up", address: makeTune([262, 294, 330, 349, 392, 440, 494, 523]) },
      { name: "Coming down", address: makeTune([523, 494, 440, 392, 349, 330, 294, 262]) },
      { name: "Doorbell", address: makeTune([392, 330, 392, 330, 262]) },
    ];
    let current = -1;

    const clock = (seconds) => {
      if (!Number.isFinite(seconds)) return "0:00";
      return `${Math.floor(seconds / 60)}:${String(Math.floor(seconds % 60)).padStart(2, "0")}`;
    };

    function drawSongs() {
      $("#songs").replaceChildren(...songs.map((song, index) => {
        const item = document.createElement("li");
        const button = document.createElement("button");
        button.textContent = song.name;
        if (index === current) button.setAttribute("aria-current", "true");
        button.addEventListener("click", () => playSong(index));
        item.append(button);
        return item;
      }));
    }

    async function start() {
      try {
        await audio.play();
        $("#status").textContent = "";
      } catch (error) {
        // AbortError only means that another song was picked quickly
        if (error.name !== "AbortError") $("#status").textContent = "This browser can't play that file.";
      }
    }

    function playSong(index) {
      current = (index + songs.length) % songs.length;
      audio.src = songs[current].address;
      $("#title").textContent = songs[current].name;
      drawSongs();
      return start();
    }

    // ----- Buttons -----
    $("#play").addEventListener("click", () => {
      if (current < 0) playSong(0);
      else if (audio.paused) start();
      else audio.pause();
    });
    $("#next").addEventListener("click", () => playSong(current + 1));
    $("#previous").addEventListener("click", () => {
      // Like most players: first go back to the start of the song
      if (audio.currentTime > 3) audio.currentTime = 0;
      else playSong(Math.max(current, 0) - 1);
    });
    $("#volume").addEventListener("input", () => { audio.volume = $("#volume").value; });
    $("#place").addEventListener("input", () => {
      if (audio.duration) audio.currentTime = ($("#place").value / 100) * audio.duration;
    });
    $("#files").addEventListener("change", () => {
      for (const file of $("#files").files) {
        songs.push({ name: file.name.replace(/\.\w+$/, ""), address: URL.createObjectURL(file) });
      }
      $("#files").value = "";
      drawSongs();
    });

    // ----- What the music does -----
    const showState = () => {
      $("#play").textContent = audio.paused ? "▶" : "⏸";
      $("#play").setAttribute("aria-label", audio.paused ? "Play" : "Pause");
    };
    audio.addEventListener("play", showState);
    audio.addEventListener("pause", showState);
    audio.addEventListener("ended", () => playSong(current + 1));
    audio.addEventListener("durationchange", () => { $("#length").textContent = clock(audio.duration); });
    audio.addEventListener("timeupdate", () => {
      $("#now").textContent = clock(audio.currentTime);
      $("#place").value = audio.duration ? (audio.currentTime / audio.duration) * 100 : 0;
    });

    drawSongs();
  </script>
</body>
</html>
```

## Make it your own
1. Add a button that plays songs in random order.
2. Add a button that repeats one song.
3. Let the space bar play and pause.
4. Put your own music on your site: save `song.mp3` next to the page and add `{ name: "My song", address: "song.mp3" }`.

## Good to know
- **Your songs are gone after reloading.** For safety, a page can't keep access to your files, so you pick them again.
- **Only put music online that you're allowed to share.** Buying a song doesn't let you publish it.
