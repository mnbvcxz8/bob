// Browser side of the § 00 ASK agent.
// CopilotKit core (no React) talks to the runtime on the bob-ask Worker
// (/agent). The model can call five page tools; their handlers run here, in
// the visitor's browser, through a `bridge` the page passes in. The page keeps
// its own UI: this module only returns the final text and reports tool calls.
import { CopilotKitCore } from "@copilotkit/core";
import { z } from "zod";

const RUN_TIMEOUT = 45_000;
const READY_TIMEOUT = 6_000;

const TAGS = ["all", "live", "mobility", "travel", "germany", "reasoning"];

// Each handler validates its own arguments (CopilotKit does not), runs the page
// action, and returns what really happened. "FAILED: …" tells the model the
// page did not change, so it never claims otherwise.
function tools(bridge) {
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
      description: `Filter the work index to one kind of work. Tag is one of: ${TAGS.join(", ")}.`,
      parameters: z.object({ tag: z.string().describe(TAGS.join(" | ")) }),
      handler: safe(({ tag }) => {
        const t = String(tag || "").toLowerCase().trim();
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
  ];
}

export function createAskAgent({ runtimeUrl, bridge }) {
  const core = new CopilotKitCore({ runtimeUrl, runtimeTransport: "rest", tools: tools(bridge) });
  let lastError = null;
  let onTool = null;
  core.subscribe({
    onError: ({ code, error }) => { lastError = { code, error }; },
    onToolExecutionStart: ({ toolName, args }) => { onTool?.(toolName, args); },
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

  async function ask(q, { onToolCall } = {}) {
    const agent = await ready;
    // Fresh page state for this run: where the visitor is, which language.
    if (contextId) core.removeContext(contextId);
    contextId = core.addContext({ description: "What the visitor is looking at on the page right now", value: JSON.stringify(bridge.pageState()) });

    const before = agent.messages.slice();
    agent.addMessage({ id: `u-${Date.now()}`, role: "user", content: q });
    lastError = null;
    onTool = onToolCall || null;
    const timer = setTimeout(() => core.stopAgent({ agent }), RUN_TIMEOUT);
    try {
      await core.runAgent({ agent });
    } finally {
      clearTimeout(timer);
      onTool = null;
    }
    const fresh = agent.messages.slice(before.length + 1);
    const texts = fresh.filter((m) => m.role === "assistant" && typeof m.content === "string" && m.content.trim()).map((m) => m.content.trim());
    if (lastError || !texts.length) {
      // A failed run must not poison the next one: roll the thread back.
      agent.setMessages(before);
      throw Object.assign(new Error(lastError?.code || "empty"), { code: lastError?.code || "empty" });
    }
    // The reply after the tool results is the answer; earlier text in the same
    // run (rare) was the model thinking out loud before acting.
    return texts[texts.length - 1];
  }

  return { ask, ready };
}
