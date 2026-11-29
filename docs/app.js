/* kitab: outline -> chapters -> real EPUB 3, entirely in the browser.
   The writer here is a template engine (labelled); the model path lives in src/llm.py. */

const $ = (s) => document.querySelector(s);
const JOBS = [
  ["Why this matters now", "name the pain, who feels it, and what changes if it is solved"],
  ["The landscape", "what exists today, what it costs, where it breaks"],
  ["The core idea", "the one mechanism the rest of the book rests on"],
  ["How it works in practice", "a worked example from first step to result"],
  ["The hard parts", "the three things that actually go wrong, and the trade-offs"],
  ["Tools and setup", "what to install, configure, and check before starting"],
  ["Measuring success", "the numbers that tell you it worked, and the ones that lie"],
  ["Common mistakes", "patterns that look right and fail, with the fix"],
  ["A 30-day plan", "week by week, with a deliverable per week"],
  ["Where this goes next", "what changes in a year, and what to learn to stay ahead"],
];
const state = { outline: null, chapters: [], page: 0 };
const cap = (s) => s.charAt(0).toUpperCase() + s.slice(1);
const escapeHTML = (s) => s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");

const vals = () => ({
  topic: $("#topic").value.trim(),
  audience: $("#audience").value.trim() || "practitioners",
  chapters: +$("#chapters").value,
  words: +$("#words").value,
  tone: $("#tone").value,
});

function buildOutline() {
  const v = vals();
  if (v.topic.length < 3) { $("#stats").textContent = "Give the book a topic first."; return null; }
  const list = JOBS.slice(0, v.chapters).map(([title, job], i) => ({
    number: i + 1, title, job, words: v.words,
    beats: [
      ...(i === 0 ? [`state who this book is for: ${v.audience}`] : []),
      `open with a concrete situation involving ${v.topic.toLowerCase()}`,
      `explain ${job}`,
      "give one worked example the reader can copy",
      "close with what the reader should do next",
    ],
  }));
  state.outline = { ...v, chapters: list, total_words: list.length * v.words };
  state.chapters = [];
  state.page = 0;
  $("#write").disabled = false;
  $("#download").disabled = true;
  $("#pill").textContent = `${list.length} chapters`;
  $("#stats").textContent = `${list.length} chapters · ${(list.length * v.words).toLocaleString()} words planned · voice: ${v.tone}`;
  $("#outline").innerHTML = list.map((c) => `
    <li><span class="n">${String(c.number).padStart(2, "0")}</span>
      <span><span class="t">${c.title}</span><span class="j">${c.job}</span></span>
      <span class="w">${c.words} w</span></li>`).join("");
  $("#page-view").innerHTML = `<div class="page-empty">Outline ready. Write the chapters.</div>`;
  $("#pager").hidden = true;
  return state.outline;
}

function writeParagraphs(ch, v) {
  const t = v.topic.toLowerCase();
  const a = v.audience;
  const openers = {
    1: `If you are ${a}, the first thing that breaks is not the idea, it is the bill. ${cap(t)} looks small on a slide and expensive in the second month, and the gap between those two numbers is where most projects stop.`,
    2: `The options for ${t} today fall into three groups, and each one is honest about a different cost: the managed route, the self-hosted route, and the do-less route.`,
    3: `The core mechanism behind ${t} is a trade: you spend engineering time to buy back a resource you were renting. Everything else in this book is a consequence of that trade.`,
    4: `Start with one real input, not a benchmark. Take the smallest case a user would actually notice, run it end to end, and write down the four numbers that matter before you optimise anything.`,
    5: `Three things go wrong with ${t}, and they go wrong in this order: the measurement lies, the cache is cold when it matters, and the fallback path was never tested.`,
    6: `Before you write code, get the environment boring. Pin versions, keep one command that reproduces the whole run, and make the failure loud enough that you never debug silence.`,
    7: `The number that matters is not throughput in isolation, it is throughput at the latency your users tolerate. Report both, or you will optimise the wrong axis for a month.`,
    8: `These are the patterns that look correct in review and fail in production, with the smallest change that fixes each one.`,
    9: `A thirty-day plan, one deliverable a week, each one something you can show rather than describe.`,
    10: `What changes in the next year, and what to learn now so the change costs you a weekend instead of a rewrite.`,
  };
  const p1 = openers[ch.number] || `${cap(t)}: ${ch.job}.`;
  const p2 = `For ${a}, the useful test is concrete: take ${t}, strip it to the part that produces a result, and measure that part on the hardware you actually have. Numbers from someone else's cluster do not transfer, and a benchmark you cannot rerun is a story.`;
  const p3 = `The worked example is deliberately small. One input, one run, one set of numbers written down before and after the change. If the second set is not better, you learned something for the price of an afternoon.`;
  const p4 = `What to do next: pick the smallest case, write the four numbers down, and only then decide whether ${t} needs the expensive version. Most teams skip this step and pay for it twice.`;
  return [p1, p2, p3, p4];
}

