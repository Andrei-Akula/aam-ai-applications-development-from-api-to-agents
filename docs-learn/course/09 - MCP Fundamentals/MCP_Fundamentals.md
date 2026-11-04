# MCP Fundamentals

Transcribed from the 12 screenshots in this folder, in screenshot order. Diagrams are recreated as Mermaid diagrams; decorative icons and page chrome are omitted. The screenshots show several link labels but not their destinations, so their text is preserved without inventing URLs.

## Introduction

*4 minutes*

As large language models became more capable, a new challenge emerged: how do you connect them to the real world in a reliable, scalable way? Each team building an AI-powered application had to reinvent the wheel, writing custom integrations for databases, APIs, file systems, and external services. The result was fragmented, hard to maintain, and not reusable across different models or platforms.

**MCP (Model Context Protocol)** was created to solve exactly this problem. It defines a unified, open standard for how LLMs communicate with external tools, data sources, and resources, so integrations built once can work anywhere MCP is supported.

**Why MCP matters:**

- **Standardization:** one protocol to connect any LLM to any tool, instead of dozens of one-off integrations
- **Reusability:** MCP Servers built by the community can be plugged into your application without modification
- **Separation of concerns:** tool logic lives in the MCP Server, keeping your AI application clean and focused
- **Security and control:** the protocol defines clear boundaries between the model, the client, and the tools it can access
- **Ecosystem growth:** a rapidly expanding library of ready-made MCP Servers covers databases, search engines, code interpreters, cloud services, and more

Today, MCP has become the **de facto standard protocol** for supplying LLMs with tools and resources. It is supported by major AI platforms, frameworks, and model providers, making it an essential concept for any developer building production-grade AI-powered applications.

## What is MCP?

*3 minutes*

> MCP (Model Context Protocol) is an open-source protocol that enables AI-powered applications to connect to external data sources and tools. It acts as a standardized interface between AI applications and various services.
>
> Read more *(link shown in the screenshot; destination not visible).*

**Structure:**

```mermaid
flowchart LR
    H["HOST: Agent, IDE, AI-powered app"]
    C1["MCP Client 1"]
    C2["MCP Client 2"]
    S1["MCP Server 1"]
    S2["MCP Server 2"]
    H --- C1
    H --- C2
    C1 <-->|"MCP / Model Context Protocol"| S1
    C2 <-->|"MCP / Model Context Protocol"| S2
```

| HOST | MCP Clients | Protocol | MCP Servers |
| --- | --- | --- | --- |
| Programs like Claude Desktop, IDEs, or AI tools that want to access data through MCP | Protocol clients on the HOST side that maintain 1:1 connections with servers | An open protocol that standardizes how applications provide context to LLMs | Lightweight programs that each expose specific capabilities through the standardized Model Context Protocol |

The second structure diagram shows the same host connecting through separate MCP clients and servers to three backends:

```mermaid
flowchart LR
    H["HOST: Agent, IDE, AI-powered app"]

    subgraph SQL_path["SQL DB"]
        direction LR
        CSQL["SQL DB MCP Client"] <-->|"MCP"| SSQL["SQL DB MCP Server"]
        SSQL <-->|"TCP"| SQL[("SQL DB")]
    end

    subgraph Redis_path["Redis"]
        direction LR
        CR["Redis MCP Client"] <-->|"MCP"| SR["Redis MCP Server"]
        SR <-->|"TCP"| Redis[("Redis")]
    end

    subgraph UMS_path["Users Management Service"]
        direction LR
        CU["UMS MCP Client"] <-->|"MCP"| SU["UMS MCP Server"]
        SU <-->|"REST"| U["Users Management Service API"]
    end

    H --- CSQL
    H --- CR
    H --- CU
```

The Users Management Service (UMS) API in this diagram exposes:

| Method | Operation |
| --- | --- |
| POST | `add_user(user)` |
| GET | `get_user(id)` |
| DELETE | `delete_user(id)` |
| PUT | `upd_user(id, user)` |
| GET | `search(args...)` |

In the picture above, we can see that a HOST connects via different MCP clients to different MCP Servers that are also connected to SQL DB, Redis, and UMS (Users Management Service).

### Protocol

> Model Context Protocol is built on top of the JSON-RPC protocol and standardizes the communication between MCP Clients and MCP Servers.
>
> We will take a deep dive into its implementation in the next section.

