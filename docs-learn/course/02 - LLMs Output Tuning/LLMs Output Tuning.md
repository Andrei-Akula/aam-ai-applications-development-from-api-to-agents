# LLMs Output Tuning

Different request configurations allow you to control LLM behavior and output characteristics. You can reduce randomness for consistent responses, generate multiple options to choose from, or halt generation at specific points.

## Introduction

When you call a language model API, the raw model is only part of the equation. Almost every provider exposes a set of **generation parameters** that let you control *how* the model produces its output, how creative it is, how long it talks, how structured the response must be, and more.

Understanding these parameters is essential for building reliable AI-powered applications. The same model can behave very differently depending on how it is configured: a `temperature` of `0.0` gives you a near-deterministic assistant suitable for data extraction, while `2.0` can produce wildly creative (or garbled) text. Getting parameterization right improves output quality, reduces costs, and prevents hard-to-debug production issues.

## OpenAI: Chat Completions

**Duration:** 7 minutes  
**Full reference:** Chat Completions API

The Chat Completions API (`POST /v1/chat/completions`) is the classic OpenAI interface. All generation-control knobs live as **top-level request fields**.

### Key parameters

| Parameter | Range / Values | Default | Description | When to use |
|---|---|---|---|---|
| `temperature` | 0.0–2.0 | 1.0 | Controls randomness. Low = deterministic, high = creative. | Set to `0.0` for data extraction, classification, or structured tasks where consistency matters. Use `0.7–1.0` for conversational assistants. Reserve higher values only for creative brainstorming. |
| `top_p` | 0.0–1.0 | 1.0 | Nucleus sampling — considers only the top-P probability mass of tokens. Use either `temperature` or `top_p`, not both. | Alternative to `temperature` when you want fine-grained control over vocabulary diversity. `top_p=0.1` produces very focused, predictable outputs; `top_p=0.9` allows richer vocabulary. |
| `max_tokens` | integer | model-dependent | Maximum tokens in the response. **Note:** For `gpt-5+` models this parameter is renamed to `max_completion_tokens`. | Use small values (50–150) for short answers or classifications, 500–1000 for summaries, and 2000+ for long-form content. Prevents runaway responses and controls costs. |
| `n` | integer | 1 | Number of completion choices to generate per request. **Not available in Responses API.** | Useful when you want multiple options to choose from — e.g., generating three alternative product names or email subject lines at once. More expensive because cost scales with `n`. |
| `stop` | string or array (up to 4) | — | List of strings that halt generation when encountered. **Note:** Not supported in Responses API. | Use to enforce format boundaries — e.g., `stop=["###"]` to stop after the first section, or `stop=["\n"]` to get single-line answers. Also useful to prevent the model from continuing beyond a template marker. |
| `response_format` | `"text"` / `json_schema` object | `"text"` | Enforces structured output. Use `json_schema` with a schema definition for reliable JSON responses. | Essential when your application needs to parse the response programmatically — e.g., extracting structured data, building APIs, or feeding output into another system. Prevents ad-hoc JSON that breaks parsers. |
| `frequency_penalty` | −2.0–2.0 | 0.0 | Penalizes tokens proportionally to how often they have appeared. Positive reduces repetition; negative encourages it. | Set to `0.5–1.0` for long-form content (articles, summaries) to avoid word repetition. Keep at `0.0` for factual Q&A where key terms must repeat naturally. **Avoid negative values**; they can cause runaway repetition loops. |
| `presence_penalty` | −2.0–2.0 | 0.0 | Penalizes tokens based on whether they appeared at all. Positive encourages new topics; negative stays on topic. | Use `0.5–1.0` for open-ended creative writing or brainstorming where you want the model to explore new ideas. Keep at `0.0` when the model must stay focused on the subject at hand. |
| `seed` | integer | — | Attempts deterministic output. Same seed + same input ≈ same output (best-effort). | Use in testing and CI pipelines for reproducible outputs for regression checks. Also helpful when debugging unexpected model behavior across runs. **Not a hard guarantee — treat as best-effort.** |
| `reasoning_effort` | `"low"` / `"medium"` / `"high"` | `"high"` | Controls how much “thinking” the model performs (reasoning models only). **Does not work with non-default `temperature`.** | Use `"low"` for fast, simple tasks where latency and cost matter (quick lookups, simple rewrites). Use `"high"` for complex logic, math, multi-step reasoning, or code generation where correctness is critical. |

## OpenAI: Responses API

**Duration:** 7 minutes  
**Full reference:** Responses API

