(() => {
const B = document.body, root = B.dataset.root, main = document.querySelector("main");
const el = (tag, props = {}, ...kids) => { const e = document.createElement(tag); for (const k in props) k.includes("-") || k === "role" ? e.setAttribute(k, props[k]) : e[k] = props[k]; e.append(...kids); return e; };
const words = s => s.toLowerCase().split(/\s+/).filter(Boolean);
const hashQ = () => { const m = /^#q=(.*)/.exec(location.hash); try { return m ? decodeURIComponent(m[1]) : ""; } catch { return ""; } };
const keepQ = v => history.replaceState(null, "", v ? "#q=" + encodeURIComponent(v) : location.pathname);

/* ---------- search ---------- */
let loading;
const load = () => loading ??= new Promise((ok, no) => { const s = el("script", { src: root + "search.js" }); s.onload = () => { for (const q of Q) q.t = q[1].toLowerCase(); ok(); }; s.onerror = no; document.head.append(s); });
const KINDS = ["All", "Lessons", "Reference", "Course", "Questions"];
const RANK = { Lessons: 0, Reference: 1, Course: 2, Questions: 3 };
function query(text) {           // Q rows: [key, title, href, votes, labels, kind, short name]
  const w = words(text), whole = w.join(" "), tiers = [[], [], [], []];
  if (!w.length) return [];
  for (const q of Q) {
    if (!w.every(x => q[0].includes(x))) continue;
    const named = q[5] === "Lessons" && w.every(x => q.t.split(/[^\p{L}\p{N}]+/u).includes(x)); // a lesson about exactly this
    tiers[named || q.t === whole || q[6] === whole ? 0 : q.t.startsWith(whole) || (q[6] || "").startsWith(whole) ? 1 : w.every(x => q.t.includes(x)) ? 2 : 3].push(q);
  }
  for (const t of tiers) t.sort((a, b) => RANK[a[5]] - RANK[b[5]] || b[3] - a[3]);
  return tiers.flat();
}
function mount(box, input, out, max, full) {
  let kind = "All";
  const chips = el("div", { className: "chips", role: "group", "aria-label": "Show" }), status = el("p", { className: "meta", role: "status" }), list = el("ul", { className: "res" });
  out.append(chips, status, list); out.hidden = true;
  async function draw() {
    const text = input.value.trim();
    if (full) keepQ(text);
    if (!text) { out.hidden = true; return; }
    out.hidden = false;
    try { await load(); } catch { status.textContent = "The search file is missing. Is search.js still in this folder?"; return; }
    if (text !== input.value.trim()) return;      // something newer was typed
    const all = query(text), count = k => k === "All" ? all.length : all.filter(q => q[5] === k).length;
    if (!count(kind)) kind = "All";
    const focused = chips.contains(document.activeElement);
    chips.replaceChildren(...KINDS.filter(count).map(k => { const b = el("button", { type: "button", "aria-pressed": k === kind }, `${k} ${count(k).toLocaleString()}`); b.onclick = () => { kind = k; draw(); }; return b; }));
    if (focused) chips.querySelector("[aria-pressed=true]")?.focus();
    const hits = kind === "All" ? all : all.filter(q => q[5] === kind);
    status.textContent = !hits.length ? "Nothing found. Try fewer words." : hits.length > max ? `Showing the first ${max} of ${hits.length.toLocaleString()}` : "";
    list.replaceChildren(...hits.slice(0, max).map(q => { const a = el("a", { href: root + q[2] }, q[1] + " "); for (const l of q[4]) a.append(el("span", { className: "tag" }, l)); if (q[5] === "Questions") a.append(el("span", { className: "meta" }, `${q[3]} votes`)); return el("li", {}, a); }));
    if (!full && hits.length > max) list.append(el("li", {}, el("a", { href: root + "index.html#q=" + encodeURIComponent(text) }, "See all results →")));
  }
  input.addEventListener("input", draw); input.addEventListener("focus", () => { load().catch(() => {}); if (input.value.trim()) draw(); });
  box.addEventListener("keydown", e => {
    const links = [input, ...list.querySelectorAll("a")], i = links.indexOf(document.activeElement);
    if (e.key === "ArrowDown" && i >= 0 && links[i + 1]) { e.preventDefault(); links[i + 1].focus(); }
    else if (e.key === "ArrowUp" && i > 0) { e.preventDefault(); links[i - 1].focus(); }
    else if (e.key === "Enter" && document.activeElement === input && links[1]) links[1].click();
    else if (e.key === "Escape" && !full) { out.hidden = true; input.focus(); }
  });
  return draw;
}

/* ---------- top bar ---------- */
const menuBtn = el("button", { id: "menu-btn", type: "button", "aria-expanded": "false", "aria-controls": "side" }, "☰ Menu");
const top = el("header", { id: "top" });
const nav = el("nav", { "aria-label": "Main" });
nav.append(...[["Home", "index.html", "home"], ["Lessons", "lessons/index.html", "lessons"], ["Reference", "reference/index.html", "reference"], ["Course", "course/index.html", "course"], ["Questions", "questions.html", "questions"]].map(([t, h, s]) => { const a = el("a", { href: root + h }, t); if (s === B.dataset.section) a.setAttribute("aria-current", "true"); return a; }));
top.append(menuBtn, nav); B.prepend(top);
const setTop = () => document.documentElement.style.setProperty("--top", top.offsetHeight + "px"); new ResizeObserver(setTop).observe(top); // the bar is taller on phones
const home = document.querySelector("#home-search"); let box;
if (home) {
  box = home.querySelector("input"); const draw = mount(home, box, home.querySelector(".out"), 100, true);
  const fromHash = () => { const v = hashQ(); if (v !== box.value.trim()) { box.value = v; draw(); } };
  addEventListener("hashchange", fromHash); fromHash();
} else {
  const find = el("div", { id: "find", role: "search" }), out = el("div", { className: "box" });
  box = el("input", { type: "search", placeholder: "Search  ( / )", "aria-label": "Search everything" });
  find.append(box, out); top.append(find); mount(find, box, out, 12, false);
  document.addEventListener("click", e => { if (!find.contains(e.target)) out.hidden = true; });
}
document.addEventListener("keydown", e => { if (e.key === "/" && !e.ctrlKey && !e.metaKey && !e.altKey && !/^(INPUT|TEXTAREA|SELECT)$/.test(document.activeElement.tagName)) { e.preventDefault(); box.focus(); box.select(); } });

setTop();

/* ---------- side menu, breadcrumbs, previous/next ---------- */
const tree = window.TREE, path = B.dataset.path, side = el("nav", { id: "side", "aria-label": "Side menu" });
const menu = (title, items) => { // items: [href, text, isCurrent]
  if (!items.length) return null;
  const ul = el("ul", {}, ...items.map(([h, t, c]) => { const a = el("a", { href: h }, t); if (c) a.setAttribute("aria-current", "page"); return el("li", {}, a); }));
  side.append(el("h2", {}, title), ul); return ul;
};
const crumbs = items => { const p = el("nav", { id: "crumbs", "aria-label": "You are here" }); items.forEach(([h, t], i) => { if (i) p.append(" › "); p.append(h ? el("a", { href: h }, t) : t); }); main.prepend(p); };
const pager = (prev, next) => { if (!prev && !next) return; const d = el("nav", { className: "pager", "aria-label": "Previous and next" }); if (prev) d.append(el("a", { href: prev[0] }, el("small", {}, "← Previous"), prev[1])); if (next) d.append(el("a", { href: next[0] }, el("small", {}, "Next →"), next[1])); main.append(d); };
const toc = () => { const hs = [...main.querySelectorAll("h2[id]")]; if (hs.length > 2) menu("On this page", hs.map(h => ["#" + encodeURIComponent(h.id), h.textContent])); };

if (tree && tree.groups) {                      // lessons
  const flat = tree.groups.flatMap(g => g.items.map(i => [...i, g.name])), i = flat.findIndex(x => x[0] === path);
  for (const g of tree.groups) menu(g.name, g.items.map(([f, t]) => [root + "lessons/" + f + ".html", t, f === path]));
  if (i >= 0) { const at = x => x && [root + "lessons/" + x[0] + ".html", x[1]]; crumbs([[root + "lessons/index.html", "Lessons"], [root + "lessons/index.html#" + tree.groups.find(g => g.name === flat[i][2]).id, flat[i][2]], [, flat[i][1]]]); pager(at(flat[i - 1]), at(flat[i + 1])); }
} else if (tree) {                              // course and reference: rows of [path, title], in order
  const base = root + tree.base, names = new Map(tree.pages), up = p => p.includes("/") ? p.slice(0, p.lastIndexOf("/")) : "";
  const href = p => base + (p ? p + "/" : "") + "index.html", kids = new Map();
  for (const [p] of tree.pages) if (p) { let q = up(p); while (q && !names.has(q)) q = up(q); kids.has(q) ? kids.get(q).push(p) : kids.set(q, [p]); }
  const parent = p => { let q = up(p); while (q && !names.has(q)) q = up(q); return q; };
  const trail = []; for (let p = path; p; p = parent(p)) trail.unshift(p);
  const start = tree.base === "course/" ? [] : [[root + "reference/index.html", "Reference"]];
  crumbs([...start, ["", ...trail].map(p => [p === path ? "" : href(p), names.get(p)])].flatMap((x, i) => i < start.length ? [x] : x));
  toc();
  const here = kids.has(path) ? path : parent(path), items = kids.get(here) || [];
  const ul = menu(names.get(here), items.map(p => [href(p), names.get(p), p === path]));
  if (ul && items.length > 20) {
    const f = el("input", { type: "search", placeholder: `Filter ${items.length} pages…`, "aria-label": "Filter this menu" });
    f.oninput = () => { const w = words(f.value); for (const li of ul.children) li.hidden = !w.every(x => li.textContent.toLowerCase().includes(x)); }; ul.before(f);
  }
  if (tree.base === "course/" && path) {        // reading order: a page, then the pages inside it
    const order = []; const walk = p => { order.push(p); (kids.get(p) || []).forEach(walk); }; walk("");
    const i = order.indexOf(path), at = p => p !== undefined && [href(p), names.get(p)]; pager(at(order[i - 1]), at(order[i + 1]));
  }
} else if (B.dataset.section === "questions" && main.querySelector("#l")) crumbs([[root + "questions.html", "Questions"], [, main.querySelector("h1").textContent]]);
if (side.childElementCount) {
  B.classList.add("side"); top.after(side);
  const c = side.querySelector("[aria-current]"); if (c) side.scrollTop = c.offsetTop - side.clientHeight / 2;
  const set = o => { B.classList.toggle("menu", o); menuBtn.setAttribute("aria-expanded", o); };
  menuBtn.onclick = () => set(!B.classList.contains("menu")); main.addEventListener("click", () => set(false)); side.addEventListener("click", e => { if (e.target.closest("a")) set(false); });
  document.addEventListener("keydown", e => { if (e.key === "Escape") set(false); });
} else menuBtn.remove();
if (location.hash && !hashQ()) document.getElementById(decodeURIComponent(location.hash.slice(1)))?.scrollIntoView();

/* ---------- filter on question lists ---------- */
const s = document.querySelector("#s"), n = document.querySelector("#n");
if (s) { const li = [...document.querySelectorAll("#l li")]; const f = () => { const w = words(s.value); let c = 0; for (const e of li) { const ok = w.every(x => e.dataset.t.includes(x)); e.hidden = !ok; c += ok; } n.textContent = `${c.toLocaleString()} questions`; keepQ(s.value.trim()); }; s.value = hashQ(); s.oninput = f; f(); }

/* ---------- code editors ---------- */
// Links like "#top" inside a preview would load the outer page, so scroll by hand instead.
const FIX = '<script>addEventListener("click",e=>{const a=e.target.closest&&e.target.closest(\'a[href^="#"]\');if(a){if(e.defaultPrevented)return;e.preventDefault();location.hash=a.getAttribute("href");const t=document.getElementById(a.getAttribute("href").slice(1));t&&t.scrollIntoView()}})<\/script>';
const RUN = '<script>(' + function () {
  const show = (v, deep = 0, seen = []) => {
    if (typeof v === "string") return deep ? JSON.stringify(v) : v;
    if (typeof v === "bigint") return v + "n";
    if (typeof v === "function") return /^class\b/.test(Function.prototype.toString.call(v)) ? `class ${v.name}` : `function ${v.name || "(no name)"}()`;
    if (v === null || typeof v !== "object") return Object.is(v, -0) ? "-0" : String(v);
    if (v instanceof Error) return `${v.name}: ${v.message}`;
    if (seen.includes(v)) return "(itself)"; if (deep > 3) return Array.isArray(v) ? "[…]" : "{…}";
    const go = x => show(x, deep + 1, [...seen, v]), name = Object.getPrototypeOf(v)?.constructor?.name;
    if (v instanceof Date || v instanceof RegExp) return String(v instanceof Date && !isNaN(v) ? v.toISOString() : v);
    if (v instanceof Map) return `Map(${v.size}) {` + [...v].map(([a, b]) => `${go(a)} => ${go(b)}`).join(", ") + "}";
    if (v instanceof Set) return `Set(${v.size}) {` + [...v].map(go).join(", ") + "}";
    if (Array.isArray(v)) { const p = []; for (let i = 0; i < Math.min(v.length, 100); i++) p.push(i in v ? go(v[i]) : "empty"); if (v.length > 100) p.push("…"); return "[" + p.join(", ") + "]"; }
    if (ArrayBuffer.isView(v) && "length" in v) return `${name} [` + [...v.slice(0, 100)].map(go).join(", ") + "]";
    const p = Reflect.ownKeys(v).filter(k => Object.prototype.propertyIsEnumerable.call(v, k)).map(k => { const d = Object.getOwnPropertyDescriptor(v, k); return `${typeof k === "symbol" ? `[${String(k)}]` : k}: ${d.get ? "(getter)" : go(d.value)}`; });
    return (name && name !== "Object" ? name + " " : "") + (p.length ? `{ ${p.join(", ")} }` : "{}");
  };
  const send = (kind, text) => parent.postMessage({ play: 1, kind, text }, "*");
  const safe = v => { try { return show(v); } catch (e) { return `(can't show this: ${e.message})`; } };
  const fmt = a => { if (typeof a[0] === "string" && /%[sdifoOc]/.test(a[0])) { const r = a.slice(1); return [a[0].replace(/%([sdifoOc%])/g, (m, c) => c === "%" ? "%" : !r.length ? m : c === "c" ? (r.shift(), "") : c === "d" || c === "i" ? String(parseInt(r.shift())) : safe(r.shift())), ...r.map(safe)].join(" "); } return a.map(safe).join(" "); };
  let pad = ""; const count = {}, out = k => (...a) => send(k, pad + fmt(a).replace(/\n/g, "\n" + pad));
  Object.assign(console, { log: out("log"), info: out("log"), debug: out("log"), warn: out("log"), dir: v => out("log")(v), table: v => out("log")(v), error: out("err"), group: (...a) => { if (a.length) out("log")(...a); pad += "  "; }, groupEnd: () => { pad = pad.slice(2); }, assert: (c, ...a) => { if (!c) out("err")("Assertion failed:", ...a); }, count: (l = "default") => out("log")(`${l}: ${count[l] = (count[l] || 0) + 1}`), clear: () => send("clear", "") });
  addEventListener("error", e => { send("err", `${e.message}${e.lineno ? ` (line ${e.lineno})` : ""}`); e.preventDefault(); });
  addEventListener("unhandledrejection", e => { send("err", "Uncaught (in promise) " + safe(e.reason)); e.preventDefault(); });
  addEventListener("message", e => { if (e.source !== parent) return; const s = document.createElement("script"); s.textContent = e.data; document.body.append(s); send("done", ""); });
  send("ready", "");
} + ')()<\/script>';
for (const p of document.querySelectorAll(".play")) {
  const t = p.querySelector("textarea"), first = t.value, isJs = p.classList.contains("js"), bar = el("div", { className: "bar" }); let frame = p.querySelector("iframe"), run, wait;
  const button = (text, cls, fn) => { const b = el("button", { type: "button", className: cls }, text); b.onclick = fn; bar.append(b); };
  if (isJs) {
    const out = p.querySelector(".out"); t.style.height = Math.min(560, Math.max(120, first.split("\n").length * 21 + 34)) + "px"; let lines = 0;
    const add = (kind, text) => { if (++lines > 1000) return; out.append(el("div", { className: kind }, lines === 1000 ? "… too much to show" : text || " ")); };
    run = () => { const f = el("iframe", { title: "Runner", srcdoc: RUN, "aria-hidden": "true" }); f.sandbox = "allow-scripts allow-modals"; frame.replaceWith(f); frame = f; out.replaceChildren(); lines = 0; };
    addEventListener("message", e => { if (e.source !== frame.contentWindow || !e.data?.play) return; const { kind, text } = e.data;
      if (kind === "ready") frame.contentWindow.postMessage(t.value, "*"); else if (kind === "clear") out.replaceChildren(); else if (kind === "done") { if (!lines) out.append(el("div", { className: "meta" }, "(Nothing was printed. Use console.log to show something.)")); } else { if (!lines) out.replaceChildren(); add(kind, text); } });
    button("▶ Run", "run", () => run());
  } else {
    run = () => { frame.srcdoc = t.value + FIX; };
    t.addEventListener("input", () => { clearTimeout(wait); wait = setTimeout(run, 400); });
  }
  t.addEventListener("keydown", e => {
    if (e.key === "Enter" && (e.ctrlKey || e.metaKey)) { e.preventDefault(); run(); }
    else if (e.key === "Escape") t.blur();      // lets keyboard users leave the box, since Tab types spaces
    else if (e.key === "Tab" && !e.shiftKey && !e.ctrlKey) { e.preventDefault(); t.setRangeText("  ", t.selectionStart, t.selectionEnd, "end"); t.dispatchEvent(new Event("input")); }
  });
  button("Start over", "reset", () => { t.value = first; run(); });
  if (!isJs) button("Download as index.html", "save", () => { const a = el("a", { href: URL.createObjectURL(new Blob([t.value], { type: "text/html" })), download: "index.html" }); a.click(); });
  p.prepend(bar);
  // start each example only when it comes into view
  new IntersectionObserver((x, o) => { if (x.some(e => e.isIntersecting)) { o.disconnect(); run(); } }, { rootMargin: "300px" }).observe(p);
}
})();