## MCP Server

*4 minutes*

We mentioned above that the MCP Server is a program that exposes 'some capabilities' standardized with Model Context Protocol. The value of MCP is that you can create an MCP Server that will work as an adapter to YOUR application and allow LLMs to communicate with YOUR application via this adapter by MCP.

**Samples of MCP Servers:**

```mermaid
flowchart LR
    SSQL["SQL DB MCP Server"] <-->|"TCP"| SQL[("SQL DB")]
    SR["Redis MCP Server"] <-->|"TCP"| Redis[("Redis")]
    SU["UMS MCP Server"] <-->|"REST"| U["Users Management Service API"]
    SC["MCP Server with custom logic"]
```

The UMS API in this example has the five operations listed above: `POST: add_user(user)`, `GET: get_user(id)`, `DELETE: delete_user(id)`, `PUT: upd_user(id, user)`, and `GET: search(args...)`.

### Features of MCP Server

```mermaid
flowchart LR
    subgraph Server["UMS MCP Server"]
        Tools["Tools"]
        Prompts["Prompts"]
        Resources["Resources"]
        Auth["Auth"]
    end
    Server <-->|"REST call"| U["Users Management Service API"]
```

| Tools | Prompts | Resources | Auth |
| --- | --- | --- | --- |
| Functions that your AI-powered app can call. Tools can write to databases, call external APIs, modify files, or trigger other logic. | Pre-built instruction templates that tell the model to work with specific tools and resources. **Read-only!** | Passive data sources that provide read-only access to information for context, such as file contents, database schemas, or API documentation. | Authentication and authorization mechanisms that control access to server resources and tools, including API keys, OAuth flows, and permission scopes. |

The Resources panel illustrates files labeled DOC, TXT, XLS, MP3, CSV, DLL, VOB, RAR, and JPG.

The next diagram gives a concrete UMS server example:

```mermaid
flowchart LR
    subgraph Server["UMS MCP Server"]
        direction TB
        subgraph Tools["Tools"]
            T1["get_user_by_id(user_id)<br/>Provides user info by user_id"]
            T2["search_user(name, surname, email, gender)<br/>Searches users by name, surname, etc.."]
        end
        subgraph Prompts["Prompts"]
            P["Search users instruction:<br/>To search users use any of these parameters:<br/>name, surname, email and gender.<br/>Search is case insensitive and allows partial value search..."]
        end
        subgraph Resources["Resources"]
            R["User creation structure dict:<br/>{ some configuration... }"]
        end
    end
    Server <-->|"REST call"| U["Users Management Service API"]
```

The UMS API shown alongside it exposes `POST: add_user(user)`, `GET: get_user(id)`, `DELETE: delete_user(id)`, `PUT: upd_user(id, user)`, and `GET: search(args...)`.

More about features, read **the original documentation** *(link shown in the screenshot; destination not visible).*

## MCP Client

*2 minutes*

MCP clients are instantiated by host applications to communicate with particular MCP servers. The host application, like Claude.ai or an IDE, manages the overall user experience and coordinates multiple clients. Each client handles one direct communication with one server.

Understanding the distinction is important: the *host* is the application users interact with, while *clients* are the protocol-level components that enable server connections.

> The HOST only needs to implement this client once, and with this implementation, it will be able to connect to almost all MCP Servers via the Model Context Protocol.

## MCP Connection Types

*3 minutes*

**SSE (Server-Sent Events) Deprecated:** An older HTTP-based transport that used a persistent one-way stream from server to client, with a separate HTTP endpoint for client-to-server messages. Replaced by Streamable HTTP and no longer recommended for new implementations. **Official documentation** *(link shown in the screenshot; destination not visible).*

**STDIO (Standard Input/Output):** The simplest transport type, where the MCP Client launches the MCP Server as a subprocess and communicates via standard input/output streams. Best suited for local integrations, CLI tools, and desktop environments where both client and server run on the same machine. **Official documentation** *(link shown in the screenshot; destination not visible).*

**Streamable HTTP:** The current standard transport for production deployments. Uses regular HTTP requests with optional streaming via SSE when needed, making it compatible with existing infrastructure, load balancers, and cloud environments. The go-to choice for remote MCP Servers, web-based integrations, and any scenario where client and server run on different machines. **Official documentation** *(link shown in the screenshot; destination not visible).*

