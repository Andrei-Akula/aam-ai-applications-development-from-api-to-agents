# OpenAI Responses API

## About Responses API

*Estimated time: 2 minutes*

> The Responses API is **OpenAI's next-generation endpoint** for interacting with AI models. Released in **March 2025**, it's designed to be the successor to the Chat Completions API — more powerful, more flexible, and built for agentic workflows.

### The Core Idea

The contract is similar to Chat Completions, but with important differences:

- **YOU SEND:** An `input` (text string or list of messages) + optional `instructions`.
- **YOU GET:** A `response` object with an `output` array containing **typed items** (messages, tool calls, reasoning, etc.).

The key shift: instead of a single `message` in `choices[0]`, you get a rich `output` array where each item has a `type`, making it much easier to handle complex workflows like tool calls, reasoning chains, and multi-step agent loops.

## Request

*Estimated time: 5 minutes*

## How to Make a Request

### It's Still Just a REST Call!

The Responses API follows the same HTTP pattern: a POST request with a JSON body and an Authorization header.

```bash
curl --location 'https://api.openai.com/v1/responses' \
--header 'Authorization: Bearer {API_KEY}' \
--header 'Content-Type: application/json' \
--data '{
  "instructions": "Behave as a pirate!",
  "input": [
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
  "model": "gpt-5.2",
  "stream": false
}'
```

**URL:** `https://api.openai.com/v1/responses`

| Header | Value | Purpose |
| --- | --- | --- |
| `Content-Type` | `application/json` | Tells the server we're sending JSON |
| `Authorization` | `Bearer {API_KEY}` | Your API key for authentication |

### Request Body (JSON)

- `model` (required): Which AI model to use.
- `input` (required): The conversation. This is the equivalent of `messages` in Chat Completions, but **more flexible**. It accepts two formats:
  - **Simple string format:** You can pass a plain text string directly as `input`. The API treats it as a single user message. This is the simplest possible way to call the API.
  - **Messages array format:** Same structure as Chat Completions — an array of objects with `role` and `content`. Roles are the same: `user`, `assistant`, `developer` (replaces `system`).
- `instructions` (optional): System-level guidance. In Chat Completions, system instructions were embedded as a `system` role message inside the `messages` array. The Responses API separates them into a dedicated `instructions` field. This is equivalent to the system message but lives at the top level of the request. The model treats `instructions` as higher-priority guidance, similar to how the `system` role worked.
- `stream` (optional): Real-time streaming.
- `previous_response_id` (optional): Stateful conversations. This is the **biggest convenience** of the Responses API. Instead of resending the entire conversation history, you can pass the `id` of a previous response, and the API automatically includes all prior context.

  > 💡 This requires `store: true` (the default). The server stores the conversation and reconstructs context automatically. You no longer need to manage message history yourself.

You can still manage context manually by passing the full messages array in `input` — exactly like Chat Completions. Both approaches work.

- **Call 1:** Send `input: "What is Python?"` → get response with `id: "resp_abc123"`.
- **Call 2:** Send `input: "Give me an example"` + `previous_response_id: "resp_abc123"` → the model has full context.

| Value | Behavior |
| --- | --- |
| `true` (default) | Response is stored server-side, can be retrieved later, enables `previous_response_id`. |
| `false` | Response is not stored; stateless mode. |

## Non-Streaming Response

*Estimated time: 7 minutes*

When `stream` is `false` (or omitted), you receive the **complete response** as a single JSON object.

```json
{
  "id": "resp_0cbaf6232e38862b00698df3c3cf188196985e8e0831303276",
  "object": "response",
  "created_at": 1770910659,
  "status": "completed",
  "background": false,
  "billing": { "payer": "developer" },
  "completed_at": 1770910664,
  "error": null,
  "incomplete_details": null,
  "instructions": "Behave as a pirate!",
  "model": "gpt-5.2-2025-12-11",
  "output": [
    {
      "id": "msg_0cbaf6232e38862b00698df3c45ce08196bb6253da2c9bf112",
      "type": "message",
      "status": "completed",
      "content": [
        {
          "type": "output_text",
          "annotations": [],
          "logprobs": [],
          "text": "Arr, I can do a fair bit o’ work aboard this ship, matey. Here be a taste:..."
        }
      ],
      "role": "assistant"
    }
  ],
  "parallel_tool_calls": true,
  "previous_response_id": null,
  "reasoning": { "effort": "none", "summary": null },
  "store": true,
  "temperature": 1.0,
  "text": { "format": { "type": "text" }, "verbosity": "medium" },
  "tool_choice": "auto",
  "tools": [],
  "top_logprobs": 0,
  "top_p": 0.98,
  "truncation": "disabled",
  "usage": {
    "input_tokens": 48,
    "input_tokens_details": { "cached_tokens": 0 },
    "output_tokens": 198,
    "output_tokens_details": { "reasoning_tokens": 0 },
    "total_tokens": 246
  },
  "user": null,
  "metadata": {}
}
```

