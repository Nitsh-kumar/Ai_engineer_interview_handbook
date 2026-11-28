# Sources and verification

Verified against primary documentation on 15 October 2026. Sections contain original engineering examples and design reasoning; framework behavior must be checked against the pinned SDK version before implementation.

- [Anthropic: Building effective agents](https://www.anthropic.com/engineering/building-effective-agents) — workflow/agent distinction and architectural patterns.
- [Anthropic: Effective context engineering](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents) — context selection and long-running task considerations.
- [LangGraph: Persistence](https://docs.langchain.com/oss/python/langgraph/persistence) — a concrete example of thread state, checkpoints, and recovery. This is illustrative, not a claim that every agent framework has identical semantics.
- [MCP tools specification](https://modelcontextprotocol.io/specification/2026-07-28/server/tools) — tool schemas, execution errors, and explicit state handles. See Part 9 for protocol-specific detail.

PAGE 09 · ENGINEERING INTERVIEW PREP
