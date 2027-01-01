// The page: photographs in, a list of things to fix out. The rules are in ../poori (Python, run inside the browser).
const CDN = "https://cdn.jsdelivr.net/npm/";
const FILES = ["__init__.py", "pages.py", "check.py", "words.py", "app.py", "rules.json"];
const $ = (s) => document.querySelector(s);
const TEXT = {
  demo: ["यह शुरुआती नमूना है। अभी सिर्फ़ बनावटी फ़ाइलों पर जाँचा गया है। असली मरीज़ के पेपर अभी न डालें।", "This is an early demo, tested on made-up files only. Please don't use real patients' papers yet."],
  lead: ["क्लेम भेजने से पहले फ़ाइल के पेपर की फोटो डालिए। क्या छूटा है और क्या मेल नहीं खाता, यहाँ दिखेगा।", "Before you send the claim, add photos of the papers in the file. You will see what is missing and what does not match."],
  which: ["इलाज", "Treatment"], claim: ["छुट्टी के बाद क्लेम", "Claim after discharge"], preauth: ["भर्ती की मंज़ूरी (प्री-ऑथ)", "Approval at admission (pre-auth)"],
  needs: ["इस फ़ाइल में ये पेपर चाहिए:", "This file needs:"], add: ["पेपर की फोटो जोड़िए", "Add photos of the papers"],
  printed: ["सारे पेपर एक साथ चुनिए। छपा हुआ लिखा पढ़ा जाता है, हाथ की लिखावट आपको खुद देखनी होगी।", "Choose all the papers together. Printed text is read. Handwriting is left for you to check."],
  source: ["सूची हिमाचल और केरल के सरकारी नियमों से है। अपने राज्य की सूची से मिला लीजिए।", "This list comes from Himachal Pradesh and Kerala government rules. Compare it with your own state's list."],
  samples: ["या बनावटी फ़ाइल पर देखिए", "Or try a made-up file"], s_gaps: ["बुखार की फ़ाइल", "Fever file"], s_gaps2: ["इसमें गलतियाँ हैं", "Has mistakes in it"],
  s_full: ["बवासीर के ऑपरेशन की फ़ाइल", "Piles surgery file"], s_full2: ["इसमें सब पेपर हैं", "Has every paper"],
  loading: ["तैयार हो रहा है। पहली बार थोड़ा समय लगता है।", "Getting ready. The first time takes a little longer."], reading: ["पेज पढ़ा जा रहा है:", "Reading page"],
  fail: ["कुछ लोड नहीं हुआ। इंटरनेट देखकर पेज दोबारा खोलिए।", "Something did not load. Check the internet and open the page again."],
  badphoto: ["यह फोटो नहीं खुली। JPG या PNG फोटो चुनिए। फोटो नंबर", "This photo could not be opened. Please choose a JPG or PNG. Photo number"],
  caution: ["यह क्लेम पास होने की गारंटी नहीं है। हस्ताक्षर और मुहर खुद देख लीजिए।", "This does not promise that the claim will be accepted. Check signatures and stamps yourself."],
  t_fix: ["ठीक कीजिए", "To fix"], t_look: ["खुद देखिए", "Please look"], t_ok: ["जो ठीक मिला", "Found in order"], papers: ["आपके पेपर", "Your papers"], page: ["पेज", "Page"],
  rule: ["नियम", "Rule"], unknown: ["पता नहीं चला", "Not recognised"], print: ["सूची छापिए", "Print the list"], again: ["नई फ़ाइल", "New file"], close: ["बंद कीजिए", "Close"],
  private: ["फोटो इसी कंप्यूटर या फोन पर पढ़ी जाती हैं, कहीं भेजी नहीं जातीं।", "The photos are read on this computer or phone. They are not sent anywhere."],
};
let lang = "hi", stage = "claim", code = "MG001A", py = null, worker = null, pictures = [], ready = null;
const t = (k) => TEXT[k][lang === "hi" ? 0 : 1];
const el = (tag, cls, text) => { const e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; };
const status = (s) => { $("#status").hidden = !s; $("#status").textContent = s; };