### Response Structure Overview

| Field | Type | Description |
| --- | --- | --- |
| `id` | string | Unique identifier (e.g. `"resp_abc123..."`) — use this for `previous_response_id` |
| `object` | string | Always `"response"` |
| `created_at` | number | Unix timestamp of when the response was created |
| `model` | string | The exact model version used |
| `status` | string | **The completion status** — this replaces `finish_reason` |
| `output` | array | **The model's output items** — this is the main content |
| `usage` | object | Token usage statistics |
| `error` | object/null | Error details if the response failed |
| `incomplete_details` | object/null | Why the response is incomplete (if `status` is `"incomplete"`) |
| `instructions` | string/null | The instructions you provided |
| `metadata` | object | Custom key-value metadata you attached |

### The `output` Array — Typed Items

```json
[
  {
    "id": "msg_0cbaf6232e38862b00698df3c45ce08196bb6253da2c9bf112",
    "type": "message",
    "status": "completed",
    "content": [
      {
        "type": "output_text",
        "annotations": [],
        "logprobs": [],
        "text": "Arr, I can do a fair bit o’ work aboard this ship, matey. Here be a taste:..."
      }
    ],
    "role": "assistant"
  }
]
```

This is the **biggest structural difference** from Chat Completions. Instead of `choices[0].message`, you get an array of **typed items**. Each item has a `type` field that tells you what it is.

For a simple text response, the output array typically contains one item — a message:

| Field | Value | Description |
| --- | --- | --- |
| `id` | string | Unique ID of this output item |
| `type` | `"message"` | The type of item |
| `role` | `"assistant"` | Always assistant for model output |
| `status` | `"completed"` | Status of this specific item |
| `content` | array | The content parts of the message |

The `content` array inside the message contains content parts, each with its own type:

| Field | Value | Description |
| --- | --- | --- |
| `type` | `"output_text"` | The type of content part |
| `text` | string | **The actual response text** — this is what you want! |
| `annotations` | array | Citations, file references, etc. |

### How to get the answer

- **Quick way:** Read the top-level `output_text` field — this is a convenience helper that concatenates all text from all message items.
- **Detailed way:** Navigate to `output[N].content[0].text` where the item has `type: "message"`.

> 💡 The `output_text` helper is the Responses API equivalent of `choices[0].message.content`. For simple text responses, just use `output_text`.

### When Output Contains Multiple Items

For reasoning models the `output` array may contain **multiple items**:

| Item Type | What It Is |
| --- | --- |
| `"reasoning"` | The model's chain-of-thought (reasoning tokens). Contains a `summary` field with human-readable reasoning summaries. |
| `"message"` | The assistant's actual response to the user. Contains the text you display. |
| `"function_call"` | A request to call one of your custom functions. |
| `"web_search_call"` | A call to the built-in web search tool. |
| `"file_search_call"` | A call to the built-in file search tool. |
| `"code_interpreter_call"` | A call to the built-in code interpreter. |
| `"mcp_call"` | A call to an MCP (Model Context Protocol) server. |

For a typical non-reasoning model, you'll just see a single `"message"` item. For reasoning models, you'll see a `"reasoning"` item followed by a `"message"` item.

### `status` — Did the Response Complete?

The Responses API uses a `status` field instead of `finish_reason`:

| Value | Meaning | Action |
| --- | --- | --- |
| `"completed"` | The model finished naturally ✅ | All good, use the response |
| `"incomplete"` | The model was cut off ⚠️ | Check `incomplete_details.reason` for why |
| `"failed"` | An error occurred ❌ | Check the `error` field |
| `"in_progress"` | Still generating (background mode) | Poll or wait |
| `"cancelled"` | You cancelled the response | — |

