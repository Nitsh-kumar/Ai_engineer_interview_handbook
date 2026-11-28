# Canonical ownership of shared concepts

| Topic | Full explanation | Other parts apply it |
| --- | --- | --- |
| Event loop and Python concurrency | Part 1 | Backend, agents, serving |
| HTTP retry policy, deadlines, idempotency | Part 2 | Model clients, tool calls, design |
| Connection pooling and transactions | Part 3 | API workers, database clients |
| ORM unit of work and endpoint testing | [Backend ORM](../02-backend-fastapi/11-orm-persistence-sessions-and-transaction-ownership.md#orm-persistence-sessions-and-transaction-ownership) / [Backend testing](../02-backend-fastapi/12-testing-a-database-plus-llm-endpoint.md#testing-a-database-plus-llm-endpoint) | Database integration, [schema migrations](../02-backend-fastapi/11-orm-persistence-sessions-and-transaction-ownership.md#schema-migrations-and-rolling-compatibility) and failure-path validation |
| Cache consistency and invalidation | Part 4 | RAG and application design |
| Delivery, acknowledgement, task recovery | Part 5 | Ingestion and agent execution |
| LLM internals, prompt contracts, inference and GenAI version provenance | [Part 6](../06-llm-internals-inference/README.md) | RAG, agents, model clients and release decisions |
| Retrieval and answer evaluation | Part 7 | Enterprise assistant and design |
| Agent state and tool side effects | Part 8 | MCP and workflow design |
| MCP protocol and authorization boundary | Part 9 | Tool integrations |
| End-to-end architecture and capacity | Part 10 | Six worked designs |
| Platform deployment and telemetry | Part 11 | All workloads |

Short reminders appear where needed, but use the canonical explanation when practising the underlying concept.
