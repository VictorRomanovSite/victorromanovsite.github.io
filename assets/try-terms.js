// try-tender-terms.html: runs the TenderSRB tender-terms rules in a Linux VM (unkernel, WebAssembly) in this tab.
// The VM, the Python packages and the code are fetched from this origin, and only after "Analyze".
// No telemetry, no storage. The text never leaves the page.
"use strict";

const $ = (id) => document.getElementById(id);
const MEM_MIB = 256;
const GUEST_DIR = "/mnt/terms";

const input = $("tt-input");
const runBtn = $("tt-run");
const statusEl = $("tt-status");
const bar = $("tt-bar");
const out = $("tt-out");
const tbody = $("tt-table").tBodies[0];
const textEl = $("tt-text");

const LABELS = {
  delivery_term: "Delivery term",
  advance_percent: "Advance payment",
  payment_days: "Payment term",
  guarantee_bid: "Bid guarantee",
  guarantee_performance: "Performance guarantee",
  guarantee_advance_return: "Advance return guarantee",
  guarantee_defects: "Defects guarantee",
  criterion: "Award criterion",
  lots: "Lots",
  delivery_place: "Place of delivery",
};
const FORMS = { menica: "promissory note (menica)", bank_guarantee: "bank guarantee" };

function say(text) {
  statusEl.textContent = text;
}

function jspiPresent() {
  return typeof WebAssembly === "object" && typeof WebAssembly.promising === "function";
}

function money(n) {
  return n.toLocaleString("en-US", { maximumFractionDigits: 2 });
}

// The value of one term as a short English phrase. The raw JSON stays in data-value.
export function formatValue(field, v) {
  switch (field) {
    case "delivery_term":
    case "payment_days":
      return v.amount + " " + (v.day_type ? v.day_type + " " : "") + v.unit;
    case "advance_percent":
      return v.percent === 0 ? "0% (no advance)" : v.percent + "%";
    case "criterion":
      return v.kind === "lowest_price" ? "Lowest price" : "Most economically advantageous tender";
    case "lots":
      return v.split ? v.count + " lots" : "One lot";
    case "delivery_place":
      return v.text;
    default: {
      const parts = [];
      if (v.percent !== undefined) { parts.push(v.percent + "%"); }
      if (v.amount_rsd !== undefined) { parts.push(money(v.amount_rsd) + " RSD"); }
      (v.forms || []).forEach((f) => parts.push(FORMS[f] || f));
      return parts.join(", ");
    }
  }
}

// Python offsets count code points, JS strings count UTF-16 units.
function toUnits(text, cpOffset) {
  return Array.from(text).slice(0, cpOffset).join("").length;
}

function cell(tag, cls, text) {
  const c = document.createElement(tag);
  if (cls) { c.className = cls; }
  c.textContent = text;
  return c;
}

function renderText(text, spans, active) {
  textEl.textContent = "";
  const cuts = new Set([0, text.length]);
  spans.forEach((s) => { cuts.add(s.start); cuts.add(s.end); });
  const pts = [...cuts].sort((a, b) => a - b);
  for (let i = 0; i + 1 < pts.length; i += 1) {
    const [a, b] = [pts[i], pts[i + 1]];
    const piece = text.slice(a, b);
    const hit = spans.filter((s) => s.start <= a && s.end >= b);
    if (!hit.length) {
      textEl.appendChild(document.createTextNode(piece));
      continue;
    }
    const m = document.createElement("mark");
    m.textContent = piece;
    m.dataset.terms = hit.map((s) => s.idx).join(" ");
    if (active !== null && hit.some((s) => s.idx === active)) { m.className = "on"; }
    textEl.appendChild(m);
  }
}

function render(text, result) {
  const terms = result.terms;
  const spans = terms.map((t, idx) => {
    const start = toUnits(text, t.offset);
    return { idx, start, end: start + t.quote.length };
  });
  tbody.textContent = "";
  terms.forEach((t, idx) => {
    const tr = document.createElement("tr");
    tr.tabIndex = 0;
    tr.dataset.field = t.field;
    tr.dataset.value = JSON.stringify(t.value);
    tr.appendChild(cell("td", "f", LABELS[t.field] || t.field));
    tr.appendChild(cell("td", "v", formatValue(t.field, t.value)));
    tr.appendChild(cell("td", "q", "“" + t.quote + "”"));
    const pick = () => {
      tbody.querySelectorAll("tr.on").forEach((r) => r.classList.remove("on"));
      tr.classList.add("on");
      renderText(text, spans, idx);
      const m = textEl.querySelector("mark.on");
      if (m) { m.scrollIntoView({ block: "nearest" }); }
    };
    tr.addEventListener("click", pick);
    tr.addEventListener("keydown", (e) => {
      if (e.key === "Enter" || e.key === " ") { e.preventDefault(); pick(); }
    });
    tbody.appendChild(tr);
  });
  $("tt-none").hidden = terms.length > 0;
  $("tt-table").parentElement.hidden = terms.length === 0;
  renderText(text, spans, null);
  out.hidden = false;
  out.setAttribute("data-count", String(terms.length));
}

