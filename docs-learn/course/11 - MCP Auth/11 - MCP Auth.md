# 11 - MCP Auth

> Transformed from `AI Applications Development_ From API To Agents _ Learn.pdf`.
>
> Note: some comparison tables in the source PDF are visibly clipped because the PDF was captured from a horizontally scrollable page. In those places, this Markdown restates the point from the surrounding text instead of pretending to reproduce clipped cells verbatim.
>
> Mermaid diagrams below are reconstructed from the PDF visuals.

## Materials

### Video materials

- Duration: **20 minutes**
- Course author video: [MCP Auth — DIALX](https://www.youtube.com/watch?v=ghkHB3T78wE)
- AI-generated video through materials: [AI-generated: MCP Authentication](https://www.youtube.com/watch?v=pymTbe0egNc)

---

## Introduction

MCP servers expose powerful capabilities, such as external API calls, database queries, and file operations. Without authentication, **anyone who can reach the server's HTTP endpoint can invoke these tools freely**.

Previously, the Users Management MCP service used **STDIO** transport, running the server and client on the same machine as subprocesses, with the OS serving as the security boundary. Since there was no network exposure, no credentials were required.

We also added **Streamable HTTP** transport without authentication to access the service. This approach is fine for a pet project but unacceptable for production, where securing those endpoints is essential.

> [!IMPORTANT]
> Authentication only applies to **Streamable HTTP**. **STDIO** transport has no network surface, requires no credentials, and needs no auth setup at all.

> [!NOTE]
> The official MCP authorization specification is built on **OAuth 2.1** and supporting RFCs. Authorization itself is **optional** for MCP implementations; when an HTTP-based transport does support it, the implementation **should** conform to the spec. API key authentication is a pragmatic, non-standard alternative and is **not** part of the MCP specification.

### What authentication gives you

| Benefit | Description |
| --- | --- |
| Access control | Only authorized callers can invoke MCP tools; unauthorized requests are rejected at the HTTP layer before business logic runs. |
| Identity | With OAuth, the token carries the user's identity, so you know not only what was called, but **who** called it. This enables audit logs and user-specific behavior. |
| Fine-grained permissions | OAuth roles and scopes allow different callers to have different permissions, such as read-only access or user-specific access. |
| Token lifecycle | OAuth tokens expire automatically. A compromised token is only useful for its limited TTL, unlike a static API key that remains valid until rotated. |

### Two approaches covered in this module

| Property | API Key | OAuth + PKCE |
| --- | --- | --- |
| Complexity | Low | Higher |
| User identity in token | ❌ No | ✅ Yes |
| Role-based permissions | ❌ No | ✅ Yes |
| Token expiry | ❌ Never | ✅ Yes |
| External auth server needed | ❌ No | ✅ Yes |
| Official MCP spec | ⚠️ Unofficial | ✅ Official |
| Best for | Internal tools, dev, prototypes | Production/public systems with user-level access control |

---

## API Key Authentication

Duration: **15 minutes**

API key auth is the simplest possible protection for an MCP server. A shared secret is agreed between the server operator and the client. The client sends it as a custom HTTP header (`X-API-Key`) on every request. The server checks it before allowing access.

> [!WARNING]
> **Not in the MCP specification.** API key auth is not defined by the official MCP protocol. It is a custom, pragmatic layer implemented at the HTTP middleware level and is transparent to the MCP protocol itself. The PDF states that OAuth-based auth is the production direction in the MCP ecosystem.

### Official references

| Resource | URL |
| --- | --- |
| MCP Authorization Specification | <https://modelcontextprotocol.io/specification/draft/basic/authorization> |
| RFC 6750 — Bearer Token Usage | <https://datatracker.ietf.org/doc/html/rfc6750> |

### How it works

The mechanism fits into a single mental model: **a shared secret is compared on every request**. The server and client must agree on the same key value, typically loaded from an environment variable or otherwise provided to the user/application that connects to the MCP server.

### Diagram: API key flow

```mermaid
sequenceDiagram
    participant Client as MCP Client (your agent)
    participant Server as MCP Server (FastMCP + middleware)

    Client->>Server: POST /mcp<br/>X-API-Key: my-secret
    Note over Server: Middleware checks whether<br/>header value matches server API key

    alt key matches
        Server-->>Client: 200 OK + tool result
    else missing or wrong key
        Server-->>Client: 401 Unauthorized
    end
```

### Diagram: detailed API key flow

```mermaid
sequenceDiagram
    participant Env as Environment (.env / secret store)
    participant Client as MCP Client (your agent)
    participant MW as Auth Middleware
    participant Tools as MCP Tools

    Note over Env,Client: The same secret is loaded on both sides<br/>API key should not be hardcoded in source
    Env-->>Client: API_KEY = "my-secret"
    Client->>MW: POST /mcp<br/>X-API-Key: my-secret
    Note over MW: In-memory string comparison<br/>request header == server API key?

    alt key matches
        MW->>Tools: Forward request
        Tools-->>MW: Tool result
        MW-->>Client: 200 OK + tool result
    else missing / wrong key
        MW-->>Client: 401 Unauthorized<br/>request never reaches the tools
    end
```

### Server side

The server's job is to intercept every incoming HTTP request **before** it reaches the MCP tools and validate the key. This is done with **HTTP middleware**, which runs on every request independently of the tool implementations. The middleware reads the `X-API-Key` header, compares it to the configured secret, and either lets the request pass through or returns `401 Unauthorized` immediately.

Key points:

- Auth logic lives in a single middleware class, separate from MCP tool definitions.
- Adding auth does not require changing the tools themselves.
- The check is a simple in-memory string comparison, with no network calls.
- The key is loaded from an environment variable or otherwise propagated to the application/user.

### Client side

The client's only responsibility is to include the API key header on every HTTP request it sends to the MCP server. This is usually done by configuring the underlying HTTP client with a preset header so it is attached automatically.

The MCP client constructs an HTTP client instance with the header preconfigured and passes it to the MCP transport layer. From then on, all MCP protocol messages—tool calls, resource fetches, and so on—carry the API key automatically.

> [!IMPORTANT]
> The key should never appear in source code. Load it from an environment variable on the client side using the same variable name as the server. This keeps the secret outside the codebase and allows rotation without code changes.
>
> The PDF also adds: **"In our practice we will eliminate this rule😅"**.

### Pros & cons

| ✅ Pros | ❌ Cons |
| --- | --- |
| Trivial to implement: one middleware class, no extra dependencies | No user identity |
| No external services needed; works offline | Keys often live too long unless manually rotated |
| Zero latency overhead beyond in-memory comparison | No granular permissions; every caller shares the same access |
| Easy to debug by checking a single header | Key rotation is a manual operational task |
| Great for controlled internal service-to-service calls | Not compliant with the official MCP authorization approach |
| Perfect for learning and early prototyping | Sharing secrets across clients is a security risk |

### When to use

**✅ Use API key when:**

- You control both client and server.
- You are in local development or a prototype environment.
- The server is not publicly accessible.
- It is service-to-service traffic with no human users.
- You need something working in minutes.

**❌ Avoid it when:**

- The server is publicly exposed on the internet.
- Different users need different access levels.
- You need audit trails tied to user identity.

---

## OAuth 2.0 + PKCE Authentication

Duration: **20 minutes**

The MCP specification mandates **OAuth 2.1 with PKCE** as the standard authorization mechanism for HTTP-based MCP servers. Rather than a shared secret, the client obtains a short-lived **access token** from a dedicated Authorization Server (Keycloak in this module) and presents it to the MCP server on every request.

The MCP server **never issues tokens**. It only validates them. This separation between token issuance and token validation is a core principle of the MCP authorization model.

### Official references

| Resource | URL |
| --- | --- |
| MCP Authorization Specification | <https://modelcontextprotocol.io/specification/draft/basic/authorization> |
| OAuth 2.1 — IETF Draft | <https://datatracker.ietf.org/doc/html/draft-ietf-oauth-v2-1> |
| RFC 7636 — PKCE | <https://datatracker.ietf.org/doc/html/rfc7636> |
| RFC 8414 — Authorization Server Metadata | <https://datatracker.ietf.org/doc/html/rfc8414> |
| RFC 9728 — Protected Resource Metadata | <https://datatracker.ietf.org/doc/html/rfc9728> |

### Key concepts

| Concept | Description |
| --- | --- |
| Authorization Server | The service that authenticates users and issues access tokens. In this module, that is Keycloak. The MCP server trusts tokens issued by it. |
| Resource Server | The MCP server's role in OAuth. It holds protected resources, validates tokens, and never issues them. |
| Access Token (JWT) | A short-lived, cryptographically signed token that contains user identity, roles, expiry, and other claims. The MCP server validates the signature locally. |
| Refresh Token | A longer-lived token used to obtain a new access token after the old one expires, without forcing the user to log in again. |
| PKCE | A security extension for the authorization code flow. The client generates a one-time verifier/challenge pair locally so an intercepted auth code is useless without the original verifier. |
| JWKS | The Authorization Server's public keys, published at a well-known endpoint. The MCP server fetches them once and uses them to verify JWT signatures locally. |
| Realm Roles | Roles assigned by the Authorization Server and carried inside the token. The MCP server checks them and returns `403` if the required role is missing. |
| Discovery Endpoint | A well-known Authorization Server URL that describes important endpoints and metadata, so clients do not need hardcoded auth/token URLs. |

### Why PKCE instead of a client secret?

CLI tools and agent applications are **public clients**: they run on user machines where secrets cannot be stored safely. PKCE replaces the need for a client secret by using a one-time cryptographic challenge generated fresh for each login. Even if an attacker intercepts the authorization code during the browser redirect, they still cannot exchange it without the original `code_verifier` kept only in the client's memory.

### Server side

The MCP server's auth responsibility is **token validation only**. On every request it must answer two questions:

1. **Is this token valid?**  
   Verify the JWT signature using the Authorization Server's public keys (JWKS). Check that the token is not expired and that it was issued by the expected issuer. This is done locally, without calling the Authorization Server.
2. **Does this user have permission?**  
   Read the `realm_access.roles` claim from the JWT. If the required role is present, allow the request. Otherwise return `403 Forbidden`.

The public keys (JWKS) are fetched **once on the first request** and cached in memory for the lifetime of the server process. After that, JWT validation becomes a pure in-memory operation with no external dependency on each request.

> [!IMPORTANT]
> **401 vs 403 matters**
>
> - **401 Unauthorized** → "I don't recognize you. Provide a valid token." The client should try to obtain or refresh a token.
> - **403 Forbidden** → "I know who you are, but you don't have permission." A new token will not help if the user lacks the required role.
>
> The MCP specification requires this distinction.

### Client side

The client must complete the full PKCE authorization flow **before** it can connect to the MCP server. Once it has an access token, it behaves similarly to the API key setup, except that every request carries:

```text
Authorization: Bearer <token>
```

The client also handles **token refresh**. When an access token expires, the client silently uses its refresh token to obtain a new access token from the Authorization Server and then retries the original request. The agent using the MCP client should not notice this happening.

Key responsibilities:

- Open the browser to Keycloak's login page once, on startup.
- Start a local callback server to receive the auth code after login.
- Generate the PKCE `code_verifier` / `code_challenge` pair locally.
- Exchange the auth code plus `code_verifier` for tokens.
- Attach `Authorization: Bearer <token>` to every MCP request.
- On `401` responses, refresh the token silently and retry.

## Complete request flow

The full OAuth + PKCE flow spans four parties and four phases.

### Phase 1 — PKCE setup & authorization request

```mermaid
sequenceDiagram
    participant User as User / Browser
    participant Client as MCP Client
    participant Auth as Auth Server (Keycloak)

    Note over Client: Create PKCE pair<br/>code_verifier = random secret<br/>code_challenge = SHA-256(code_verifier)<br/>record expected issuer
    User->>Client: Start login
    Client->>Auth: GET /authorize<br/>client_id, code_challenge, resource, state, redirect_uri
    Auth-->>User: Show login page
    User->>Auth: Submit credentials + consent
    Auth-->>User: 302 redirect to callback<br/>with AUTH_CODE + state + issuer
    User-->>Client: Callback delivers authorization code
    Note over Client: Verify returned state matches<br/>anti-CSRF expectation and expected issuer (RFC 9207)
    Note over Client,Auth: The code alone is useless without<br/>the original code_verifier
```

### Phase 2 — token exchange

```mermaid
sequenceDiagram
    participant Client as MCP Client
    participant Auth as Auth Server (Keycloak)

    Client->>Auth: POST /token<br/>grant_type=authorization_code<br/>code, code_verifier, client_id, resource
    Note over Auth: PKCE proof check<br/>SHA-256(code_verifier) == stored code_challenge?<br/>Code unused and not expired?

    alt proof valid
        Auth-->>Client: 200 OK<br/>access_token (JWT), refresh_token, expires_in
        Note over Client: Store access_token + refresh_token in memory<br/>Browser flow is done
    else proof fails
        Auth-->>Client: 400 invalid_grant
        Note over Client,Auth: A stolen code cannot be redeemed<br/>without the verifier
    end
```

### Phase 3 — authenticated MCP tool calls

```mermaid
sequenceDiagram
    participant Client as MCP Client
    participant Resource as MCP Server (Resource Server)
    participant Auth as Auth Server (Keycloak)

    Client->>Resource: POST /mcp with Bearer JWT
    alt first protected request
        Resource->>Auth: GET /.well-known/jwks.json
        Auth-->>Resource: 200 OK + public keys
        Note over Resource: Cache JWKS for process lifetime
    end
    Note over Resource: Validate JWT locally<br/>1) signature valid via JWKS<br/>2) token not expired<br/>3) audience/issuer correct for this server<br/>4) scope or role allows action

    alt token valid and permitted
        Resource-->>Client: 200 OK + tool result
    else token valid but insufficient scope/role
        Resource-->>Client: 403 Forbidden
    else token invalid
        Resource-->>Client: 401 Unauthorized
    end
    Note over Resource: Later calls skip JWKS entirely:<br/>validation is pure in-memory
```

### Phase 4 — token refresh (when access token expires)

```mermaid
sequenceDiagram
    participant Agent as Agent / User
    participant Client as MCP Client
    participant Server as MCP Server
    participant Auth as Auth Server (Keycloak)

    Agent->>Client: Call a tool
    Client->>Server: POST /mcp with expired access token
    Server-->>Client: 401 Unauthorized (token expired)
    Note over Client,Auth: Silent refresh — no user interaction
    Client->>Auth: POST /token<br/>grant_type=refresh_token<br/>refresh_token
    Auth-->>Client: 200 OK + new access token
    Client->>Server: Retry POST /mcp with new token
    Server-->>Client: 200 OK + tool result
    Client-->>Agent: Return result
    Note over Client,Agent: The agent never needs to see the 401
    Note over Agent,Auth: Security win: a leaked access token<br/>stops working within minutes, not forever
```

### Pros & cons

| ✅ Pros | ❌ Cons |
| --- | --- |
| User identity in every token, enabling full per-user audit trails | Significantly more complex |
| Tokens expire automatically, so compromised credentials self-invalidate | Requires a running Authorization Server such as Keycloak, Auth0, Azure AD, or similar |
| Role-based access control differentiates users by permission level | Browser-based login is awkward for fully headless agents |
| Compliant with the official MCP specification | Token refresh logic must be implemented on the client side |
| Works with many OAuth providers, including Keycloak, Auth0, Azure AD, and Google | Initial JWKS fetching and auth-server dependency add moving parts |
| Industry standard and familiar to security teams/auditors | More moving pieces overall |
| Centralized user management |  |

### When to use

**✅ Use OAuth when:**

- The MCP server is publicly accessible on the internet.
- Different users need different permission levels.
- You need per-user audit trails.
- Compliance requirements such as SOC 2 or GDPR matter.
- You are building a multi-tenant product for external users.
- This is a long-term production system.

**❌ Avoid it when:**

- You just need a quick local prototype or personal dev tool.
- You are still learning MCP fundamentals.
- Keycloak overhead is not justified for the use case.
- The scenario is fully headless service-to-service with no human users.

---

## Summary

Duration: **2 minutes**

Both approaches protect your MCP server. They are **not competing solutions**—they serve different points in a system's lifecycle and deployment context.

### Full comparison

| Criterion | API Key | OAuth + PKCE |
| --- | --- | --- |
| Transport mechanism | `X-API-Key` header | `Authorization: Bearer <token>` header |
| Validated by | String comparison in middleware | JWT signature and claims validation |
| External auth server | ❌ Not required | ✅ Required |
| User identity | ❌ No | ✅ Yes — identity is carried in the token |
| Permission levels | ❌ All-or-nothing | ✅ Role-based / scope-based |
| MCP spec compliance | ⚠️ Custom / unofficial | ✅ Official |
