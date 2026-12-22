// Browser side of the § 00 ASK agent.
// CopilotKit core (no React) talks to the runtime on the bob-ask Worker
// (/agent). The model can call seven page tools; their handlers run here, in
// the visitor's browser, through a `bridge` the page passes in. The page keeps
// its own UI: this module only returns the final text and reports tool calls.
import { CopilotKitCore } from "@copilotkit/core";
import { z } from "zod";

const RUN_TIMEOUT = 45_000;
const READY_TIMEOUT = 6_000;

const TAGS = ["all", "live", "auto", "enterprise", "agents", "translation", "reasoning", "tools"];
// Names the model may use for a tag: the Chinese button labels and close synonyms.
const TAG_ALIAS = {
  "全部": "all",
  "可体验": "live", "可试用": "live", "已上线": "live", "上线": "live", "在线": "live", "try it now": "live", "try": "live",
  "汽车": "auto", "出行": "auto", "智能出行": "auto", "座舱": "auto", "automotive": "auto", "car": "auto", "cars": "auto", "vehicle": "auto", "mobility": "auto",
  "企业 ai": "enterprise", "企业": "enterprise", "企业系统": "enterprise", "企业软件": "enterprise", "enterprise ai": "enterprise", "business": "enterprise", "erp": "enterprise", "crm": "enterprise",
  "对话即操作": "agents", "对话": "agents", "智能体": "agents", "代理": "agents", "talk to act": "agents", "agent": "agents", "conversational": "agents",
  "翻译": "translation", "语音": "translation", "字幕": "translation", "translate": "translation", "speech": "translation",
  "模型与推理": "reasoning", "推理": "reasoning", "模型": "reasoning", "训练": "reasoning", "models": "reasoning", "models & reasoning": "reasoning", "forecasting": "reasoning",
  "效率工具": "tools", "工具": "tools", "everyday tools": "tools", "utilities": "tools", "productivity": "tools",
};

// Each handler validates its own arguments (CopilotKit does not), runs the page
// action, and returns what really happened. "FAILED: …" tells the model the
// page did not change, so it never claims otherwise.
function tools(bridge) {
  // followUp: false on every tool — the answer is written in the same response as
  // the calls (one model round, not two). ask() asks again only if a tool failed.
  const safe = (fn) => async (args) => {
    try { return await fn(args || {}); }
    catch (error) { console.error("ask tool failed", error); return "FAILED: the page could not do that."; }
  };
  return [
    {
      name: "openProject",
      description: "Scroll the page to one entry of Bob's work index and play its video. Use the entry number from the work index (1-based).",
      parameters: z.object({ number: z.number().int().describe("Entry number in the work index, e.g. 7 for [07]") }),
      handler: safe(({ number }) => bridge.openProject(Number(number))),
    },
    {
      name: "filterWork",
      description: "Filter the work index to one kind of work. Tags, with the Chinese button label: all (全部); live (可体验) = products anyone can open and use now; auto (汽车) = vehicle product definition, in-car interfaces, car-market forecasting; enterprise (企业 AI) = AI inside business systems and product work (ERP/CRM Agent, Product Design Studio, PixelForge/Artifex); agents (对话即操作) = talk, and the AI builds or operates the page (Waycraft, Guru); translation (翻译) = translation and speech (Sublay, Gistory, DEjob); reasoning (模型与推理) = trained models and reasoning systems (ForecastRU, Foresee, 一念); tools (效率工具) = everyday tools (Shelr, DEjob, Notisa).",
      parameters: z.object({ tag: z.string().describe(TAGS.join(" | ")) }),
      handler: safe(({ tag }) => {
        const raw = String(tag || "").toLowerCase().trim();
        const t = TAG_ALIAS[raw] || raw;
        return TAGS.includes(t) ? bridge.filterWork(t) : `FAILED: unknown tag "${tag}". Valid tags: ${TAGS.join(", ")}.`;
      }),
    },
    {
      name: "jumpToCareer",
      description: "Move the career timeline to one of Bob's roles, found by company name (e.g. Panasonic, Tesla, ATOM) or by a year between 1999 and now.",
      parameters: z.object({ query: z.string().describe("Company name or a four-digit year") }),
      handler: safe(({ query }) => bridge.jumpToCareer(String(query || "").trim())),
    },
    {
      name: "showCV",
      description: "Show the download links for Bob's CV (English and Chinese PDFs) under the answer.",
      parameters: z.object({}),
      handler: safe(() => bridge.showCV()),
    },
    {
      name: "draftEmail",
      description: "Show a button that opens the visitor's mail app with a drafted email to Bob. Nothing is sent automatically.",
      parameters: z.object({
        subject: z.string().describe("Short subject line"),
        body: z.string().describe("Two sentences, written from the visitor to Bob"),
      }),
      handler: safe(({ subject, body }) => bridge.draftEmail(String(subject || "").slice(0, 120), String(body || "").slice(0, 800))),
    },
    {
      name: "openDemo",
      description: "Show two buttons under the answer: one writes to Bob for a demo account, the other opens [02] Product Design Studio, live, on its New Scene page after sign-in. Optionally prefill a scene idea that fits this visitor.",
      parameters: z.object({
        idea: z.string().optional().describe("Optional. One sentence in the visitor's language: an in-car moment that fits what the visitor described"),
      }),
      handler: safe(({ idea }) => bridge.openDemo(String(idea || "").trim().slice(0, 300))),
    },
    {
      name: "startTour",
      description: "Play a short guided tour of the page for this visitor: the page moves through each stop in order, with the stop's reason shown on screen.",
      parameters: z.object({
        stops: z.array(z.object({
          kind: z.enum(["project", "career"]).describe("project = an entry of the work index; career = a role in the career history"),
          ref: z.string().describe("For a project: its entry number, e.g. \"7\". For a career stop: the company name, e.g. \"Tesla\"."),
          why: z.string().describe("One sentence: why this stop matters for this visitor"),
        })).describe("Three stops, four at most, in the order to visit them"),
      }),
      handler: safe(({ stops }) => {
        const list = (Array.isArray(stops) ? stops : []).slice(0, 4)
          .map((st) => ({ kind: st?.kind === "career" ? "career" : "project", ref: String(st?.ref ?? "").trim(), why: String(st?.why ?? "").trim().slice(0, 160) }))
          .filter((st) => st.ref);
        if (list.length < 2) return "FAILED: a tour needs at least two stops.";
        return bridge.startTour(list);
      }),
    },
  ].map((t) => ({ ...t, followUp: false }));
}