## Reason

> Probably you have a question now: **Why do we need it if we can configure and add any tools for an Agent as we have done before?**

The reason will be simpler to explain with a sample:

The first diagram shows many independent hosts (agents, IDEs, AI-powered apps) integrating directly with the same Users Management Service. Example integrations include a **Custom PHP Client**, **Custom Python Client**, **Custom JS Client**, and **Custom Java Client**; the other hosts have their own custom connectors too.

```mermaid
flowchart LR
    H1["HOST: Agent, IDE, AI-powered app"] --> PHP["Custom PHP Client"]
    H2["HOST: Agent, IDE, AI-powered app"] --> PY["Custom Python Client"]
    H3["HOST: Agent, IDE, AI-powered app"] --> JS["Custom JS Client"]
    H4["HOST: Agent, IDE, AI-powered app"] --> JAVA["Custom Java Client"]
    H5["... other hosts"] --> OTHER["... other custom clients"]
    PHP --> U["Users Management Service API"]
    PY --> U
    JS --> U
    JAVA --> U
    OTHER --> U
```

The pictured service operations are `POST: add_user(user)`, `GET: get_user(id)`, `DELETE: delete_user(id)`, `PUT: upd_user(id, user)`, and `GET: search(args...)`.

Imagine that we have our UMS(Users Management Service) and a lot of clients are using the UMS API to work with users within the system. Let's say we have 1000 clients.

The problems here are:

1. **Custom code:** All of them MUST implement their own custom clients to connect to UMS.  
   *Solution:* UMS creates SDK with client
2. **Different language support:** Let's imagine that UMS provided an SDK for Java, Python, JS, and PHP. What should other clients do when they use Scala, .NET, C++, etc?
3. **Changes lock:** What if UMS decides to change its API? - In such case all the clients need to change their custom code as well.  
   *Solution:* Adding API versioning. It won't resolve the problem because all the clients eventually have to change the code of their custom clients.
4. With 1k of clients, we probably can withstand such pressure, but imagine if we are **Notion** and have millions of users who want to connect it to AI?

So, we can identify the problem that clients depend on a Vendor, and it creates problems on both sides:

- **for clients** that they need to implement custom code to connect to Vendor API
- **for vendors** that they are locked with changes, since it can break communication with clients

The **Changes lock** diagram illustrates that a host needs different custom client versions for `api/ums/v1` and `api/ums/v2`, even though both expose the same pictured operations:

```mermaid
flowchart LR
    H["HOST: Agent, IDE, AI-powered app"]
    V1["client_v1"] --> API1["api/ums/v1"]
    V2["client_v1 (label as pictured for the v2 connector)"] --> API2["api/ums/v2"]
    H --> V1
    H --> V2
```

> **We can resolve these problems with MCP!**

In the MCP diagram, the **client responsibility area** contains the host and MCP client, while the **vendor responsibility area** contains MCP servers adapting `api/v1` and `api/v2`. The shared MCP protocol connects the two areas:

```mermaid
flowchart LR
    subgraph Client_area["Client responsibility area"]
        H["HOST: Agent, IDE, AI-powered app"] --> C["MCP Client"]
    end
    subgraph Vendor_area["Vendor responsibility area"]
        S1["MCP Server with api/v1"]
        S2["MCP Server with api/v2"]
    end
    C <-->|"MCP / Model Context Protocol"| S1
    C -. "Same MCP interface when vendor moves to api/v2" .-> S2
```

- **The Client** creates an MCP Client, and with it will be able to work with almost all MCP Servers. In case the Vendor changes the API, the client will fetch new tool schemas and will be able to proceed its work.
- **The Vendor** is now unlocked to make changes. But it has an additional responsibility to keep the MCP Server up to date with the UMS API.

## Summary

*2 minutes*

**MCP standardizes how AI applications connect to external services**, eliminating the need for custom integrations.

**Key Benefits:**

- **For Developers:** One client implementation connects to any MCP server
- **For Service Providers:** One server reaches all MCP-compatible applications
- **For Users:** Seamless integration between AI tools and services

**The Impact:**

Instead of building separate integrations for each service, AI applications need just one MCP client. Service providers can focus on their core functionality while exposing it through the standardized MCP interface.

**MCP transforms fragmented custom integrations into a unified, scalable ecosystem**, enabling AI applications to seamlessly access the tools and data users need.
