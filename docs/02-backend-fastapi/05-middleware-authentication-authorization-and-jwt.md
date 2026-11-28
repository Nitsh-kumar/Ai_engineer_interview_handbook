---
title: "Middleware, authentication, authorization and JWT"
original_id: "2.5"
part: "02-backend-fastapi"
priority: P0
status: todo
last_verified: ""
tags: []
---

# Middleware, authentication, authorization and JWT

## Interview question

A JWT has a tenant claim. Is tenant isolation solved?

## Key takeaway

Verify identity, then authorize every protected operation. Signing protects integrity, not confidentiality.

🧩 Understand it

## Concept

Middleware handles cross-cutting request behavior. Authentication identifies a principal. Authorization determines allowed actions on specific resources. JWT is a token format, not an authentication protocol or a guarantee that its contents are trustworthy.

## How it works

A signed JWT has encoded header and claims plus a signature. Verifying requires a configured algorithm policy and trusted key, followed by checks such as issuer, audience and expiry. Decoding without signature verification is not authentication. Access tokens are typically short-lived; revocation and refresh need an explicit design. Object-level authorization must check tenant, ownership or policy even when the token is valid. Middleware can add request IDs and timing, while dependencies often express route-level identity and permission requirements more clearly.

**Browser boundaries:** CORS controls which cross-origin responses browser JavaScript may access. Some requests require an OPTIONS preflight, while simple cross-origin requests can still be sent. CORS neither authenticates callers nor replaces authorization. CSRF exploits a browser automatically attaching credentials, commonly cookies, to a forged state-changing request. Use appropriate CSRF-token/origin checks and cookie policy; SameSite is one layer rather than a universal fix. XSS is hostile script execution in the application origin. Prevent it with context-appropriate output encoding, safe rendering and sanitization where HTML is allowed; a content security policy adds defense in depth. For example, rendering a model answer as unsanitized HTML can create XSS even when the model endpoint has strict CORS.

## Example

A valid token identifies user U in tenant T. `GET /documents/D` must load or query document D with tenant T in scope, then check the required action. Looking up D globally and returning it because U is logged in creates an object-level authorization vulnerability. For cookies, use appropriate `HttpOnly`, `Secure`, `SameSite` and CSRF protections. For browser bearer-token storage, weigh exposure to cross-site scripting rather than assuming local storage is automatically safe.

🗣️ Say it: your ~60-second answer

## Strong answer

No. I first verify the token and trust its issuer and audience. Then every tenant-scoped operation must enforce that tenant in database, retrieval, cache and file access. A valid identity does not imply access to arbitrary object IDs. I would prefer scoped queries and explicit authorization checks, and test attempts to cross tenant boundaries.

⚠️ Defend it: what breaks and what it costs

## Failure modes

The server accepts an unexpected signing algorithm. Expiry or audience is ignored. Sensitive data is placed in readable JWT claims. A cache key omits tenant scope. A log records bearer tokens. CORS is mistaken for protection against non-browser callers.

## Trade-offs

Self-contained tokens reduce lookup needs but make immediate revocation harder. Opaque server-backed sessions simplify revocation but add a state lookup. Prefer a supported identity provider over inventing token issuance.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

How do signing-key rotation and JWKS caching work? How do you revoke access before expiry? What is the difference between CORS and authorization? When is CSRF relevant?

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.