export function createAskAgent({ runtimeUrl, bridge }) {
  const core = new CopilotKitCore({ runtimeUrl, runtimeTransport: "rest", tools: tools(bridge) });
  let lastError = null;
  let onTool = null;
  let toolFailed = false;
  core.subscribe({
    onError: ({ code, error }) => { lastError = { code, error }; },
    onToolExecutionStart: ({ toolName, args }) => { onTool?.(toolName, args); },
    onToolExecutionEnd: ({ result }) => { if (/^FAILED/.test(String(result ?? ""))) toolFailed = true; },
  });

  const ready = new Promise((resolve, reject) => {
    const started = Date.now();
    const poll = () => {
      const agent = core.agents?.default;
      if (agent) return resolve(agent);
      // The runtime could not be reached: give up now, the page has a fallback.
      if (core.runtimeConnectionStatus === "error" || Date.now() - started > READY_TIMEOUT) return reject(Object.assign(new Error("agent_unavailable"), { code: "unavailable" }));
      setTimeout(poll, 120);
    };
    poll();
  });
  ready.catch(() => {});   // reported when ask() awaits it

  let contextId = null;

  async function ask(q, { onToolCall, transient = false } = {}) {
    const agent = await ready;
    // Fresh page state for this run: where the visitor is, which language.
    if (contextId) core.removeContext(contextId);
    contextId = core.addContext({ description: "What the visitor is looking at on the page right now", value: JSON.stringify(bridge.pageState()) });

    const before = agent.messages.slice();
    agent.addMessage({ id: `u-${Date.now()}`, role: "user", content: q });
    lastError = null;
    toolFailed = false;
    onTool = onToolCall || null;
    const timer = setTimeout(() => core.stopAgent({ agent }), RUN_TIMEOUT);
    const textOf = () => agent.messages.slice(before.length + 1)
      .filter((m) => m.role === "assistant" && typeof m.content === "string" && m.content.trim()).map((m) => m.content.trim());
    let texts;
    try {
      await core.runAgent({ agent });
      // One round is the norm. A second only when the model acted without
      // writing anything, or a tool failed and the answer must say so.
      if (!lastError && (toolFailed || !textOf().length) && agent.messages.slice(-1)[0]?.role === "tool") {
        await core.runAgent({ agent });
      }
      texts = textOf();
    } finally {
      // Do not resend pasted job descriptions with later questions.
      if (transient || !texts?.length || lastError) agent.setMessages(before);
      clearTimeout(timer);
      onTool = null;
    }
    if (lastError || !texts.length) {
      throw Object.assign(new Error(lastError?.code || "empty"), { code: lastError?.code || "empty" });
    }
    // The reply after the tool results is the answer; earlier text in the same
    // run (rare) was the model thinking out loud before acting.
    return texts[texts.length - 1];
  }

  return { ask, ready };
}
