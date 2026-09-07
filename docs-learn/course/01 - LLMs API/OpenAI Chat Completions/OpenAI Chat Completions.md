# OpenAI Chat Completions

## About OpenAI API

*Estimated time: 3 minutes*

> OpenAI played a pivotal role in opening the door to global AI adoption. They were among the first to provide a comprehensive and practical API specification, the Chat Completions API, which has since become a de facto industry standard.

### A Brief History

| Year | What Happened |
| --- | --- |
| 2020 | OpenAI launches the original **Completions API** (`/v1/completions`). It was simple: send a text prompt, get text back. No roles, no conversation structure. |
| March 2023 | OpenAI introduces the **Chat Completions API** (`/v1/chat/completions`) alongside GPT-3.5-turbo and GPT-4. The key innovation: **messages with roles** (system, user, assistant), designed for multi-turn conversations. |
| 2023–2025 | Chat Completions becomes the **de facto industry standard**. Every major provider adopts the same format. |
| March 2025 | OpenAI introduces the newer **Responses API** (`/v1/responses`) for agentic workflows, but confirms Chat Completions **will be supported indefinitely**. |

### Why did OpenAI Chat Completions Specification become the industry standard?

Many model providers (xAI with Grok, DeepSeek, Qwen by Alibaba) now offer OpenAI-compatible API endpoints, and open-source models like Llama can be served through compatible interfaces using tools such as vLLM and Ollama. Vendor-agnostic frameworks and platforms (DIAL, LangChain, LiteLLM, etc.) have also adopted it as their primary integration format.

The reason for this widespread adoption is straightforward: there is no need to reinvent the wheel. Building a new specification from scratch would require significant investment, while the OpenAI Chat Completions format already covers most of what providers need. It has become the gold standard, like a common language across the AI ecosystem.

> 💡 **Key Takeaway:** Understanding the Chat Completions API is not just about OpenAI — it's about understanding the **universal language** for talking to LLMs.

## Request

*Estimated time: 5 minutes*

> The Chat Completions API is **OpenAI's HTTP endpoint** for having conversations with AI models like GPT-4o, GPT-4.1, and others. You send a **list of messages** (a conversation), and the model sends back a **reply**, just like texting with a very smart assistant.

### The Core Idea

Think of it as a very simple contract:

- **YOU SEND:** "Here is a conversation so far..." (list of messages)
- **YOU GET:** "Here is the assistant's next reply..." (a completion)

That's it. The entire power of ChatGPT-level AI distilled into a single REST API call.

## How to Make a Request

### It's just a REST call!

At its core, calling the Chat Completions API is a simple HTTP POST request with a JSON body. No special SDK required; you can use `curl`, Python `requests`, or any HTTP client.

```bash
curl --location 'https://api.openai.com/v1/chat/completions' \
--header 'Authorization: Bearer {API_KEY}' \
--header 'Content-Type: application/json' \
--data '{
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
  "model": "gpt-5.2",
  "stream": false
}'
```

**URL:** `https://api.openai.com/v1/chat/completions`

### Headers

| Header | Value | Purpose |
| --- | --- | --- |
| `Content-Type` | `application/json` | Tells the server we're sending JSON |
| `Authorization` | `Bearer {API Key}` | Your API key for authentication |

### The Request Body (JSON)

This is where all the magic happens. The body is a JSON object with the following fields:

- `model` (required): Which AI model to use.
- `messages` (required): The conversation. This is the **heart of the API**. Messages is an array of **objects**, where each object represents one message in the conversation.
- Each message has two fields: `role` and `content`.

  | Role | Who | Purpose | Example |
  | --- | --- | --- | --- |
  | `system` | The developer (you) | Sets the behavior, personality, and rules for the AI. The AI follows these instructions throughout the conversation. | "You are a helpful coding assistant. Be concise." |
  | `user` | The end user | The human's questions or requests | "What is a REST API?" |
  | `assistant` | The AI model | Previous AI responses (for multi-turn conversations) | "A REST API is..." |

  - `content` — What they said (the actual text of the message).

- `stream`:

  | Value | Behavior |
  | --- | --- |
  | `false` (default) | Wait for the complete response, then return it all at once. |
  | `true` | Stream the response token-by-token as it's generated (like ChatGPT's typing effect). |

### How multi-turn conversation works

The model has **no memory between API calls**. To have a multi-turn conversation, you must send the **entire conversation history** every time:

- **Call 1:** `[system, user]` → assistant replies
- **Call 2:** `[system, user, assistant, user]` → assistant replies
- **Call 3:** `[system, user, assistant, user, assistant, user]` → assistant replies

> 🚨 **The model doesn't "remember". You are providing context by resending messages each time.** 🚨

