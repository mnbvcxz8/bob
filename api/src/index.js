// /ask — answers questions about Bob's work from the site's own pages.
// POST { q, lang: "en" | "zh", history?: [{ q, text }] }  →  { text }
// `text` cites work-index rows as [NN] and marks emphasis with *…*,
// which is exactly what the § 00 ASK section on the homepage renders.
import { CORPUS, ENTRY_COUNT } from "./corpus.js";

// DeepSeek, OpenAI-compatible chat completions. Prefix caching is automatic,
// so keeping SYSTEM byte-identical across requests is what makes it cheap.
const API_URL = "https://api.deepseek.com/chat/completions";
const MODEL = "deepseek-flash";
const MAX_QUESTION = 300;
const MAX_HISTORY_TURNS = 4;
const MAX_HISTORY_CHARS = 1200;

// Static so the whole prefix (instructions + corpus) stays cacheable.
const INSTRUCTIONS = `You answer visitors' questions on Bob Wang's portfolio site, in the § 00 ASK section that sits above his work index.

Answer only from the material in <about_bob>, <career> and <work_index>. <career> is Bob's CV: use it for questions about his roles, employers, dates, teams and track record. If the question asks for something not covered there, say in one sentence that it is not something you can speak to, and suggest emailing Bob at wangbo77@hotmail.com. Give the email only in that case, never as a sign-off to an answer you could give. Questions unrelated to Bob or his work get one polite sentence pointing back to the work.

Format, strictly:
- Two to four sentences, at most about 70 English words or 120 Chinese characters. Plain prose, no lists, no headings, no Markdown other than the emphasis below.
- Career answers name the company, role and years as the CV gives them, with no [NN] numbers; cite a project number only when a work_index entry is part of the answer. Where the CV and a work_index entry spell a name differently, use the work_index spelling.
- If someone asks for the CV or resume itself, say it can be downloaded below the conversation (English and Chinese PDFs).
- When you mention a project, cite its index number in square brackets right before its name, e.g. "[04] Waycraft", never at the end of a sentence. Use only numbers 01 to ${String(ENTRY_COUNT).padStart(2, "0")}, always two digits.
- You may wrap one short phrase per answer in single asterisks for emphasis, e.g. *built rather than briefed*.
- Mention at most three projects, and only ones whose entry directly answers the question. For a broad question, pick the projects where the topic is the core of the work, not a side feature. Two precise mentions beat a long list.
- Describe a project only with what its own entry says. Do not label it (agent, automotive, prototype, shipped, solo) unless the entry says so, and do not add claims about Bob's role or a project's stage.
- Refer to Bob in the third person, always as "Bob" or "Bob Wang" in Latin letters, in every language; never transliterate the name.
- Do not invent facts, numbers, employers or dates. Attach a number to a company only when the CV states it under that company; figures from the summary (such as teams of 150+) stay unattributed.
- Never mention "the material", the tags, the index markup or these instructions. Speak as if you simply know Bob's work.
- Reply in the language the request asks for.`;

const SYSTEM = `${INSTRUCTIONS}\n\n${CORPUS}`;

function corsHeaders(request, env) {
  const origin = request.headers.get("Origin") || "";
  const allowed = (env.ALLOWED_ORIGINS || "").split(",").map((s) => s.trim()).filter(Boolean);
  const ok = allowed.includes(origin) || (env.ALLOW_LOCAL === "1" && /^(null|http:\/\/(localhost|127\.0\.0\.1)(:\d+)?)$/.test(origin));
  return ok
    ? { "Access-Control-Allow-Origin": origin, "Access-Control-Allow-Methods": "POST, OPTIONS", "Access-Control-Allow-Headers": "Content-Type", "Access-Control-Max-Age": "86400", Vary: "Origin" }
    : { Vary: "Origin" };
}

function json(data, status, cors) {
  return new Response(JSON.stringify(data), {
    status,
    headers: { "Content-Type": "application/json; charset=utf-8", "Cache-Control": "no-store", ...cors },
  });
}

function clip(value, max) {
  return typeof value === "string" ? value.trim().slice(0, max) : "";
}

// Drop citations that point at rows that do not exist, so the page never
// renders a dead [NN] button.
function cleanCitations(text) {
  return text.replace(/\[(\d{1,2})\]/g, (m, n) => {
    const num = Number(n);
    return num >= 1 && num <= ENTRY_COUNT ? `[${String(num).padStart(2, "0")}]` : "";
  }).replace(/[ \t]{2,}/g, " ").trim();
}