The Responses API (`POST /v1/responses`) is the newer OpenAI interface. It introduces **built-in conversation state management** and renames or restructures several parameters from Chat Completions.

### What changed compared to Chat Completions

| Chat Completions | Responses API | Notes | When to use / why it matters |
|---|---|---|---|
| `messages` | `input` | Conversation history goes here. | Always required. The primary way to pass context to the model. |
| `system` message role | `instructions` field | System prompt is now a dedicated top-level parameter. | Use to set the model's persona, rules, or task context. Moving it out of `messages` makes it clearer and harder to accidentally overwrite. |
| `max_tokens` | `max_output_tokens` | Renamed for clarity. | Same purpose as before. |
| `response_format` | `text` field (with `format` object) | `text={"format": {...}}` replaces the old object. | Use when your app needs to parse the response as JSON or an enum — ensures reliable structured output. |
| `stop` | ❌ Not available | Removed in this API. | If you relied on `stop` sequences in Chat Completions, you must redesign your prompts. |
| — | `store` + `previous_response_id` | Built-in multi-turn state without manually sending message history. | Use for multi-turn chatbots to avoid manually re-sending the full conversation on every request. Reduces payload size and simplifies code. |
| — | `truncation` | Controls what happens when context exceeds the limit. `"auto"` drops older messages. | Set to `"auto"` for long-running conversations where context-window overflow is a risk. Be aware that dropped messages can affect response quality. |
| — | `metadata` | Attach up to 16 key-value pairs for tracking/filtering (keys ≤ 64 chars, values ≤ 512 chars). | Useful for tagging requests by user, session, or project for monitoring, analytics, or cost attribution in production systems. |
| `reasoning_effort` (string) | `reasoning` (object) | Extended thinking is now `reasoning={"effort": "high"}`. Still incompatible with non-default `temperature`. | Use `"high"` for complex reasoning tasks; `"low"` to reduce latency and cost for simpler queries. |

Parameters **not changed**: `temperature`, `top_p`, `n` (not available), `frequency_penalty`, `presence_penalty`, `seed`.

## Anthropic: Messages API

**Duration:** 7 minutes  
**Full reference:** Anthropic Messages API

Anthropic's `POST /v1/messages` endpoint uses a different naming convention and has a smaller but well-curated set of parameters.

### Key parameters