function writeChapters() {
  if (!state.outline) return;
  const v = state.outline;
  state.chapters = v.chapters.map((ch) => ({ title: ch.title, paragraphs: writeParagraphs(ch, v) }));
  state.page = 0;
  $("#download").disabled = false;
  $("#pager").hidden = false;
  $("#pill").textContent = "written";
  const words = state.chapters.reduce((n, c) => n + c.paragraphs.join(" ").split(/\s+/).length, 0);
  $("#stats").textContent = `${state.chapters.length} chapters written · ${words.toLocaleString()} words · template writer (demo)`;
  renderPage();
}

function renderPage() {
  const v = state.outline;
  const total = state.chapters.length + 1;
  $("#page").textContent = `${state.page + 1} / ${total}`;
  if (state.page === 0) {
    $("#page-view").innerHTML = `<div class="kicker">title</div><h3>${escapeHTML(v.topic)}</h3>
      <p class="first">For ${escapeHTML(v.audience)}.</p>
      <p>${state.chapters.length} chapters · ${v.total_words.toLocaleString()} words planned · ${v.tone} voice.</p>
      <p>Built with kitab: the outline fixes a job for every chapter, the writer fills it, the exporter produces a real EPUB 3.</p>`;
    return;
  }
  const ch = state.chapters[state.page - 1];
  $("#page-view").innerHTML = `<div class="kicker">chapter ${state.page}</div><h3>${escapeHTML(ch.title)}</h3>` +
    ch.paragraphs.map((p, i) => `<p class="${i === 0 ? "first" : ""}">${escapeHTML(p)}</p>`).join("");
}

const CRC_TABLE = (() => {
  const t = new Uint32Array(256);
  for (let n = 0; n < 256; n++) {
    let c = n;
    for (let k = 0; k < 8; k++) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1;
    t[n] = c >>> 0;
  }
  return t;
})();
function crc32(bytes) {
  let c = 0xffffffff;
  for (let i = 0; i < bytes.length; i++) c = CRC_TABLE[(c ^ bytes[i]) & 0xff] ^ (c >>> 8);
  return (c ^ 0xffffffff) >>> 0;
}
function zip(files) {
  const enc = new TextEncoder();
  const chunks = [];
  const central = [];
  let offset = 0;
  const now = new Date();
  const time = ((now.getHours() << 11) | (now.getMinutes() << 5) | (now.getSeconds() >> 1)) & 0xffff;
  const date = (((now.getFullYear() - 1980) << 9) | ((now.getMonth() + 1) << 5) | now.getDate()) & 0xffff;

  for (const f of files) {
    const name = enc.encode(f.name);
    const data = typeof f.content === "string" ? enc.encode(f.content) : f.content;
    const crc = crc32(data);
    const local = new DataView(new ArrayBuffer(30));
    local.setUint32(0, 0x04034b50, true);
    local.setUint16(4, 20, true);
    local.setUint16(6, 0, true);
    local.setUint16(8, 0, true);
    local.setUint16(10, time, true);
    local.setUint16(12, date, true);
    local.setUint32(14, crc, true);
    local.setUint32(18, data.length, true);
    local.setUint32(22, data.length, true);
    local.setUint16(26, name.length, true);
    local.setUint16(28, 0, true);
    chunks.push(new Uint8Array(local.buffer), name, data);

    const cd = new DataView(new ArrayBuffer(46));
    cd.setUint32(0, 0x02014b50, true);
    cd.setUint16(4, 20, true);
    cd.setUint16(6, 20, true);
    cd.setUint16(8, 0, true);
    cd.setUint16(10, 0, true);
    cd.setUint16(12, time, true);
    cd.setUint16(14, date, true);
    cd.setUint32(16, crc, true);
    cd.setUint32(20, data.length, true);
    cd.setUint32(24, data.length, true);
    cd.setUint16(28, name.length, true);
    cd.setUint32(42, offset, true);
    central.push(new Uint8Array(cd.buffer), name);
    offset += 30 + name.length + data.length;
  }
  const cdSize = central.reduce((n, c) => n + c.length, 0);
  const end = new DataView(new ArrayBuffer(22));
  end.setUint32(0, 0x06054b50, true);
  end.setUint16(8, files.length, true);
  end.setUint16(10, files.length, true);
  end.setUint32(12, cdSize, true);
  end.setUint32(16, offset, true);
  return new Blob([...chunks, ...central, new Uint8Array(end.buffer)], { type: "application/epub+zip" });
}