### `usage` — Token Counting (Your Bill!)

```json
{
  "input_tokens": 48,
  "input_tokens_details": { "cached_tokens": 0 },
  "output_tokens": 198,
  "output_tokens_details": { "reasoning_tokens": 0 },
  "total_tokens": 246
}
```

| Field | What It Counts |
| --- | --- |
| `input_tokens` | Tokens in your input (renamed from `prompt_tokens`) |
| `output_tokens` | Tokens in the model's response (renamed from `completion_tokens`) |
| `total_tokens` | `input_tokens + output_tokens` |
| `output_tokens_details.reasoning_tokens` | How many output tokens were used for reasoning (for reasoning models) |
| `input_tokens_details.cached_tokens` | How many input tokens were served from cache (cheaper!) |

> 💰 **Billing works the same way** — you pay per token, with different rates for input vs. output. The `reasoning_tokens` sub-field helps you understand costs when using reasoning models, since reasoning tokens are billed as output tokens.

### Parsing Summary (Non-Streaming)

1. **Get the answer:** Read `output_text` (or navigate `output[N].content[0].text`).
2. **Check completeness:** Verify `status` is `"completed"`.
3. **If incomplete:** Read `incomplete_details.reason` to understand why.
4. **Track costs:** Read `usage.input_tokens`, `usage.output_tokens`, and `usage.total_tokens`.
5. **Save the ID:** Store `id` to use as `previous_response_id` for follow-up conversations.
6. **Log metadata:** Save `id` and `model` for debugging.

## Streaming Response

*Estimated time: 7 minutes*

### Why Streaming?

Same reason as with Chat Completions — without streaming, you wait for the **entire** response before seeing anything. With streaming, tokens appear **as they are generated**.

The first token typically arrives in **under 1 second** vs. potentially 10–30 seconds for a full response.

### How to Enable Streaming

Set `"stream": true` in your request body. Everything else stays the same.

### What You Receive: Typed Server-Sent Events

Responses API streaming differs significantly from Chat Completions streaming.

- **Chat Completions streaming:** Every chunk has the same structure (`chat.completion.chunk`) with `delta.content` — you just concatenate text pieces.
- **Responses API streaming:** Each event has a **specific type** that tells you exactly what happened. Events are **semantic** — they describe lifecycle stages rather than raw chunks.

The format uses standard SSE with two lines per event:

```text
event: <event_type>
data: <JSON payload>
```

This is followed by a blank line.

### Key Streaming Events for Text Responses

For a simple text response, you'll see these events in order:

| Event Type | When | What It Contains |
| --- | --- | --- |
| `response.created` | First event | The full response object with `status: "in_progress"` and empty `output` |
| `response.in_progress` | Immediately after | Same response object, confirming processing has started |
| `response.output_item.added` | New output item starts | The item being added (e.g., a message item with `type: "message"`) |
| `response.content_part.added` | New content part starts | The content part being added (e.g., `type: "output_text"`) |
| `response.output_text.delta` | **Many of these** | The incremental text — `delta` field contains the new text piece 🔑 |
| `response.output_text.done` | Text part complete | The full text of the completed content part |
| `response.content_part.done` | Content part complete | The completed content part object |
| `response.output_item.done` | Output item complete | The completed output item (message) |
| `response.completed` | Last event | The full response object with `status: "completed"`, `usage`, everything |

### The Event You Care About Most: `response.output_text.delta`

For building a real-time typing effect, the event you need to listen for is `response.output_text.delta`. Its payload contains:

| Field | Description |
| --- | --- |
| `type` | Always `"response.output_text.delta"` |
| `delta` | **The new text piece** — concatenate these to build the full response |
| `output_index` | Which output item this belongs to (usually 0) |
| `content_index` | Which content part within the item (usually 0) |
| `item_id` | The ID of the output item |
| `sequence_number` | Order number for this event |

> 💡 The `delta` field is the Responses API equivalent of `choices[0].delta.content` in Chat Completions streaming. Same concept, cleaner packaging.

### Streaming Comparison

