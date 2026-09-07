# Anthropic

## About Anthropic API

## About Anthropic

Anthropic is an American AI safety company headquartered in San Francisco. It was founded in **2021** by **Dario Amodei** (CEO) and **Daniela Amodei** (President) — siblings who previously worked at OpenAI. They left OpenAI along with five colleagues because they wanted to build AI that is **safe, reliable, and aligned with human values**.

Anthropic developed a family of Large Language Models (LLMs) called **Claude** — named after **Claude Shannon**, the "father of information theory."

### Brief History of Claude Models

| Year | Model | Key Feature |
| --- | --- | --- |
| March 2023 | Claude 1 | First public release + Claude Instant |
| July 2023 | Claude 2 | 100K token context window, public access via claude.ai |
| Nov 2023 | Claude 2.1 | 200K token context window |
| March 2024 | Claude 3 family | Haiku / Sonnet / Opus tiers introduced |
| June 2024 | Claude 3.5 Sonnet | Mid-tier that outperformed Opus on many benchmarks |
| Oct 2024 | Claude 3.5 Sonnet v2 | Computer use capability (beta) |
| May 2025 | Claude 4 family | Opus 4 & Sonnet 4 — advanced coding & agents |
| Sep 2025 | Claude 4.5 Sonnet | Improved Sonnet |
| Feb 2026 | Claude Opus 4.6 | Latest flagship — 1M token context |

### The Three Tiers of Claude

Think of it like car models from the same manufacturer:

- **Haiku:** The compact car — *fast, cheap, good for simple tasks*.
- **Sonnet:** The sedan — *balanced speed + capability, great for most tasks*.
- **Opus:** The luxury sports car — *most capable, best for complex reasoning*.

## Request

## What is the Anthropic API?

The Anthropic API is a RESTful API — meaning you interact with it using standard HTTP requests (just like your browser does when you open a website).

- **Base URL:** `https://api.anthropic.com`
- **Main endpoint:** `POST /v1/messages`

That's it! At its core, the Anthropic API is just **one endpoint** that you send messages to and get responses back from. It's a regular HTTP POST request with a JSON body.

## Making a Request

```bash
curl https://api.anthropic.com/v1/messages \
  --header "x-api-key: $ANTHROPIC_API_KEY" \
  --header "anthropic-version: 2023-06-01" \
  --header "Content-Type: application/json" \
  --data '{
    "system": "Behave as a pirate!",
    "messages": [
      {
        "role": "user",
        "content": "hi"
      },
      {
        "role": "assistant",
        "content": "Ahoy there, matey! What be yer business on these seas today?"
      },
      {
        "role": "user",
        "content": "what can you do?"
      }
    ],
    "model": "claude-sonnet-4-5",
    "max_tokens": 1024,
    "stream": false
  }'
```

### Headers (Authentication & Metadata)

Every request needs **3 headers**:

| Header | Purpose | Value |
| --- | --- | --- |
| `x-api-key` | Authenticates your request | Your secret API key |
| `anthropic-version` | Tells the API which version to use | `2023-06-01` (current stable) |
| `content-type` | Format of the request body | `application/json` |

### Request Body (JSON)

```json
{
  "system": "Behave as a pirate!",
  "messages": [
    { "role": "user", "content": "hi" },
    {
      "role": "assistant",
      "content": "Ahoy there, matey! What be yer business on these seas today?"
    },
    { "role": "user", "content": "what can you do?" }
  ],
  "model": "claude-sonnet-4-5",
  "max_tokens": 1024,
  "stream": false
}
```

Let's examine each field:

- `model` (required): Which Claude model to use. You must specify the **exact model version**.
- `max_tokens` (required): The maximum number of tokens Claude can generate in its response. Think of tokens as word-pieces (1 token ≈ ¾ of a word).

  > 💡 Claude may stop *before* reaching this limit if it finishes its thought. This only sets the upper bound.

- `messages` (required): An **array of message objects** representing the conversation. Each message has:
  - `role` — who is speaking: `"user"` or `"assistant"`.
  - `content` — what they said (string or array of content blocks).

  > 💡 **Important:** There is no `"system"` role in messages! System prompts go into a separate top-level `system` parameter.

  > 💡 **The API is stateless.** Claude doesn't remember previous calls. For multi-turn conversations, you must send the **entire conversation history** every time.

- `system` (optional): A top-level system prompt that sets Claude's behavior and context.
- `stream` (optional): Whether to receive the response as a stream (token by token) or all at once.

## Non-Streaming Response

When `stream` is `false` (or omitted), you get back a **single JSON object**:

```json
{
  "model": "claude-sonnet-4-5-20250929",
  "id": "msg_01AGd2QZUXiorK9d3YtGie4f",
  "type": "message",
  "role": "assistant",
  "content": [
    {
      "type": "text",
      "text": "Arr, I be a versatile scallywag, I can! Here be what this old sea dog can do for ye:\n\n🏴..."
    }
  ],
  "stop_reason": "end_turn",
  "stop_sequence": null,
  "usage": {
    "input_tokens": 45,
    "cache_creation_input_tokens": 0,
    "cache_read_input_tokens": 0,
    "cache_creation": {
      "ephemeral_5m_input_tokens": 0,
      "ephemeral_1h_input_tokens": 0
    },
    "output_tokens": 266,
    "service_tier": "standard",
    "inference_geo": "not_available"
  }
}
```

### Field-by-Field Breakdown

