---
title: "Authentication and authorization"
original_id: "9.6"
part: "11-mcp"
priority: P1
status: todo
last_verified: ""
tags: []
---

# Authentication and authorization

## Interview question

“Your MCP endpoint is behind login. Is that enough?”

## Key takeaway

Authenticate at the boundary and authorize every tool and resource access. Credentials are bound to identities, issuers, and intended resources.

🧩 Understand it

## Concept

Authentication identifies the caller. Authorization decides whether that caller can perform this specific operation on this specific resource. Discovery visibility and successful login do not replace per-operation authorization.

## How it works

For protected HTTP servers, the MCP authorization specification defines an OAuth-based flow with the MCP server acting as a protected resource and the client acting on behalf of a resource owner. Protected-resource metadata and authorization-server discovery help the client identify the correct authorization infrastructure. Tokens need validation for issuer, intended audience/resource, expiry, and permitted scopes as applicable to their format and deployment.

The current revision hardens issuer handling and binds persisted client credentials to the authorization server that issued them. It favors client metadata documents in relevant registration scenarios; do not assume every server uses dynamic client registration. OAuth details depend on client type and supported server features. Use a maintained implementation rather than inventing a flow from a simplified interview description.

Stdio normally obtains credentials through the environment or host configuration rather than running the HTTP OAuth flow. Supply only credentials the process needs and avoid logging them. For downstream APIs, do not pass through the token intended for the MCP server as though it were valid for another audience. Use an authorized downstream credential or appropriate delegated flow.

## Example

An engineer may read reports but cannot start deployment. The server filters its catalog appropriately and also checks the deployment permission during invocation. It derives tenant identity from trusted credentials and checks ownership of `report_id` on every read.

🗣️ Say it: your ~60-second answer

## Strong answer

“No. I would validate the access token and then authorize the specific tool and target resource. Login proves identity, not permission to access every tenant or execute every tool. I would use scoped credentials, validate token audience, and keep downstream tokens separate from the MCP server token.”

⚠️ Defend it: what breaks and what it costs

## Failure modes

A valid token for another service is accepted. A user supplies another tenant's identifier. A credential registered with one issuer is reused with another. A proxy forwards broadly privileged credentials downstream. Discovery documents are fetched from attacker-controlled locations without appropriate validation.

## Trade-offs

Fine-grained scopes clarify privilege but can complicate user consent. Server-enforced resource checks remain necessary even with narrow scopes. Centralize policy where possible and test negative access cases.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

How do you handle revoked permission in a cached catalog? What changes for a public client? Why is token passthrough unsafe?

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

**🔬 Visual cheat sheet (optional): diagram, traps and production rules**

VISUAL CHEAT SHEET**MCP OAuth 2.1 & Preventing the "Confused Deputy" Attack**

**💡 Mental Model:** A **Confused Deputy** vulnerability happens when an MCP Server holds a god-mode service account key to your database and executes queries on behalf of whichever user or prompt asked it, bypassing row-level permissions. In production MCP:

1. Remote HTTP MCP servers use **OAuth 2.1** with **Protected Resource Metadata (RFC 9728)** and **Resource Indicators (RFC 8707)** so access tokens are explicitly bound (`aud`) to that specific MCP server URI.
2. The MCP Server validates the JWT signature, `iss`, `aud` (never forwarding client tokens meant for Server A to Server B!), `exp`, and scopes, or exchanges the user token via **OAuth 2.0 On-Behalf-Of (OBO / RFC 8693)** so downstream queries run under the caller's exact identity.

![MCP OAuth 2.1 Authorization and Confused Deputy Prevention](../../assets/diagrams/11-mcp-authentication-and-authorization-1.svg)

Figure 9.3 — Preventing Confused Deputy attacks in MCP via OAuth 2.1 Resource Indicators (`aud` binding) and tenant-scoped downstream execution.