| Aspect | Chat Completions Streaming | Responses API Streaming |
| --- | --- | --- |
| Event format | `data: {JSON}` (all same structure) | `event: <type>` + `data: {JSON}` (typed) |
| Text content | `choices[0].delta.content` | `delta` field on `response.output_text.delta` events |
| End signal | `data: [DONE]` | `response.completed` event |
| Completion check | Last chunk has `finish_reason: "stop"` | `response.completed` event contains full response with `status` |
| Usage data | Optional via `stream_options` | Included in the `response.completed` event automatically |
| Event types | One generic chunk type | 20+ specific event types for different lifecycle stages |

### How to Parse Streaming Responses

1. **Read the HTTP response as a stream** (line by line).
2. **For each pair of lines**, read the `event:` line to get the event type and the `data:` line to get the JSON payload.
3. **If the event type is `response.output_text.delta`**, extract the `delta` field — this is the new text piece. Append it to your buffer and display it.
4. **If the event type is `response.completed`**, the stream is done. The `data` contains the full response object with `status`, `usage`, and everything else.
5. **If the event type is `response.failed`**, handle the error from the response's `error` field.
6. **Ignore other events** unless you need them for advanced features (tool calls, reasoning, etc.).

> 💡 **Compared to Chat Completions:** You no longer need to check for `data: [DONE]` or handle the `null` finish_reason. The typed events make parsing more explicit and less error-prone.

### Streaming with Reasoning Models

When using reasoning models (o3, o4-mini), you'll also see reasoning-related events:

| Event Type | What It Contains |
| --- | --- |
| `response.reasoning_summary_text.delta` | Incremental reasoning summary text |
| `response.reasoning_summary_text.done` | Complete reasoning summary |

These appear **before** the `response.output_text.delta` events, since the model reasons first, then generates the response.

## Summary

*Estimated time: 3 minutes*

### Common Mistakes to Avoid

| Mistake | What Happens | Fix |
| --- | --- | --- |
| Using `messages` instead of `input` | `400 Bad Request` | The field is called `input` in the Responses API |
| Using `system` role instead of `developer` | May cause errors | Use `developer` role or the `instructions` field |
| Using `response_format` for structured outputs | Unknown parameter error | Use `text.format` instead (renamed in Responses API) |
| Using `max_completion_tokens` instead of `max_output_tokens` | Parameter not recognized | Renamed to `max_output_tokens` |
| Checking `finish_reason` on the response | Field doesn't exist | Check `status` instead (`"completed"`, `"incomplete"`, `"failed"`) |
| Reading `choices[0].message.content` | Field doesn't exist | Use `output_text` or navigate `output[0].content[0].text` |
| Expecting `data: [DONE]` in streaming | Missing the end of stream | Listen for the `response.completed` event instead |
| Forgetting to pass back reasoning items | Degraded performance in multi-turn | When manually managing context, include reasoning items from `output` in subsequent `input` |
| Setting `store: false` with `previous_response_id` | Can't chain responses | `previous_response_id` requires `store: true` (the default) |

## Responses API vs. Chat Completions — Key Differences

| Aspect | Chat Completions | Responses API |
| --- | --- | --- |
| Endpoint | `/v1/chat/completions` | `/v1/responses` |
| Input | `messages` array (required) | `input` — string or messages array |
| System prompt | `system` role in messages | Separate `instructions` field |
| Output | `choices[0].message.content` | `output` array of typed items |
| Conversation state | Manual (resend all messages) | `previous_response_id` (server-side) or manual |
| Completion check | `finish_reason: "stop"` | `status: "completed"` |
| Token usage | `usage.prompt_tokens` | `usage.input_tokens` |
| Streaming protocol | `data: {JSON}` chunks, `data: [DONE]` | Typed SSE events like `response.output_text.delta` |
| Built-in tools | None | `web_search`, `file_search`, `code_interpreter`, MCP |
| Multiple outputs | `n` parameter (multiple choices) | Removed — always one generation |
| Storage | Not stored by default (legacy accounts) | Stored by default (`store: true`) |

> 💡 **Key Takeaway:** The Responses API is not a breaking change from Chat Completions. Simple message inputs are compatible — you can often just change the endpoint and adjust how you read the output. OpenAI has confirmed Chat Completions will be supported indefinitely, so both APIs coexist.

## Useful links

<https://developers.openai.com/api/reference/resources/responses/methods/create>
