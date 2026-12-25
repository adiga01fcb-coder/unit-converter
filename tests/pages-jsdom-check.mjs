// Проверка страниц в jsdom: нет ошибок консоли, один h1, нет битых внутренних ссылок. Запуск: npm i jsdom && node tests/pages-jsdom-check.mjs
import { JSDOM, VirtualConsole } from "jsdom";
import fs from "fs";
const dir = new URL("../", import.meta.url).pathname;
const files = fs.readdirSync(dir).filter(f => f.endsWith(".html"));
const out = {};
let bad = 0;
for (const f of files) {
  const errs = [];
  const vc = new VirtualConsole();
  vc.on("error", m => errs.push(String(m)));
  vc.on("jsdomError", e => { if (!/Could not load (script|link)|googletagmanager|NetworkError|ECONNREFUSED|ENOTFOUND|getaddrinfo/.test(String(e.message))) errs.push("jsdomError: " + e.message); });
  const dom = await JSDOM.fromFile(dir + f, { runScripts: "dangerously", resources: "usable", url: "file://" + dir + f, virtualConsole: vc, pretendToBeVisual: true });
  await new Promise(r => dom.window.addEventListener("load", r));
  await new Promise(r => setTimeout(r, 600));
  const d = dom.window.document, w = dom.window;
  const o = { errs, h1: d.querySelectorAll("h1").length, bc: !!d.querySelector(".breadcrumbs"), related: d.querySelectorAll(".related li").length,
    canon: d.querySelector('link[rel=canonical]')?.href, ogimg: d.querySelector('meta[property="og:image"]')?.content, tw: !!d.querySelector('meta[name="twitter:card"]'),
    ld: [...d.querySelectorAll('script[type="application/ld+json"]')].map(s => JSON.parse(s.textContent)["@graph"].map(x => x["@type"]).join("+")).join("|") };
  // все внутренние ссылки ведут на существующие файлы/якоря
  const broken = [];
  d.querySelectorAll("a[href]").forEach(a => { const h = a.getAttribute("href"); if (/^(https?:|mailto:)/.test(h)) return; const [file, hash] = h.split("#"); const target = file || f; if (!fs.existsSync(dir + target)) broken.push(h); else if (hash) { const tdoc = target === f ? d : new JSDOM(fs.readFileSync(dir + target, "utf8")).window.document; if (!tdoc.getElementById(hash)) broken.push(h); } });
  o.broken = broken;
  if (f === "skolko-gramm-v-stakane.html") o.self = w.__cookSelfTest(), o.main = d.querySelector("[data-k-main]").textContent;
  if (f === "chasovye-poyasa-rossii.html") o.self = w.__tzSelfTest(), o.res = d.querySelector("[data-t-res]").textContent;
  if (f === "kalkulyator-nds.html") o.self = w.__vatSelfTest(), o.main = d.querySelector("[data-n-main]").textContent;
  if (f === "kalkulyator-vozrasta.html") o.self = w.__ageSelfTest(), o.main = d.querySelector("[data-v-main]").textContent;
  if (f === "perevod-temperatury.html") o.self = w.__tempSelfTest(), o.main = d.querySelector("[data-tc-main]").textContent;
  if (f === "perevod-dliny.html") o.self = w.__lenSelfTest(), o.main = d.querySelector("[data-ln-main]").textContent, o.h = d.querySelector("[data-h-main]").textContent;
  if (f === "perevod-vesa.html") o.self = w.__wtSelfTest(), o.main = d.querySelector("[data-wt-main]").textContent, o.s = d.querySelector("[data-s-main]").textContent;
  if (f === "kalkulyator-ipoteki.html") o.self = w.__mortSelfTest(), o.main = d.querySelector("[data-m-main]").textContent;
  if (f === "kalkulyator-kredita.html") o.self = w.__credSelfTest(), o.main = d.querySelector("[data-c-main]").textContent;
  if (f === "kalkulyator-ndfl.html") o.self = w.__ndflSelfTest(), o.main = d.querySelector("[data-f-main]").textContent;
  if (f === "kalkulyator-otpusknyh.html") o.self = w.__vacSelfTest(), o.main = d.querySelector("[data-o-main]").textContent, o.dates = d.querySelector("[data-o-dates]").textContent;
  if (f === "proizvodstvennyj-kalendar.html") o.self = w.__workSelfTest(), o.main = d.querySelector("[data-w-main]").textContent, o.add = d.querySelector("[data-w-add]").textContent;
  if (f === "kalkulyator-ploshchadi-i-obema.html") o.self = w.__areaSelfTest(), o.main = d.querySelector("[data-p-main]").textContent, o.vol = d.querySelector("[data-v-main]").textContent;
  if (f === "kalkulyator-oboev.html") o.self = w.__wallpaperSelfTest(), o.main = d.querySelector("[data-o-main]").textContent;
  if (f === "kalkulyator-kraski-i-plitki.html") o.self = w.__paintTileSelfTest(), o.main = d.querySelector("[data-k-main]").textContent, o.tiles = d.querySelector("[data-p-main]").textContent;
  if (f === "perevod-skorosti.html") o.self = w.__speedSelfTest(), o.main = d.querySelector("[data-sp-main]").textContent, o.pace = d.querySelector("[data-pc-main]").textContent;
  if (f === "perevod-davleniya.html") o.self = w.__pressureSelfTest(), o.main = d.querySelector("[data-pr-main]").textContent;
  if (f === "perevod-moshchnosti-i-energii.html") o.self = w.__powerSelfTest(), o.main = d.querySelector("[data-pw-main]").textContent, o.en = d.querySelector("[data-en-main]").textContent, o.ec = d.querySelector("[data-ec-main]").textContent;
  if (f === "perevod-dannyh-i-skorosti-interneta.html") o.self = w.__dataSelfTest(), o.main = d.querySelector("[data-dt-main]").textContent, o.sp = d.querySelector("[data-sp-main]").textContent, o.dl = d.querySelector("[data-dl-main]").textContent;
  if (f === "razmery-bumagi.html") o.self = w.__paperSelfTest(), o.main = d.querySelector("[data-pg-main]").textContent, o.px = d.querySelector("[data-px-main]").textContent, o.wt = d.querySelector("[data-wt-main]").textContent;
  if (f === "kalkulyator-ppi-ekrana.html") o.self = w.__ppiSelfTest(), o.main = d.querySelector("[data-ppi-main]").textContent, o.cmp = d.querySelector("[data-cmp-main]").textContent, o.rev = d.querySelector("[data-rev-main]").textContent;
  if (f === "kalkulyator-idealnogo-vesa-i-kalorij.html") o.self = w.__idealWeightSelfTest(), o.iw = d.querySelector("[data-iw-main]").textContent, o.cal = d.querySelector("[data-cal-main]").textContent;
  if (f === "kalkulyator-skidki-natsenki-i-marzhi.html") o.self = w.__discountMarginSelfTest(), o.d = d.querySelector("[data-d-main]").textContent, o.s = d.querySelector("[data-s-main]").textContent, o.m = d.querySelector("[data-m-main]").textContent, o.t = d.querySelector("[data-t-main]").textContent;
  if (f === "kalkulyator-vremeni.html") o.self = w.__timeCalcSelfTest(), o.add = d.querySelector("[data-add-main]").textContent, o.diff = d.querySelector("[data-diff-main]").textContent, o.mom = d.querySelector("[data-mom-main]").textContent, o.dec = d.querySelector("[data-dec-main]").textContent, o.hms = d.querySelector("[data-hms-main]").textContent;
  if (f === "index.html") o.gsv = d.querySelector('meta[name="google-site-verification"]')?.content;
  if (errs.length || broken.length || o.h1 !== 1) bad++;
  out[f] = o; dom.window.close();
}
console.log(JSON.stringify(out, null, 1));
console.log("PROBLEM FILES:", bad);