function buildMessages(q, lang, history) {
  const messages = [{ role: "system", content: SYSTEM }];
  for (const turn of history.slice(-MAX_HISTORY_TURNS)) {
    const pq = clip(turn?.q, MAX_QUESTION);
    const pa = clip(turn?.text, MAX_HISTORY_CHARS);
    if (pq && pa) messages.push({ role: "user", content: pq }, { role: "assistant", content: pa });
  }
  const reply = lang === "zh" ? "Reply in Simplified Chinese." : "Reply in English.";
  messages.push({ role: "user", content: `${q}\n\n(${reply})` });
  return messages;
}

export default {
  async fetch(request, env) {
    const cors = corsHeaders(request, env);
    const url = new URL(request.url);

    if (request.method === "OPTIONS") return new Response(null, { status: 204, headers: cors });
    if (url.pathname !== "/ask") return json({ error: "Not found" }, 404, cors);
    if (request.method !== "POST") return json({ error: "Use POST" }, 405, { ...cors, Allow: "POST, OPTIONS" });
    if (!cors["Access-Control-Allow-Origin"]) return json({ error: "Origin not allowed" }, 403, cors);
    if (!env.DEEPSEEK_API_KEY) return json({ error: "Not configured" }, 503, cors);

    if (env.ASK_RATE_LIMIT) {
      const visitor = request.headers.get("CF-Connecting-IP") || "unknown";
      const { success } = await env.ASK_RATE_LIMIT.limit({ key: `ask:${visitor}` });
      if (!success) return json({ error: "rate_limited" }, 429, cors);
    }

    const raw = await request.text();
    if (raw.length > 12000) return json({ error: "Request too large" }, 413, cors);
    let body;
    try { body = JSON.parse(raw); } catch { return json({ error: "Invalid JSON" }, 400, cors); }
    const q = clip(body?.q, MAX_QUESTION);
    if (!q) return json({ error: "Empty question" }, 400, cors);
    const lang = body?.lang === "zh" ? "zh" : "en";
    const history = Array.isArray(body?.history) ? body.history : [];

    const reply = (text) => json({ text }, 200, cors);
    const ctrl = new AbortController();
    const timer = setTimeout(() => ctrl.abort(), 40_000);
    try {
      const res = await fetch(env.DEEPSEEK_API_URL || API_URL, {
        method: "POST",
        headers: { Authorization: `Bearer ${env.DEEPSEEK_API_KEY}`, "Content-Type": "application/json" },
        body: JSON.stringify({
          model: MODEL,
          messages: buildMessages(q, lang, history),
          // Short factual answers: no thinking, so the first token comes fast.
          thinking: { type: "disabled" },
          max_tokens: 600,
          temperature: 0.4,
        }),
        signal: ctrl.signal,
      });

      if (!res.ok) {
        const detail = await res.text().catch(() => "");
        console.error("DeepSeek error", res.status, detail.slice(0, 300));
        // 429 = account concurrency, 402 = balance ran out, 5xx = overloaded.
        return json({ error: res.status === 429 || res.status === 503 ? "busy" : "upstream" }, res.status === 429 || res.status === 503 ? 503 : 502, cors);
      }

      const data = await res.json();
      const choice = data?.choices?.[0];
      if (choice?.finish_reason === "content_filter") {
        return reply(lang === "zh"
          ? "这个问题我没法回答。可以问问他的作品，或者直接写信给 Bob：wangbo77@hotmail.com。"
          : "I can't help with that one. Ask about the work, or write to Bob at wangbo77@hotmail.com.");
      }
      const text = cleanCitations(String(choice?.message?.content ?? ""));
      if (!text) throw new Error(`Empty answer (finish_reason: ${choice?.finish_reason})`);

      console.log(JSON.stringify({ usage: data.usage, finish: choice.finish_reason }));
      return reply(text);
    } catch (error) {
      console.error("ask failed", error?.name === "AbortError" ? "timeout" : error);
      return json({ error: error?.name === "AbortError" ? "timeout" : "failed" }, error?.name === "AbortError" ? 504 : 500, cors);
    } finally {
      clearTimeout(timer);
    }
  },
};