## Non-Streaming Response

*Estimated time: 5 minutes*

When `stream` is `false` (or omitted), you receive the **complete response** as a single JSON object.

```json
{
  "id": "chatcmpl-D8Rh63IK4FYPHYaN8NeEW0Xdy2645",
  "object": "chat.completion",
  "created": 1770905452,
  "model": "gpt-5.2-2025-12-11",
  "choices": [
    {
      "index": 0,
      "message": {
        "role": "assistant",
        "content": "I can help with a lot of things, including:\n\n- **Answer questions & explain concepts** ...",
        "refusal": null,
        "annotations": []
      },
      "finish_reason": "stop"
    }
  ],
  "usage": {
    "prompt_tokens": 38,
    "completion_tokens": 204,
    "total_tokens": 242,
    "prompt_tokens_details": {
      "cached_tokens": 0,
      "audio_tokens": 0
    },
    "completion_tokens_details": {
      "reasoning_tokens": 0,
      "audio_tokens": 0,
      "accepted_prediction_tokens": 0,
      "rejected_prediction_tokens": 0
    }
  },
  "service_tier": "default",
  "system_fingerprint": null
}
```

### Response Structure Overview

The response JSON has these top-level fields:

| Field | Type | Description |
| --- | --- | --- |
| `id` | string | Unique identifier for this completion (useful for logging/debugging) |
| `object` | string | Always `"chat.completion"` for non-streaming responses |
| `created` | integer | Unix timestamp of when the response was generated |
| `model` | string | The exact model version that generated the response (may include date snapshot like `gpt-4.1-2025-04-14`) |
| `choices` | array | The model's response(s). Usually contains 1 item. |
| `usage` | object | Token usage statistics — **critical for cost tracking** |

### The `choices` Array

```json
{
  "index": 0,
  "message": {
    "role": "assistant",
    "content": "I can help with a lot of things, including:\n\n- **Answer questions & explain concepts** ...",
    "refusal": null,
    "annotations": []
  },
  "finish_reason": "stop"
}
```

This is where the actual answer lives. It's an array containing the model's response(s).

**Why is it called "choices"?** — we will cover it in the next section 😉

Each choice contains:

| Field | Description |
| --- | --- |
| `index` | The position of this choice (0, 1, 2...) |
| `message.role` | Always `"assistant"` |
| `message.content` | **The actual response text** — this is what you want! |
| `finish_reason` | Why the model stopped generating; we will cover it in the next section as well. |

**How to get the answer:** Access `choices[0].message.content`; that's the text you'll display to the user.

### `finish_reason` — Why Did the Model Stop?

| Value | Meaning | Action |
| --- | --- | --- |
| `"stop"` | The model finished naturally (complete response) ✅ | All good, use the response |
| `"length"` | The model hit the `max_completion_tokens` limit (response was **cut off**) ⚠️ | Increase `max_completion_tokens` or make another request |
| `"content_filter"` | The response was blocked by content safety filters | Modify your prompt |
| `"tool_calls"` | The model wants to call a function/tool | Handle the tool call (advanced topic) |

### `usage` — Token Counting (Your Bill!)

```json
{
  "prompt_tokens": 38,
  "completion_tokens": 204,
  "total_tokens": 242,
  "prompt_tokens_details": {
    "cached_tokens": 0,
    "audio_tokens": 0
  },
  "completion_tokens_details": {
    "reasoning_tokens": 0,
    "audio_tokens": 0,
    "accepted_prediction_tokens": 0,
    "rejected_prediction_tokens": 0
  }
}
```

| Field | What It Counts |
| --- | --- |
| `prompt_tokens` | Tokens in your input (all messages combined) |
| `completion_tokens` | Tokens in the model's response |
| `total_tokens` | `prompt_tokens + completion_tokens` |

> 💰 **This is how you're billed.** OpenAI charges per token, with different rates for input vs. output tokens. Always monitor this field to track costs.

### Parsing Summary (Non-Streaming)

When you receive the response, here's what to do:

1. **Get the answer:** Read `choices[0].message.content`.
2. **Check completeness:** Verify `choices[0].finish_reason` is `"stop"`.
3. **Track costs:** Read `usage.prompt_tokens`, `usage.completion_tokens`, and `usage.total_tokens`.
4. **Log metadata:** Save `id` and `model` for debugging.

## Streaming Response

*Estimated time: 5 minutes*

### Why Streaming?

Without streaming, you wait for the **entire** response to be generated before seeing anything. For long responses, this can mean **10–30 seconds** of staring at a blank screen.

With streaming, you see tokens **as they are generated**, just like the "typing" effect in ChatGPT. The first token typically arrives in **under 1 second**.

