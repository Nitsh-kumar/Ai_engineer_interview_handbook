# Part 6 — LLMOps and Safety

## Topics

- [Production Inference Basics](01-production-inference-basics.md) — Measure the full request path and manage the actual constrained resource. API replicas, model capacity, and provider quota are separate scaling dimensions. 🧩 Understand it
- [GenAI Version Management](02-genai-version-management.md) — Version the whole decision pipeline. A model version alone does not describe an AI release. 🧩 Understand it
- [Request Provenance](03-request-provenance.md) — Capture enough lineage to distinguish causes. Capture sensitive contents only with a clear need and boundary. 🧩 Understand it
- [Prompt and Model Release Management](04-prompt-and-model-release-management.md) — Release a measured, compatible bundle and retain a workable reversal path before expanding exposure. 🧩 Understand it
- [Model Provider Version Changes](05-model-provider-version-changes.md) — Treat a provider model change as a dependency migration with behavior tests and a retirement plan. 🧩 Understand it
- [Consolidated LLM Failure Modes](06-consolidated-llm-failure-modes.md) — Detect failure at its layer, then choose the smallest effective mitigation and measure its cost. 🧩 Understand it
- [LLM Interview Drill](07-llm-interview-drill.md)
- [Production Guardrails & AI Security Architecture (OWASP LLM Top 10)](08-production-guardrails-and-ai-security-architecture-owasp-llm-top-10.md) — Prompts guide behavior; deterministic code enforces security. Run input guardrails in parallel with prefill, isolate untrusted RAG/email content, and enforce RBAC and parameter bounds inside tool code rather than system prompts. 🧩 Understand it