async function getBytes(url) {
  const r = await fetch(url);
  if (!r.ok) { throw new Error(url + ": HTTP " + r.status); }
  return new Uint8Array(await r.arrayBuffer());
}

let vmPromise = null;

// One VM per page: booted on the first Analyze, reused by the next ones.
function boot() {
  if (vmPromise) { return vmPromise; }
  vmPromise = (async () => {
    say("Loading the kernel script…");
    const [{ createKernel, checkSupport }, bundle] = await Promise.all([
      import("../vendor/unkernel/web.mjs"),
      fetch("assets/terms-bundle.json").then((r) => r.json()),
    ]);
    const sup = await checkSupport();
    if (!sup.ok) { throw Object.assign(new Error("Missing: " + sup.problems.join("; ") + "."), { unsupported: true }); }

    say("Downloading Python…");
    let got = 0;
    const apkTree = {};
    await Promise.all(bundle.apks.map(async (name) => {
      apkTree[name] = await getBytes("vendor/apk/" + name);
      got += 1;
      bar.hidden = false;
      bar.max = bundle.apks.length;
      bar.value = got;
    }));
    const tree = {};
    for (const [path, text] of Object.entries(bundle.files)) {
      const parts = path.split("/");
      let dir = tree;
      parts.slice(0, -1).forEach((p) => { dir = dir[p] = dir[p] || {}; });
      dir[parts[parts.length - 1]] = text;
    }

    say("Booting Linux (downloading the kernel, 12 MB, and the Alpine image, 4 MB)…");
    bar.hidden = true;
    const vm = await createKernel({
      distro: new URL("../vendor/alpine/alpine.erofs", import.meta.url).href,
      memoryMiB: MEM_MIB,
      mounts: {
        [GUEST_DIR]: { fs: tree, readOnly: true },
        "/mnt/apk": { fs: apkTree, readOnly: true },
      },
    });
    say("Installing Python from the bundled packages…");
    const inst = await vm.exec(
      "sh",
      ["-c", "apk add --allow-untrusted --no-network --no-progress /mnt/apk/*.apk >/dev/null 2>&1"],
      { user: "root" },
    );
    if (inst.exitCode !== 0) { throw new Error("package install failed"); }
    return vm;
  })();
  vmPromise.catch(() => { vmPromise = null; });
  return vmPromise;
}

async function analyze(text) {
  const vm = await boot();
  const res = await vm.exec("python3", ["-m", "tender_terms_cli"], {
    cwd: GUEST_DIR,
    env: { PYTHONDONTWRITEBYTECODE: "1", PYTHONIOENCODING: "utf-8" },
    input: new TextEncoder().encode(text),
  });
  if (res.exitCode !== 0) { throw new Error("analysis failed: " + res.stderr); }
  return JSON.parse(res.stdout);
}

function showStatic() {
  const example = $("ex-1").textContent;
  input.value = example;
  render(example, JSON.parse($("tt-static").textContent));
}

function unsupported(why) {
  $("tt-why").textContent = why;
  $("tt-nosupport").hidden = false;
  showStatic();
  say("");
}

let runs = 0;
async function onRun() {
  const text = input.value;
  if (!text.trim()) { say("Paste a text or pick an example first."); return; }
  runBtn.disabled = true;
  const t0 = performance.now();
  try {
    const result = await analyze(text);
    render(text, result);
    const ms = Math.round(performance.now() - t0);
    runs += 1;
    const root = document.documentElement;
    root.setAttribute(runs === 1 ? "data-terms-first-ms" : "data-terms-next-ms", String(ms));
    say("Done in " + (ms / 1000).toFixed(1) + " s" + (runs === 1 ? " (including the VM start)." : "."));
  } catch (err) {
    if (err && err.unsupported) {
      unsupported(err.message);
    } else {
      say("Could not analyze: " + (err && err.message ? err.message : String(err)));
    }
  } finally {
    bar.hidden = true;
    runBtn.disabled = false;
  }
}

document.querySelectorAll("[data-example]").forEach((b) => {
  b.addEventListener("click", () => {
    input.value = $(b.dataset.example).textContent;
    document.querySelectorAll("[data-example]").forEach((o) => o.setAttribute("aria-pressed", String(o === b)));
    out.hidden = true;
    say("");
  });
});

if (!jspiPresent()) {
  runBtn.disabled = true;
  unsupported("It lacks WebAssembly JSPI (promising), which the kernel needs.");
} else {
  runBtn.addEventListener("click", onRun);
}