async function python() {
  const { loadPyodide } = await import(CDN + "pyodide@314.0.8/pyodide.mjs");
  const p = await loadPyodide({ indexURL: CDN + "pyodide@314.0.8/" });
  p.FS.mkdir("poori");
  for (const f of FILES) {
    const r = await fetch("../poori/" + f);
    if (!r.ok) throw new Error(f + " did not load");
    p.FS.writeFile("poori/" + f, await r.text());
  }
  py = p.pyimport("poori.app");
}
function start() {
  ready ??= Promise.all([python(), import(CDN + "tesseract.js@7.0.0/dist/tesseract.esm.min.js").then(async (m) => { worker = await m.default.createWorker("eng"); })])
    .catch((e) => { ready = null; throw e; });
  return ready;
}

function draw(source, w, h) {
  const c = el("canvas"); c.width = w; c.height = h;
  c.getContext("2d", { willReadFrequently: true }).drawImage(source, 0, 0, w, h);
  return c;
}
// Same idea as even_light() in poori/photo.py: take the shadow out, make the letters a little larger.
function evenLight(c) {
  const w = c.width, h = c.height, step = 10, sw = Math.ceil(w / step), sh = Math.ceil(h / step);
  const img = c.getContext("2d").getImageData(0, 0, w, h), d = img.data, grey = new Float32Array(w * h), small = new Float32Array(sw * sh), n = new Uint16Array(sw * sh);
  for (let i = 0; i < w * h; i++) {
    grey[i] = 0.299 * d[4 * i] + 0.587 * d[4 * i + 1] + 0.114 * d[4 * i + 2];
    const s = Math.floor(Math.floor(i / w) / step) * sw + Math.floor((i % w) / step); small[s] += grey[i]; n[s]++;
  }
  small.forEach((v, i) => { small[i] = v / n[i]; });
  const area = (src, r, f) => src.map((_, i) => {
    const x = i % sw, y = Math.floor(i / sw), seen = [];
    for (let b = Math.max(0, y - r); b <= Math.min(sh - 1, y + r); b++) for (let a = Math.max(0, x - r); a <= Math.min(sw - 1, x + r); a++) seen.push(src[b * sw + a]);
    return f(seen);
  });
  const paper = area(area(small, 2, (v) => Math.max(...v)), 4, (v) => v.reduce((a, b) => a + b) / v.length);
  for (let i = 0; i < w * h; i++) {
    const s = Math.floor(Math.floor(i / w) / step) * sw + Math.floor((i % w) / step);
    d[4 * i] = d[4 * i + 1] = d[4 * i + 2] = Math.max(0, Math.min(255, grey[i] - paper[s] + 245));
  }
  const flat = el("canvas"); flat.width = w; flat.height = h; flat.getContext("2d").putImageData(img, 0, 0);
  return draw(flat, Math.round(w * 1.3), Math.round(h * 1.3));
}
async function words(canvas, mode) {
  await worker.setParameters({ tessedit_pageseg_mode: String(mode) });
  const { data } = await worker.recognize(canvas, {}, { blocks: true });
  return (data.blocks ?? []).flatMap((b) => b.paragraphs.flatMap((p) => p.lines))
    .map((l) => l.words.filter((w) => w.text.trim()).map((w) => ({ text: w.text, conf: w.confidence, top: w.bbox.y0 })))
    .filter((l) => l.length).sort((a, b) => Math.min(...a.map((w) => w.top)) - Math.min(...b.map((w) => w.top)));
}

async function run(blobs) {
  $("#start").hidden = true; $("#result").hidden = true; status(t("loading"));
  try {
    pictures.forEach((p) => URL.revokeObjectURL(p));
    pictures = blobs.map((b) => URL.createObjectURL(b));
    await start();
    const pages = [];
    for (const [i, b] of blobs.entries()) {
      status(`${t("reading")} ${i + 1} / ${blobs.length}`);
      let bmp;
      try { bmp = await createImageBitmap(b); } catch { status(`${t("badphoto")} ${i + 1}`); $("#start").hidden = false; return; }
      const w = Math.min(1500, Math.max(1100, bmp.width));
      const c = draw(bmp, w, Math.round(bmp.height * w / bmp.width));
      pages.push([await words(evenLight(c), 6), await words(c, 4)]);
    }
    status("");
    results(JSON.parse(py.run(JSON.stringify(pages), code, stage, lang)));
  } catch (e) { console.error(e); status(t("fail")); $("#start").hidden = false; }
}

