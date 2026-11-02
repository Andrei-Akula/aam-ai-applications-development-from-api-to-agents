# Agents

## About Agent

**Duration:** 2 minutes

> **Note:** In this section, we will explore the most common pattern, "Tool use pattern".

### What is an AI Agent?

An AI Agent is an AI system designed to **autonomously achieve goals** through:

- **Planning** — Breaking down complex tasks into steps
- **Reasoning** — Making logical decisions based on available information
- **Taking Actions** — Executing specific operations using tools
- **Environment Interaction** — Responding to changing conditions
- **Learning from Experience** — Improving performance over time

#### Key Characteristics

- **Autonomy:** Can operate independently without constant human intervention
- **Tool Usage:** Can call external functions and APIs
- **Context Awareness:** Maintains conversation history and state
- **Goal-Oriented:** Works toward specific objectives

---

## How AI Agents Work?

**Duration:** 5 minutes

AI Agents work through a cycle of:

1. **Receive user request**
2. **Analyze available tools**
3. **Plan tool usage**
4. **Execute tool calls**
5. **Process results**
6. **Provide final response**

> **What are these tools, and where does an Agent take them?**

Before we answer this question, we need to name important keywords here:

1. Agent
2. Tools
3. Orchestration model

| Agent | Tools | Orchestration model |
| --- | --- | --- |
| In general, it's our application that has some tools and control over them, and can call an orchestration model (LLM). | Some functions that apply some input and provide some output. | The heart of the Agent flow. The orchestration model's main task is to handle user requests, and it can "orchestrate" tools to achieve that. It doesn't own any tools itself, but as a part of the Agent system, it knows that it can call/use some tools within the Agent to handle user requests. |

### Communication Flow Example

An agent gives the orchestration model its available tools:

```text
Agent → "You are an Agent that can use such tools {tools} to handle user request"
      → Orchestration model: gpt-4o
```

The orchestration model acknowledges the tools:

```text
Orchestration model: gpt-4o → "Got it, I will call these tools when I need them" → Agent
```

### Detailed Communication Flow: Birdhouse Building Agent

Example setup:

```text
system: "You are Birdhouse Building Agent."
user: "Build birdhouse for 3 birds"
tools: saw, hammer, screwdriver, screws, boards
```

The orchestration model (`gpt-4o`) determines the required steps:

1. “Got it. To build a birdhouse, I need to saw the board in size, then attach it with screws.”
2. It invokes the necessary tools.
3. The tools return: “Here are 6 boards in size, and screws for them”.
4. The orchestration model returns: “Here is your birdhouse!”

---

## Tool Use Agentic Pattern

This pattern we will implement in a practical task and it is commonly used nowadays.

The diagram describes the following flow:

1. **Get Schemas** — The agent gets the schemas for its available tools.
2. **Send request to the orchestration model** — Send the user message together with all tool schemas, then get a response from the LLM.
3. **Check whether tool calls are present.**
   - If **no**, continue to step 4 and return the assistant message to the user.
   - If **yes**, continue to the tool-execution step.
4. **Call tools and save results** — Call the selected tools and save the tool responses to message history.
5. **Make a recursive call with history** — Send the updated message history to the orchestration model and repeat the process.

The available tools may invoke external systems such as web search or a user service.

---

## Tool Description

**Duration:** 1 minute

A tool is supplied to the model as a function definition with a name, description, and JSON Schema for its parameters.

```json
{
  "messages": [...],
  "tools": [
    {
      "function": {
        "name": "function_name",
        "description": "What this tool does",
        "parameters": {
          "type": "object",
          "properties": {
            "param_name": {
              "type": "string|integer|boolean",
              "description": "Parameter description"
            }
          },
          "required": ["param_name"]
        }
      }
    }
  ]
}
```

