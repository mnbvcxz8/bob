#!/usr/bin/env node
// Builds api/src/corpus.js from the project pages, so the /ask Worker answers
// from what the site actually says. Re-run after editing any project page:
//   node scripts/build-ask-corpus.mjs
import { readFileSync, writeFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import path from "node:path";

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");

// Order and numbers must match the work index on index.html (data-slot + 1).
const PROJECTS = [
  ["01", "ERP/CRM Agent", "crm-agent.html"],
  ["02", "Product Design Studio", "product-design-studio.html"],
  ["03", "PixelForge/Artifex", "pixelforge-artifax.html"],
  ["04", "Sublay", "sublay.html"],
  ["05", "Waycraft", "waycraft.html"],
  ["06", "Gistory", "gistory.html"],
  ["07", "ForecastRU", "forecastru.html"],
  ["08", "Shelr", "shelr.html"],
  ["09", "DEjob", "dejob.html"],
  ["10", "Foresee / 境见", "foresee.html"],
  ["11", "Notisa", "notisa.html"],
  ["12", "Guru", "guru.html"],
  ["13", "一念 / One Thought", "yinian.html"],
  ["14", "3rdmind", "3rdmind.html"],
  ["15", "Vehicle Backbone", "vehicle-backbone.html"],
  ["16", "Robotics Control Center", "robotics-control-center.html"],
];

const ENTITIES = { amp: "&", lt: "<", gt: ">", quot: '"', apos: "'", nbsp: " ", mdash: "—", ndash: "–", hellip: "…", middot: "·", rarr: "→", larr: "←" };

// Project pages ship stale template text in their static HTML; the real copy
// lives in the page's `const I18N = { en: {...}, zh: {...} }` and is swapped in
// by key at runtime. Do the same swap here so the corpus matches what a visitor reads.
function readI18n(html) {
  const start = html.search(/const\s+I18N\s*=\s*\{/);
  if (start < 0) return null;
  let i = html.indexOf("{", start), depth = 0, quote = null;
  for (let j = i; j < html.length; j++) {
    const c = html[j];
    if (quote) { if (c === "\\") j++; else if (c === quote) quote = null; continue; }
    if (c === '"' || c === "'" || c === "`") quote = c;
    else if (c === "{") depth++;
    else if (c === "}" && --depth === 0) {
      try { return new Function(`return (${html.slice(i, j + 1)})`)(); } catch { return null; }
    }
  }
  return null;
}

function applyI18n(html, dict) {
  if (!dict) return html;
  // Innermost-first is not needed: i18n targets are leaf-ish (h1/h2/p/div.v),
  // so a lazy match to the same closing tag name is enough.
  return html.replace(/<(\w+)([^>]*?)\sdata-i18n(-html)?="([^"]+)"([^>]*)>([\s\S]*?)<\/\1>/g,
    (m, tag, a, isHtml, key, b, inner) => {
      const v = dict[key];
      if (typeof v !== "string") return m;
      const body = isHtml ? v : v.replace(/&/g, "&amp;").replace(/</g, "&lt;");
      return `<${tag}${a}${b}>${body}</${tag}>`;
    });
}

function pageText(html) {
  return html
    .replace(/<head[\s\S]*?<\/head>/i, " ")
    .replace(/<(script|style|svg|noscript|nav|video)[^>]*>[\s\S]*?<\/\1>/gi, " ")
    .replace(/<\/(h1|h2|h3|p|li|div|section|header|footer|figcaption)>/gi, "\n")
    .replace(/<br\s*\/?>/gi, "\n")
    .replace(/<[^>]+>/g, " ")
    .replace(/&(#x?[0-9a-f]+|\w+);/gi, (m, e) =>
      e[0] === "#" ? String.fromCodePoint(parseInt(e.slice(1).replace(/^x/i, ""), e[1].toLowerCase() === "x" ? 16 : 10)) : ENTITIES[e] ?? m)
    .split("\n")
    .map((line) => line.replace(/\s+/g, " ").trim())
    .filter(Boolean)
    .join("\n");
}

// The About section of the homepage, for questions about Bob himself.
const index = readFileSync(path.join(root, "index.html"), "utf8");
const aboutSection = pageText(index.match(/<section class="about[\s\S]*?<\/section>/)?.[0] ?? "");
// The lede above the work index: the AI explorations beyond his main job.
const workLede = pageText(index.match(/<p class="work-lede[\s\S]*?<\/p>/)?.[0] ?? "");
// The full three-part career lives in the chat's Career answer (index.html,
// INTENTS id "career"); the About section shows only its headings.
const careerParts = (() => {
  const m = index.match(/\{ id: "career",[\s\S]*?\n\s*en: ("(?:[^"\\]|\\.)*")/);
  return m ? JSON.parse(m[1]).replace(/[«»*]/g, "") : "";
})();
if (!careerParts) throw new Error("career answer not found in index.html");
const about = [aboutSection, workLede, careerParts].filter(Boolean).join("\n");

// Status as the work index shows it (Live / Pilot / Prototype / Private beta), so
// "which are live" is answered from the same labels a visitor sees.
const STATUS = {};
for (const m of index.matchAll(/<li class="work-row" data-slot="(\d+)"[\s\S]*?<span class="st [a-z]+"[^>]*>([^<]+)<\/span>/g)) {
  STATUS[String(Number(m[1]) + 1).padStart(2, "0")] = m[2].trim();
}

const blocks = PROJECTS.map(([num, title, file]) => {
  const html = readFileSync(path.join(root, file), "utf8");
  const dict = readI18n(html)?.en;
  if (!dict) console.warn(`! ${file}: no I18N.en found, using static HTML`);
  const text = pageText(applyI18n(html, dict));
  return `<entry number="${num}" title="${title}" status="${STATUS[num] || "unknown"}" url="./${file}">\n${text}\n</entry>`;
});

// Career history, extracted once from cv/Bob_Wang_Resume_EN.pdf (phone left out).
// Re-extract when the CV changes.
const career = readFileSync(path.join(root, "scripts/ask-career.txt"), "utf8").trim()
  // Per-employer detail from an earlier, longer CV (BW_CNi.docx), phone left out.
  + "\n\n" + readFileSync(path.join(root, "scripts/ask-career-detail.txt"), "utf8").trim();

// Bob's own LinkedIn posts and articles, curated from linkedin.com/in/imbob, so
// visitors who cannot reach LinkedIn still get the substance. Re-curate when he posts.
const linkedin = readFileSync(path.join(root, "scripts/ask-linkedin.txt"), "utf8").trim();

const liveList = PROJECTS.filter(([num]) => STATUS[num] === "Live").map(([num, title]) => `[${num}] ${title}`);
const corpus = `<about_bob>\n${about}\n</about_bob>\n\n<career>\n${career}\n</career>\n\n<work_index>\nStatus labels as the work index shows them. Live now (${liveList.length}): ${liveList.join(", ")}.\n\n${blocks.join("\n\n")}\n</work_index>\n\n<linkedin>\n${linkedin}\n</linkedin>`;

const out = path.join(root, "api/src/corpus.js");
writeFileSync(out, `// Generated by scripts/build-ask-corpus.mjs. Do not edit by hand.\nexport const ENTRY_COUNT = ${PROJECTS.length};\nexport const CORPUS = ${JSON.stringify(corpus)};\n`);
console.log(`wrote ${path.relative(root, out)} · ${PROJECTS.length} entries · ${corpus.length} chars`);
