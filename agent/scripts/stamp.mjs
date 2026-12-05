// Point index.html at the bundle just built, by content hash, so browsers
// never pair an old bundle (old tool schemas) with the current agent prompt.
import { readFileSync, writeFileSync } from "node:fs";
import { createHash } from "node:crypto";
const bundle = new URL("../../assets/ask-agent.js", import.meta.url);
const page = new URL("../../index.html", import.meta.url);
const v = createHash("sha256").update(readFileSync(bundle)).digest("hex").slice(0, 10);
const html = readFileSync(page, "utf8");
const next = html.replace(/import\("\.\/assets\/ask-agent\.js(\?v=[0-9a-f]+)?"\)/, `import("./assets/ask-agent.js?v=${v}")`);
if (next === html && !html.includes(`ask-agent.js?v=${v}`)) throw new Error("ask-agent import not found in index.html");
writeFileSync(page, next);
console.log(`index.html → ask-agent.js?v=${v}`);
