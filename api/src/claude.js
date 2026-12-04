// Claude as the fallback model, through the official Anthropic SDK.
// DeepSeek answers first (faster, measured 1.4 s vs 3.4 s median on the same
// prompt); when it errors or stalls before producing anything, the same
// request goes to Claude Opus 5.5 instead, so the ASK section keeps answering.
import Anthropic from "@anthropic-ai/sdk";

const MODEL = "claude-opus-5-5";

function client(env) {
  return new Anthropic({ apiKey: env.ANTHROPIC_API_KEY, maxRetries: 1 });
}

// The big stable prefix is cached; per-request text (page state) comes after it.
function systemBlocks(stable, volatile = "") {
  return [
    { type: "text", text: stable, cache_control: { type: "ephemeral" } },
    { type: "text", text: `Latency-sensitive; begin your visible answer immediately.${volatile}` },
  ];
}

function create(env, params, signal) {
  return client(env).beta.messages.create({
    model: MODEL,
    max_tokens: 4000,
    // Short chat answers: low effort (thinking stays on, as Opus 5.5 requires).
    output_config: { effort: "low" },
    // If Claude's safety classifiers decline, the API re-runs on its recommended model.
    betas: ["server-side-fallback-2026-07-01"],
    fallbacks: "default",
    ...params,
  }, { signal });
}

// AG-UI messages (what CopilotKit sends) → Anthropic messages.
// Consecutive same-role turns are merged so roles alternate.
function toAnthropicMessages(messages) {
  const out = [];
  const push = (role, blocks) => {
    if (!blocks.length) return;
    const last = out[out.length - 1];
    if (last && last.role === role) last.content.push(...blocks);
    else out.push({ role, content: blocks });
  };
  for (const m of messages || []) {
    if (m.role === "user") {
      const text = typeof m.content === "string" ? m.content : Array.isArray(m.content) ? m.content.map((c) => c?.text || "").join("") : "";
      if (text.trim()) push("user", [{ type: "text", text }]);
    } else if (m.role === "assistant") {
      const blocks = [];
      if (typeof m.content === "string" && m.content.trim()) blocks.push({ type: "text", text: m.content });
      for (const tc of m.toolCalls || []) {
        let input = {};
        try { input = JSON.parse(tc?.function?.arguments || "{}"); } catch { /* keep {} */ }
        blocks.push({ type: "tool_use", id: tc.id, name: tc.function?.name, input });
      }
      push("assistant", blocks);
    } else if (m.role === "tool") {
      push("user", [{ type: "tool_result", tool_use_id: m.toolCallId, content: String(m.content ?? "") }]);
    }
  }
  while (out.length && out[0].role !== "user") out.shift();
  return out;
}

function toAnthropicTools(tools) {
  return (tools || []).map((t) => ({ name: t.name, description: t.description || "", input_schema: t.parameters || { type: "object", properties: {} } }));
}

const DECLINED = "I can't help with that one. Ask about Bob's work, or write to him at wangbo77@hotmail.com.";

// For /agent: yields the AI SDK stream parts CopilotKit's converter reads.
export async function* claudeAgentStream({ env, stable, volatile, messages, tools, signal }) {
  const res = await create(env, {
    system: systemBlocks(stable, volatile),
    tools: toAnthropicTools(tools),
    messages: toAnthropicMessages(messages),
  }, signal);
  console.log(JSON.stringify({ fallback: "claude", model: res.model, stop: res.stop_reason, usage: res.usage }));
  const id = `claude-${res.id}`;
  if (res.stop_reason === "refusal") {
    yield { type: "text-start", id }; yield { type: "text-delta", id, text: DECLINED }; yield { type: "text-end", id };
    yield { type: "finish", finishReason: "stop" };
    return;
  }
  const text = res.content.filter((b) => b.type === "text").map((b) => b.text).join("").trim();
  if (text) { yield { type: "text-start", id }; yield { type: "text-delta", id, text }; yield { type: "text-end", id }; }
  for (const b of res.content) {
    if (b.type === "tool_use") yield { type: "tool-call", toolCallId: b.id, toolName: b.name, input: b.input };
  }
  yield { type: "finish", finishReason: res.stop_reason === "tool_use" ? "tool-calls" : "stop" };
}

// For /ask: chat-completions style messages in, plain text out.
export async function claudeText({ env, stable, messages, signal }) {
  const res = await create(env, {
    system: systemBlocks(stable),
    messages: messages.filter((m) => m.role !== "system").map((m) => ({ role: m.role, content: m.content })),
  }, signal);
  console.log(JSON.stringify({ fallback: "claude", route: "ask", model: res.model, stop: res.stop_reason, usage: res.usage }));
  if (res.stop_reason === "refusal") return DECLINED;
  return res.content.filter((b) => b.type === "text").map((b) => b.text).join("").trim();
}