function epubFiles() {
  const v = state.outline;
  const CSS = "body{font-family:Georgia,serif;line-height:1.6;margin:6% 8%}h1{font-size:1.5em;line-height:1.2;margin:0 0 1.2em}p{text-indent:1.2em;margin:0 0 .7em}p.first{text-indent:0}nav ol{list-style:none;padding-left:0}";
  const xhtml = (title, body) => `<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE html>
<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" lang="en">
<head><meta charset="utf-8"/><title>${escapeHTML(title)}</title><link rel="stylesheet" type="text/css" href="style.css"/></head>
<body>
${body}
</body></html>`;

  const files = [
    { name: "mimetype", content: "application/epub+zip" },
    { name: "META-INF/container.xml", content: `<?xml version="1.0" encoding="UTF-8"?>
<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container">
  <rootfiles><rootfile full-path="OEBPS/content.opf" media-type="application/oebps-package+xml"/></rootfiles>
</container>` },
    { name: "OEBPS/style.css", content: CSS },
    { name: "OEBPS/title.xhtml", content: xhtml(v.topic, `<h1>${escapeHTML(v.topic)}</h1><p class="first">For ${escapeHTML(v.audience)}.</p>`) },
  ];
  const nav = [];
  state.chapters.forEach((ch, i) => {
    const n = String(i + 1).padStart(2, "0");
    files.push({ name: `OEBPS/ch${n}.xhtml`, content: xhtml(ch.title,
      `<h1>${escapeHTML(ch.title)}</h1>` + ch.paragraphs.map((p, j) =>
        `<p${j === 0 ? ' class="first"' : ""}>${escapeHTML(p)}</p>`).join("\n")) });
    nav.push(`      <li><a href="ch${n}.xhtml">${escapeHTML(ch.title)}</a></li>`);
  });
  files.push({ name: "OEBPS/nav.xhtml", content: xhtml("Contents",
    `<nav epub:type="toc" id="toc"><h1>Contents</h1><ol>\n${nav.join("\n")}\n</ol></nav>`) });

  const manifest = ['    <item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/>',
    '    <item id="css" href="style.css" media-type="text/css"/>',
    '    <item id="title" href="title.xhtml" media-type="application/xhtml+xml"/>'];
  const spine = ['    <itemref idref="title"/>'];
  state.chapters.forEach((_, i) => {
    const n = String(i + 1).padStart(2, "0");
    manifest.push(`    <item id="ch${n}" href="ch${n}.xhtml" media-type="application/xhtml+xml"/>`);
    spine.push(`    <itemref idref="ch${n}"/>`);
  });
  files.push({ name: "OEBPS/content.opf", content: `<?xml version="1.0" encoding="UTF-8"?>
<package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="bookid">
  <metadata xmlns:dc="http://purl.org/dc/elements/1.1/">
    <dc:identifier id="bookid">urn:uuid:kitab-${crc32(new TextEncoder().encode(v.topic))}</dc:identifier>
    <dc:title>${escapeHTML(v.topic)}</dc:title>
    <dc:language>en</dc:language>
    <dc:creator>kitab</dc:creator>
    <meta property="dcterms:modified">2026-01-01T00:00:00Z</meta>
  </metadata>
  <manifest>
${manifest.join("\n")}
  </manifest>
  <spine>
${spine.join("\n")}
  </spine>
</package>` });
  return files;
}

$("#chapters").oninput = (e) => ($("#cval").textContent = e.target.value);
$("#words").oninput = (e) => ($("#wval").textContent = e.target.value);
$("#make").onclick = buildOutline;
$("#write").onclick = writeChapters;
$("#prev").onclick = () => { if (state.page > 0) { state.page--; renderPage(); } };
$("#next").onclick = () => { if (state.page < state.chapters.length) { state.page++; renderPage(); } };
$("#download").onclick = () => {
  if (!state.chapters.length) return;
  const blob = zip(epubFiles());
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = state.outline.topic.toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "").slice(0, 60) + ".epub";
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 2000);
  $("#stats").textContent = `EPUB downloaded · ${state.chapters.length} chapters · ${(blob.size / 1024).toFixed(0)} KB`;
};

buildOutline();
if (new URLSearchParams(location.search).get("write") === "1") { writeChapters(); state.page = 1; renderPage(); }
