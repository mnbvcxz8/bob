// /ask — answers questions about Bob's work from the site's own pages.
// POST { q, lang: "en" | "zh", history?: [{ q, text }] }  →  { text }
// `text` cites work-index rows as [NN] and marks emphasis with *…*,
// which is exactly what the § 00 ASK section on the homepage renders.
import { CORPUS, ENTRY_COUNT } from "./corpus.js";
import { INSTRUCTIONS } from "./prompt.js";
import { handleAgent } from "./agent.js";
import { claudeText } from "./claude.js";
import { handleBrief } from "./brief.js";

// DeepSeek, OpenAI-compatible chat completions. Prefix caching is automatic,
// so keeping SYSTEM byte-identical across requests is what makes it cheap.
const API_URL = "https://api.deepseek.com/chat/completions";
const MODEL = "deepseek-flash";
const MAX_QUESTION = 300;
const MAX_HISTORY_TURNS = 4;
const MAX_HISTORY_CHARS = 1200;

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
    const url = new URL(request.url);
    // The page-acting agent (CopilotKit runtime) has its own routes and CORS.
    if (url.pathname === "/agent" || url.pathname.startsWith("/agent/")) return handleAgent(request, env);

    const cors = corsHeaders(request, env);
    if (request.method === "OPTIONS") return new Response(null, { status: 204, headers: cors });
    if (url.pathname !== "/ask" && url.pathname !== "/brief") return json({ error: "Not found" }, 404, cors);
    if (request.method !== "POST") return json({ error: "Use POST" }, 405, { ...cors, Allow: "POST, OPTIONS" });
    if (!cors["Access-Control-Allow-Origin"]) return json({ error: "Origin not allowed" }, 403, cors);
    if (!env.DEEPSEEK_API_KEY) return json({ error: "Not configured" }, 503, cors);

    if (env.ASK_RATE_LIMIT) {
      const visitor = request.headers.get("CF-Connecting-IP") || "unknown";
      const { success } = await env.ASK_RATE_LIMIT.limit({ key: `${url.pathname.slice(1)}:${visitor}` });
      if (!success) return json({ error: "rate_limited" }, 429, cors);
    }
    // /brief — a one-page brief for the role the visitor described (brief.js).
    if (url.pathname === "/brief") return handleBrief(request, env, cors);

    const raw = await request.text();
    if (raw.length > 12000) return json({ error: "Request too large" }, 413, cors);
    let body;
    try { body = JSON.parse(raw); } catch { return json({ error: "Invalid JSON" }, 400, cors); }
    const q = clip(body?.q, MAX_QUESTION);
    if (!q) return json({ error: "Empty question" }, 400, cors);
    const lang = body?.lang === "zh" ? "zh" : "en";
    const history = Array.isArray(body?.history) ? body.history : [];

    const reply = (text) => json({ text }, 200, cors);
    // DeepSeek first; Claude when it errors or times out (claude.js).
    const fallbackText = async () => {
      if (!env.ANTHROPIC_API_KEY) return "";
      try {
        const text = cleanCitations(await claudeText({ env, stable: SYSTEM, messages: buildMessages(q, lang, history), signal: AbortSignal.timeout(30_000) }));
        return text;
      } catch (error) {
        console.error("claude fallback failed", String(error?.message || error).slice(0, 300));
        return "";
      }
    };
    const ctrl = new AbortController();
    const timer = setTimeout(() => ctrl.abort(), 15_000);   // past this, Claude answers instead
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
        // 429 = account concurrency, 402 = balance ran out, 5xx = overloaded. Claude answers instead.
        const text = await fallbackText();
        if (text) return reply(text);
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
      const text = await fallbackText();
      if (text) return reply(text);
      return json({ error: error?.name === "AbortError" ? "timeout" : "failed" }, error?.name === "AbortError" ? 504 : 500, cors);
    } finally {
      clearTimeout(timer);
    }
  },
};