function thumb(n) {
  const b = el("button"), i = el("img");
  i.src = pictures[n - 1]; i.alt = `${t("page")} ${n}`; b.append(i);
  b.onclick = () => { $("#big img").src = i.src; $("#big img").alt = i.alt; $("#big").showModal(); };
  return b;
}
function results({ rows, pages }) {
  const of = (s) => rows.filter((r) => r.state === s), fix = of("fix"), look = of("look"), ok = of("ok");
  $("#sum").textContent = lang === "hi"
    ? (fix.length ? `${fix.length} ${fix.length === 1 ? "चीज़ ठीक करनी है" : "चीज़ें ठीक करनी हैं"}` : "ठीक करने लायक कुछ नहीं मिला") + (look.length ? `, ${look.length} ${look.length === 1 ? "चीज़ खुद देखनी है" : "चीज़ें खुद देखनी हैं"}` : "")
    : (fix.length ? `${fix.length} ${fix.length === 1 ? "thing" : "things"} to fix` : "Nothing found to fix") + (look.length ? `, ${look.length} to look at yourself` : "");
  for (const [id, list] of [["fix", fix], ["look", look]]) {
    $("#" + id).replaceChildren(...(list.length ? [el("p", "group", t("t_" + id))] : []), ...list.map((r) => {
      const box = el("div", "item " + id), text = el("div"), th = el("div", "thumbs");
      text.append(el("p", "", r.text)); if (r.rule) text.append(el("small", "", `${t("rule")}: ${r.rule}`));
      th.append(...[...new Set(r.pages)].slice(0, 2).map(thumb)); box.append(text, th); return box;
    }));
  }
  $("#ok").hidden = !ok.length; $("#ok summary").textContent = `${t("t_ok")} (${ok.length})`;
  $("#ok ul").replaceChildren(...ok.map((r) => el("li", "", r.text)));
  $("#papers").replaceChildren(...pages.map((p) => {
    const b = thumb(p.number); if (!p.name || !p.clear) b.className = "odd";
    b.append(el("span", "", `${p.number}. ${p.name ?? t("unknown")}`)); return b;
  }));
  $("#result").hidden = false; $("#start").hidden = true; scrollTo(0, 0);
}

let rules = null;
async function form() {
  rules ??= await (await fetch("../poori/rules.json")).json();
  $("#package").replaceChildren(...Object.entries(rules.packages).map(([c, p]) => { const o = el("option", "", `${p.name[lang]} (${c})`); o.value = c; return o; }));
  $("#package").value = code;
  const DOCS = await (await fetch("papers.json")).json();
  $("#needs").replaceChildren(...rules.packages[code][stage].map(([d]) => el("li", "", DOCS[d][lang === "hi" ? 0 : 1])));
}
function texts() {
  document.documentElement.lang = lang;
  document.querySelectorAll("[data-t]").forEach((e) => { e.textContent = t(e.dataset.t); });
  document.querySelectorAll("[data-lang]").forEach((b) => b.setAttribute("aria-pressed", b.dataset.lang === lang));
  document.querySelectorAll("[data-stage]").forEach((b) => b.setAttribute("aria-pressed", b.dataset.stage === stage));
  form();
}
document.querySelectorAll("[data-lang]").forEach((b) => { b.onclick = () => { lang = b.dataset.lang; texts(); if (!$("#result").hidden) results(JSON.parse(py.show(lang))); }; });
document.querySelectorAll("[data-stage]").forEach((b) => { b.onclick = () => { stage = b.dataset.stage; texts(); }; });
$("#package").onchange = (e) => { code = e.target.value; form(); start().catch(() => {}); };
$("#photos").onchange = (e) => { const f = [...e.target.files]; e.target.value = ""; if (f.length) run(f); };
const SAMPLES = { gaps: ["MG001A", 4], full: ["SG032A", 4] };
document.querySelectorAll("[data-sample]").forEach((b) => { b.onclick = async () => {
  const [c, n] = SAMPLES[b.dataset.sample]; code = c; stage = "claim"; texts();
  run(await Promise.all([...Array(n).keys()].map(async (i) => (await fetch(`samples/${b.dataset.sample}${i + 1}.jpg`)).blob())));
}; });
$("#print").onclick = () => print();
$("#again").onclick = () => { $("#result").hidden = true; $("#start").hidden = false; scrollTo(0, 0); };
$("#big button").onclick = () => $("#big").close();
texts();