| `name` | `description` | `parameters` |
| --- | --- | --- |
| Self-descriptive name of the tool | Description that will help the Orchestration model to understand when this tool should be used | [JSON Schema](https://json-schema.org/) of the parameters that the tool is expecting as input |

---

## Request Configuration and Response Flow

**Duration:** 5 minutes

### 1st Request

Headers:

```text
"Content-Type": "application/json"
Api-Key: {YOUR_API_KEY}
```

Request body:

```json
{
  "messages": [
    {
      "role": "user",
      "content": "What is the weather in Kyiv now?"
    }
  ],
  "tools": [
    {
      "function": {
        "name": "web_search_tool",
        "description": "Performs search in the WEB.",
        "parameters": {
          "type": "object",
          "properties": {
            "request": {
              "type": "string",
              "description": "The search query or question to search for on the web"
            }
          },
          "required": ["request"]
        }
      }
    }
  ]
}
```

### Response from the Orchestration Model on the 1st Request

```json
{
  "finish_reason": "tool_calls",
  "index": 0,
  "logprobs": null,
  "message": {
    "content": null,
    "refusal": null,
    "role": "assistant",
    "annotations": [],
    "tool_calls": [
      {
        "id": "call_JPC4Weswva2QABkEexX2fD5u",
        "function": {
          "name": "web_search_tool",
          "arguments": "{\"request\":\"What is the weather in Kyiv now?\"}"
        },
        "type": "function"
      }
    ]
  }
}
```

| `finish_reason` | `content` | `tool_calls` | `tool_call id` | `function name` | `function arguments` |
| --- | --- | --- | --- | --- | --- |
| Indicates why the Model has stopped generating: `stop`, `length`, `content_filter`, `tool_calls` | Some models can provide the `content` as `null` when calling tools | An array with tool calls from the orchestration model that will help it handle 1st request | This `id` will be used later in the tool message (response to this particular tool call). Pay attention that this `id` is important for the Model, and the model will match the tool call with the tool message by this `id`. | The name of the tool that the Model is trying to call to handle the request. | JSON with arguments for tool call. This JSON follows the JSON Schema that we provided in the request to the Model. |

When we got the response with tool calls from the Orchestration model, we are handling these tool calls on the level of our application, and then we provide tool messages with the results of tool executions.

### Request with Tool Call Results

```json
{
  "messages": [
    {
      "role": "user",
      "content": "What is the weather in Kyiv now?"
    },
    {
      "role": "assistant",
      "content": null,
      "tool_calls": [
        {
          "id": "call_JPC4Weswva2QABkEexX2fD5u",
          "function": {
            "name": "web_search_tool",
            "arguments": "{\"request\":\"What is the weather in Kyiv now?\"}"
          },
          "type": "function"
        }
      ]
    },
    {
      "role": "tool",
      "content": "As of 3:31 PM in Kyiv, the weather is partly cloudy with a temperature of 18C/65F...",
      "tool_call_id": "call_JPC4Weswva2QABkEexX2fD5u",
      "name": "web_search_tool"
    }
  ],
  "tools": [
    {
      "function": {
        "name": "web_search_tool",
        "description": "Performs seaech in the WEB.",
        "parameters": {
          "type": "object",
          "properties": {
            "request": {
              "type": "string",
              "description": "The search query or question to search for on the web"
            }
          },
          "required": ["request"]
        }
      }
    }
  ]
}
```

1. **Tool Call ID Matching:** Always include the `tool_call_id` in tool response messages that matches the assistant's tool call `id`. Missing tool responses will trigger model errors indicating expected but missing tool call responses.
2. **REST API Stateless Nature:** The model doesn't persist conversation state between requests. You can modify `tool_call_id` value, but ensure consistency between assistant tool calls and corresponding tool response messages within the same request (change assistant tool call `id` as well).
3. **Tools Definition Required:** Include the complete tools list with every request since the model treats each request independently without memory of previous interactions.

### Final Response from the Orchestration Model

```json
{
  "finish_reason": "stop",
  "index": 0,
  "logprobs": null,
  "message": {
    "content": "Currently, in Kyiv, the weather is partly cloudy with a temperature of 18C/65F...",
    "role": "assistant",
    "annotations": []
  }
}
```

We can identify this message as final from the Model since we don't have any tool calls.

---

## Summary

**Duration:** 1 minute

### What to read?

- Tool Use Agent Pattern
- Short article about the most common Agentic patterns
- Agentic Design Patterns: A Hands-On Guide to Building Intelligent Systems

> These materials are optional.

### Key Takeaways

- AI Agents extend LLMs with tool-using capabilities.
- Implementation uses standard REST APIs.
- Tool design is crucial for agent effectiveness.
- Proper error handling and conversation management are essential.
