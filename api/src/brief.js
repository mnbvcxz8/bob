// /brief — a one-page brief on Bob for the role a visitor described.
// The tour already picked the stops; this turns them into a printable page a
// recruiter can forward. DeepSeek writes it (JSON mode); Claude, through the
// official SDK's structured outputs, takes over if DeepSeek fails or returns
// something that does not fit the schema.
import Anthropic from "@anthropic-ai/sdk";
import { betaZodOutputFormat } from "@anthropic-ai/sdk/helpers/beta/zod";
import { z } from "zod";
import { CORPUS } from "./corpus.js";
import { INSTRUCTIONS } from "./prompt.js";

const Brief = z.object({
  role: z.string().describe("The role or need as the visitor described it, in a few words"),
  headline: z.string().describe("One sentence: why Bob fits this role"),
  fit: z.array(z.object({
    point: z.string().describe("A short claim, at most 8 words"),
    evidence: z.string().describe("One sentence, at most 30 words: evidence from his record, with numbers only as the material states them"),
  })).describe("Exactly three"),
  projects: z.array(z.object({
    number: z.string().describe("Work index entry number, two digits, e.g. \"07\""),
    why: z.string().describe("One sentence, at most 25 words: why this project matters for this role"),
  })).describe("Two or three"),
  career: z.array(z.object({
    company: z.string(),
    role: z.string(),
    years: z.string(),
    line: z.string().describe("One line, at most 20 words: what he did there that matters for this role"),
  })).describe("Three or four roles, most relevant first"),
});

const RULES = `
<brief_task>
Write a one-page brief that helps a hiring manager decide whether to talk to Bob for the role or need the visitor described. It is read by someone who has never seen this site.
- Use only the material above. Numbers, employers, titles and dates exactly as the material states them; never invent or round up.
- Prefer evidence that matches the stated role. Name projects only by their work index entry number in "projects"; do not cite [NN] inside other fields.
- Plain, specific sentences. No superlatives, no "passionate", no "proven track record", no "not X but Y" or "X, not Y" contrasts.
- It must fit one A4 page: headline at most 30 words; fit.point at most 8 words; evidence at most 30; project why at most 25; career line at most 20. In Chinese, count about two characters per English word.
- Write every field in the requested language.
</brief_task>`;

const SYSTEM = `${INSTRUCTIONS}\n\n${CORPUS}\n${RULES}`;

// Entry titles, status and pages, read from the corpus so the page can link them.
const ENTRIES = Object.fromEntries([...CORPUS.matchAll(/<entry number="(\d{2})" title="([^"]+)" status="([^"]*)" url="([^"]+)">/g)]
  .map((m) => [m[1], { title: m[2], status: m[3], url: m[4].replace(/^\.\//, "") }]));

function buildRequest(body) {
  const lang = body?.lang === "zh" ? "zh" : "en";
  const ask = String(body?.request || "").slice(0, 400).trim();
  const stops = (Array.isArray(body?.stops) ? body.stops : []).slice(0, 4)
    .map((s) => `- ${s?.kind === "career" ? "career" : "project"} ${String(s?.ref || "").slice(0, 40)}: ${String(s?.why || "").slice(0, 160)}`).join("\n");
  const text = `The visitor said: "${ask}"\n${stops ? `Their tour stopped at:\n${stops}\n` : ""}Write the brief in ${lang === "zh" ? "Simplified Chinese" : "English"}.`;
  return { lang, ask, text };
}

// Models still slip [NN] citations into prose; the page shows plain text.
const plain = (v) => typeof v === "string" ? v.replace(/\s*\[\d{1,2}\]\s*/g, " ").replace(/\s{2,}/g, " ").trim() : v;
const strip = (o) => Array.isArray(o) ? o.map(strip) : o && typeof o === "object" ? Object.fromEntries(Object.entries(o).map(([k, v]) => [k, k === "number" ? v : strip(v)])) : plain(o);

function finish(raw, lang) {
  const brief = strip(raw);
  const projects = (brief.projects || []).map((p) => {
    const n = String(p.number || "").replace(/\D/g, "").padStart(2, "0");
    const e = ENTRIES[n];
    return e ? { number: n, title: e.title, status: e.status, url: e.url, why: p.why } : null;
  }).filter(Boolean).slice(0, 3);
  return { ...brief, fit: (brief.fit || []).slice(0, 3), career: (brief.career || []).slice(0, 4), projects, lang };
}

async function viaDeepSeek(env, text, signal) {
  const res = await fetch(env.DEEPSEEK_API_URL || "https://api.deepseek.com/chat/completions", {
    method: "POST",
    headers: { Authorization: `Bearer ${env.DEEPSEEK_API_KEY}`, "Content-Type": "application/json" },
    body: JSON.stringify({
      model: "deepseek-flash",
      thinking: { type: "disabled" },
      temperature: 0.3,
      max_tokens: 1400,
      response_format: { type: "json_object" },
      messages: [
        { role: "system", content: `${SYSTEM}\nReturn only a JSON object with these keys: role, headline, fit (3 items of {point, evidence}), projects (2-3 items of {number, why}), career (3-4 items of {company, role, years, line}). Keep to the word limits above.` },
        { role: "user", content: text },
      ],
    }),
    signal,
  });
  if (!res.ok) throw new Error(`deepseek ${res.status}`);
  const data = await res.json();
  return Brief.parse(JSON.parse(data?.choices?.[0]?.message?.content || "{}"));
}

async function viaClaude(env, text, signal) {
  const client = new Anthropic({ apiKey: env.ANTHROPIC_API_KEY, maxRetries: 1 });
  const res = await client.beta.messages.parse({
    model: "claude-opus-5-5",
    max_tokens: 4000,
    output_config: { effort: "low", format: betaZodOutputFormat(Brief) },
    betas: ["server-side-fallback-2026-07-01"],
    fallbacks: "default",
    system: [{ type: "text", text: SYSTEM, cache_control: { type: "ephemeral" } }],
    messages: [{ role: "user", content: text }],
  }, { signal });
  if (res.stop_reason === "refusal" || !res.parsed_output) throw new Error(`claude ${res.stop_reason}`);
  return res.parsed_output;
}

export async function handleBrief(request, env, cors) {
  const json = (data, status = 200) => new Response(JSON.stringify(data), { status, headers: { "Content-Type": "application/json; charset=utf-8", "Cache-Control": "no-store", ...cors } });
  let body;
  try { body = JSON.parse((await request.text()).slice(0, 6000)); } catch { return json({ error: "Invalid JSON" }, 400); }
  const { lang, ask, text } = buildRequest(body);
  if (!ask) return json({ error: "Empty request" }, 400);
  try {
    return json(finish(await viaDeepSeek(env, text, AbortSignal.timeout(25_000)), lang));
  } catch (error) {
    console.error("brief via deepseek failed", String(error?.message || error).slice(0, 300));
  }
  if (!env.ANTHROPIC_API_KEY) return json({ error: "failed" }, 502);
  try {
    return json(finish(await viaClaude(env, text, AbortSignal.timeout(45_000)), lang));
  } catch (error) {
    console.error("brief via claude failed", String(error?.message || error).slice(0, 300));
    return json({ error: "failed" }, 502);
  }
}