| Field | Type | Description |
| --- | --- | --- |
| `id` | string | Unique identifier for this message (e.g., `msg_01XFD...`) |
| `type` | string | Always `"message"` |
| `role` | string | Always `"assistant"` (Claude's response) |
| `content` | array | Array of content blocks (usually one text block) |
| `model` | string | The model that generated the response |
| `stop_reason` | string | Why Claude stopped generating |
| `stop_sequence` | string/null | If stopped by a custom stop sequence, shows which one |
| `usage` | object | Token counts for billing |

### The `content` Array

The response's `content` is an array of content blocks. For a simple text response:

```json
[
  {
    "type": "text",
    "text": "Arr, I be a versatile scallywag, I can! Here be what this old sea dog can do for ye:\n\n🏴..."
  }
]
```

Each block has a `type` field. Common types:

- `"text"` — regular text response.
- `"tool_use"` — Claude wants to call a tool/function (advanced topic).

### The `stop_reason` Field

Tells you **why** Claude stopped generating:

| Value | Meaning |
| --- | --- |
| `"end_turn"` | Claude finished its response naturally ✅ |
| `"max_tokens"` | Hit the `max_tokens` limit (response may be cut off!) ⚠️ |
| `"stop_sequence"` | Matched one of your custom stop sequences |
| `"tool_use"` | Claude wants to use a tool |

### The `usage` Object

```json
{
  "input_tokens": 45,
  "cache_creation_input_tokens": 0,
  "cache_read_input_tokens": 0,
  "cache_creation": {
    "ephemeral_5m_input_tokens": 0,
    "ephemeral_1h_input_tokens": 0
  },
  "output_tokens": 266,
  "service_tier": "standard",
  "inference_geo": "not_available"
}
```

> 💡 **For billing:** You are charged for both `input_tokens` and `output_tokens`. Different models have different prices per token.

## Streaming Response

Here's what a full streaming response looks like:

```text
event: message_start
data: {"type":"message_start","message":{"id":"msg_1nZdL29xx5MUA1yADyHTEsnR8uuvGzszY","type":"message","role":"assistant","content":[],"model":"claude-sonnet-4-5-20250929","stop_reason":null,"stop_sequence":null,"usage":{"input_tokens":25,"output_tokens":1}}}

event: content_block_start
data: {"type":"content_block_start","index":0,"content_block":{"type":"text","text":""}}

event: ping
data: {"type":"ping"}

event: content_block_delta
data: {"type":"content_block_delta","index":0,"delta":{"type":"text_delta","text":"Why"}}

event: content_block_delta
data: {"type":"content_block_delta","index":0,"delta":{"type":"text_delta","text":" did the"}}

event: content_block_delta
data: {"type":"content_block_delta","index":0,"delta":{"type":"text_delta","text":" scarecrow"}}

event: content_block_delta
data: {"type":"content_block_delta","index":0,"delta":{"type":"text_delta","text":" win an award?"}}

event: content_block_stop
data: {"type":"content_block_stop","index":0}

event: message_delta
data: {"type":"message_delta","delta":{"stop_reason":"end_turn","stop_sequence":null},"usage":{"output_tokens":15}}

event: message_stop
data: {"type":"message_stop"}
```

Think of streaming like opening a gift box:

```text
📦 message_start          → "Here comes a message!" (metadata)
📄 content_block_start    → "Here comes a text block!"
✏️ content_block_delta    → "Why"                 (actual text piece!)
✏️ content_block_delta    → " did the"            (another piece!)
✏️ content_block_delta    → " scarecrow"          (another piece!)
✏️ content_block_delta    → " win an award?"      (another piece!)
📄 content_block_stop     → "That text block is done!"
📊 message_delta          → "Here's the final info (stop_reason, usage)"
📦 message_stop           → "The whole message is done!"
```

| Event | When | What's in `data` |
| --- | --- | --- |
| `message_start` | Once, at start | Initial message object with `id`, `model`, `usage` (input tokens) |
| `content_block_start` | Start of each content block | Block type and index |
| `ping` | Periodically | Just a keepalive signal — ignore it |
| `content_block_delta` | Many times! | The actual text pieces: `delta.text` |
| `content_block_stop` | End of each content block | Block index |
| `message_delta` | Once, near end | `stop_reason` and final `usage` (output tokens) |
| `message_stop` | Once, at very end | Stream is complete |

## Summary

## Putting It All Together: Multi-Turn Conversation

> Remember: the API is **stateless**. For a conversation, you send the **full history** each time:

```json
{
  "model": "claude-sonnet-4-5",
  "max_tokens": 1024,
  "system": "You are a helpful math tutor.",
  "messages": [
    { "role": "user", "content": "What is 2+2?" },
    { "role": "assistant", "content": "2 + 2 = 4." },
    { "role": "user", "content": "Now multiply that by 3" },
    { "role": "assistant", "content": "4 × 3 = 12." },
    { "role": "user", "content": "And divide by 2?" }
  ]
}
```

Claude sees the entire conversation and understands context. It will respond: `"12 ÷ 2 = 6."`

## Quick Reference Cheat Sheet

### Required Headers

| Name | Value |
| --- | --- |
| `x-api-key` | `<your-key>` |
| `anthropic-version` | `2023-06-01` |
| `content-type` | `application/json` |

### Minimal Request Body

```json
{
  "model": "<model-name>",
  "max_tokens": 1024,
  "messages": [{ "role": "user", "content": "Your message" }]
}
```

### Streaming Event Order

```text
message_start → content_block_start → content_block_delta (×N) → content_block_stop → message_delta → message_stop
```

## Useful links

- API Reference: <https://docs.anthropic.com/en/api/messages>
- Streaming Docs: <https://docs.anthropic.com/en/api/messages-streaming>
- Python SDK: <https://github.com/anthropics/anthropic-sdk-python>