| Parameter | Range / Values | Default | Description | When to use |
|---|---|---|---|---|
| `temperature` | 0.0–1.0 | 1.0 | Controls randomness. Range is narrower than OpenAI (max 1.0 instead of 2.0). | Use `0.0` for deterministic tasks like data extraction or Q&A. Use `0.7–1.0` for creative writing or open-ended conversation. The narrower range means behavior at `1.0` here is calmer than `1.0` in OpenAI. |
| `top_p` | 0.0–1.0 | 1.0 (disabled) | Nucleus sampling. Use either `temperature` or `top_p`. | Use as an alternative to `temperature` when you need precise control over token diversity without changing the probability scale. |
| `top_k` | integer | not set | Limits token selection to the top-K candidates. Lower = more predictable. | Use `top_k=1` for fully deterministic greedy decoding. Use small values (5–20) for focused but slightly varied outputs, good for code generation or structured answers. |
| `max_tokens` | integer | required | **Required field** in Anthropic's API. There is no implicit default. | Must always be set. Plan values per use case: ~150 for short answers, ~1000 for summaries, ~4000+ for long documents. Anthropic rejects requests without this field. |
| `stop_sequences` | list of strings | — | Equivalent to OpenAI's `stop`. Generation halts when any sequence is encountered. | Use to enforce output templates — e.g., stop at `"Human:"` in dialogue formatting, or at `"---"` to separate sections. Helpful when you control the prompt format tightly. |
| `output_config` | object | — | Enforces structured JSON output (equivalent to OpenAI's `response_format`). | Use whenever downstream code needs to parse the response. Prevents the model from adding explanation text around JSON, which breaks parsers. |
| `thinking` | `{"type": "enabled", "budget_tokens": N}` | disabled | Enables extended chain-of-thought reasoning. Requires `max_tokens > budget_tokens`. | Use for hard reasoning tasks: complex math, multi-step logic, code debugging. Set `budget_tokens` conservatively at first (e.g., 5000) and increase only if needed — thinking tokens count toward cost. |

## Google: Gemini API

**Duration:** 7 minutes  
**Full reference:** Gemini generateContent API

Gemini's `POST /v1beta/models/{model}:generateContent` wraps all sampling parameters inside a `generationConfig` object in the request body.

### Key parameters (inside `generationConfig`)

| Parameter | Range / Values | Default | Description | When to use |
|---|---|---|---|---|
| `temperature` | 0.0–2.0 | 1.0 | Controls randomness. | Same principle as other providers: `0.0` for deterministic tasks (data extraction, classification), `0.7–1.0` for balanced conversational use, higher for creative experimentation. |
| `topP` | 0.0–1.0 | 0.95 | Nucleus sampling. | Gemini's default of `0.95` is already quite permissive. Lower to `0.5–0.7` if you need more focused, predictable vocabulary in outputs like technical docs or code. |
| `topK` | integer | 40 | Limits token selection to the top-K candidates. | Unlike OpenAI, Gemini has `topK` enabled by default at 40. Set to `1` for strict greedy decoding. Increase for more diverse creative outputs. Works alongside `topP`. |
| `maxOutputTokens` | integer | 1024 (model-dependent) | Max tokens in the response. **Recommended to set explicitly.** | Always override the default. 1024 tokens is often too short for complex tasks. Use 256–512 for short answers, 2048+ for detailed explanations, and 8192+ for long documents. |
| `responseMimeType` | `"text/plain"` / `"application/json"` / `"text/x.enum"` | `"text/plain"` | Enforces output format. | Switch to `"application/json"` whenever your app needs to parse the response. Use `"text/x.enum"` for classification tasks where the output must be one of a fixed set of labels. |
| `responseSchema` | JSON Schema object | — | Defines expected JSON structure. Requires `responseMimeType: "application/json"`. | Use alongside `responseMimeType: "application/json"` for reliable structured extraction — e.g., pulling fields from documents, generating typed API responses, or building data pipelines. |
| `stopSequences` | list of strings | — | Stops generation when any string is encountered. | Same use case as OpenAI's `stop` to enforce output boundaries within templates. Useful for structured prompting patterns where you control the format strictly. |
| `thinkingConfig` | `{"thinkMode": "THINKING_MODE_ENABLED", "thinkBudget": N}` | disabled | Enables extended thinking (chain-of-thought reasoning). | Use for complex reasoning, multi-step math, or tasks that benefit from deliberate step-by-step logic. Start with a moderate `thinkBudget` and tune based on quality vs. latency trade-offs. |

## Summary & Recommendations

**Duration:** 10 minutes

LLM output tuning gives you fine-grained control over model behavior, but with that control comes responsibility.

### General advice

- **Understand what you're tuning before tuning it.** Each parameter has real trade-offs. Blindly copying settings from tutorials can lead to subtle, hard-to-reproduce bugs.
- **Use either `temperature` or `top_p`, not both.** Most providers document this recommendation, and mixing them often produces unpredictable results.
- **Always set `max_tokens` / `max_output_tokens` explicitly.** Relying on model defaults leads to inconsistent behavior across model versions and unexpected cost spikes.

### The migration problem

Parameter sets are **not stable across model generations or vendors**. Treat every major model upgrade as a potential breaking change for your generation configuration:

- `max_tokens` → `max_completion_tokens` when moving from `gpt-4o` to `gpt-5+` with Chat Completions.
- `reasoning_effort` (string) → `reasoning` (object) when switching from Chat Completions to the Responses API.
- `stop` is available in Chat Completions but **removed entirely** from the Responses API.
- Anthropic's `top_k` and `stop_sequences` exist in its Messages API but have no direct equivalent in OpenAI's APIs.
- Parameters silently ignored by one model may become active (or break) in another.

**Always verify parameters against the target model's documentation before deploying.**

### Real-world pitfalls

| Situation | What happens | Lesson |
|---|---|---|
| `temperature=1.5` or higher with `gpt-4o` | Output may include random/garbled characters. | Stay within safe ranges (0.0–1.0 for most use cases). |
| `frequency_penalty=-2.0` with `gpt-4o` | Request runs extremely long; response may end with highly repetitive word loops. | Negative penalties are risky — use cautiously or avoid. |
| `reasoning_effort` with `temperature≠1.0` | API error or parameter silently ignored (OpenAI & Anthropic). | Reasoning parameters require default `temperature`. |
| Moving from `gpt-4o` to `gpt-5+` with `max_tokens` | Parameter may not apply; use `max_completion_tokens` instead. | Always re-validate parameter names after model upgrades. |

> **Parameterization is a powerful tool, but careless use can introduce bugs that are difficult to reproduce and costly to debug in production. Treat your generation config with the same care you give your application code.**