|  | Without Streaming | With Streaming |
| --- | --- | --- |
| User experience | Wait 15 sec → see full answer | See words appear immediately |
| Time to first token | Equal to total generation time | < 1 second |
| Best for | Background processing, batch jobs | Chat interfaces, real-time UX |

### How to Enable Streaming

Set `"stream": true` in your request body. Everything else stays the same.

To also receive token usage statistics in streaming mode, add `"stream_options": {"include_usage": true}`.

```json
{
  "messages": [...],
  "model": "gpt-5.2",
  "stream": true,
  "stream_options": {
    "include_usage": true
  }
}
```

### What You Receive: Server-Sent Events (SSE)

Instead of a single JSON response, you receive a **stream of events** using the **Server-Sent Events (SSE)** protocol. This is a standard web technology for server-to-client streaming over HTTP.

Each event is a text line starting with `data:` followed by a JSON object. Events are separated by blank lines. The stream ends with a special line: `data: [DONE]`.

```text
{"id":"chatcmpl-123","object":"chat.completion.chunk","created":1694268190,"model":"gpt-5","system_fingerprint":"fp_44709d6fcb","choices":[{"index":0,"delta":{"role":"assistant","content":""},"logprobs":null,"finish_reason":null}]}

{"id":"chatcmpl-123","object":"chat.completion.chunk","created":1694268190,"model":"gpt-4","system_fingerprint":"fp_44709d6fcb","choices":[{"index":0,"delta":{"content":"Hello"},"logprobs":null,"finish_reason":null}]}

....

{"id":"chatcmpl-123","object":"chat.completion.chunk","created":1694268190,"model":"gpt-5","system_fingerprint":"fp_44709d6fcb","choices":[{"index":0,"delta":{},"logprobs":null,"finish_reason":"stop"}]}

data: [DONE]
```

### Anatomy of a Streaming Chunk

Each chunk is a JSON object with a structure very similar to the non-streaming response, but with key differences:

| Aspect | Non-Streaming | Streaming Chunk |
| --- | --- | --- |
| `object` field | `"chat.completion"` | `"chat.completion.chunk"` |
| Content field | `message` (complete text) | `delta` (incremental piece) |
| How content arrives | All at once | Token by token |
| `finish_reason` | Set on the response | `null` until the very last chunk, then `"stop"` |
| End signal | Response body ends | Special `data: [DONE]` line |

The key concept: `delta` instead of `message`. Each chunk's `choices[0].delta.content` contains just a tiny piece of text (usually one or a few tokens). You concatenate all of them to build the full response.

### The Three Phases of a Stream

**Phase 1 — First chunk (role announcement):** The first chunk announces the role. `delta` contains `{"role": "assistant", "content": ""}`. Content is empty — it's just saying "I'm about to respond."

**Phase 2 — Content chunks (the actual text, many of these):** Each subsequent chunk has `delta` containing `{"content": "some text"}`. These arrive one by one, each with a small piece of text. You print/display each piece as it arrives for the real-time typing effect.

**Phase 3 — Final chunk + DONE signal:** The last data chunk has an empty `delta` (`{}`) and `finish_reason` set to `"stop"`. Then the stream sends `data: [DONE]` to signal the end.

### How to Parse Streaming Responses

The algorithm for parsing a stream is:

1. **Read the HTTP response as a stream** (line by line, not all at once).
2. **For each line**, check if it starts with `data:`.
3. **If the data is `[DONE]`**, stop — the stream is complete.
4. **Otherwise, parse the JSON** from the data.
5. **Extract** `choices[0].delta.content` — this is the new text piece.
6. **Append it to your buffer** and display it to the user.
7. **Repeat until `[DONE]`**.

> ⚠️ **Important:** Always check for `data: [DONE]` before trying to parse JSON, otherwise you'll get a parse error.

## Summary

1. It is a simple REST API.
2. The model doesn't "remember" conversations. You are providing context by resending messages each time.

### Common Mistakes to Avoid

| Mistake | What Happens | Fix |
| --- | --- | --- |
| Forgetting the `Authorization` header | `401 Unauthorized` | Add `Bearer YOUR_KEY` |
| Using `"message"` instead of `"messages"` | `400 Bad Request` | It is always `messages` (plural, array) |
| Not sending conversation history | Model "forgets" context | Resend all previous messages each call |
| Ignoring `finish_reason: "length"` | Truncated answers | Increase `max_completion_tokens` |
| Exposing API key in frontend | Key stolen, bill explodes | Keep key server-side only |
| Not handling streaming `[DONE]` | JSON parse error | Check for `[DONE]` before parsing |

## Useful links

<https://developers.openai.com/api/reference/resources/chat/subresources/completions/methods/create>
