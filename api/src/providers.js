// The OpenAI-compatible models the API tries, in order. DeepSeek answers first
// ("deepseek-flash" is served by DeepSeek-V4.1-Flash-1214); Muse Spark 1.3
// through OpenCode Console takes over when DeepSeek errors or stalls; Claude
// (claude.js) stays as the last resort when its key is set.
//
// Each entry says how to reach the model and what to add on the wire to keep
// the first token fast: Muse reasons with an effort level, DeepSeek thinks
// unless told not to. Providers whose key is not set are skipped.
const PROVIDERS = [
  {
    name: "deepseek",
    keyVar: "DEEPSEEK_API_KEY",
    baseURL: (env) => env.DEEPSEEK_BASE_URL || "https://api.deepseek.com/v1",
    model: "deepseek-flash",
    urlVar: "DEEPSEEK_API_URL",   // full chat/completions URL, if set
    wire: (body) => { body.thinking = { type: "disabled" }; delete body.reasoning_effort; },
    timeoutMs: 15_000,
  },
  {
    name: "muse",
    keyVar: "OPENCODE_API_KEY",
    baseURL: (env) => env.OPENCODE_BASE_URL || "https://opencode.ai/inference/openai/v1",
    model: "muse-spark-1.3",
    // Short chat answers: the lowest effort Muse offers.
    wire: (body) => { body.reasoning_effort = "minimal"; delete body.thinking; },
    timeoutMs: 12_000,
  },
];

export function providers(env) {
  return PROVIDERS.filter((p) => env[p.keyVar]).map((p) => ({ ...p, apiKey: env[p.keyVar], url: (p.urlVar && env[p.urlVar]) || `${p.baseURL(env)}/chat/completions` }));
}

// A fetch that applies the provider's wire tweaks to Chat Completions bodies,
// for the AI SDK provider (agent.js), which does not forward these fields itself.
export function wireFetch(provider) {
  return (url, options) => {
    if (typeof options?.body === "string" && String(url).includes("/chat/completions")) {
      try {
        const body = JSON.parse(options.body);
        provider.wire(body);
        options = { ...options, body: JSON.stringify(body) };
      } catch { /* not JSON: leave it */ }
    }
    return fetch(url, options);
  };
}

// One Chat Completions request. Throws on HTTP errors with the status attached.
export async function chatCompletion(provider, payload, signal) {
  const body = { model: provider.model, ...payload };
  provider.wire(body);
  const res = await fetch(provider.url, {
    method: "POST",
    headers: { Authorization: `Bearer ${provider.apiKey}`, "Content-Type": "application/json" },
    body: JSON.stringify(body),
    signal,
  });
  if (!res.ok) {
    const detail = await res.text().catch(() => "");
    const error = new Error(`${provider.name} ${res.status}: ${detail.slice(0, 200)}`);
    error.status = res.status;
    throw error;
  }
  return res.json();
}
