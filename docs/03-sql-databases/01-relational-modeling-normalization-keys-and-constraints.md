---
title: "Relational modeling, normalization, keys and constraints"
original_id: "3.1"
part: "03-sql-databases"
priority: P0
status: todo
last_verified: ""
tags: []
---

# Relational modeling, normalization, keys and constraints

## Interview question

“How would you model documents and chunks, and what would you denormalize?”

## Key takeaway

Model one authoritative home for each fact. Put critical invariants in the database, and denormalize with an explicit update and repair strategy.

🧩 Understand it

## Concept

A relational database stores related facts in tables and applies constraints to those facts. A row represents one instance of a defined entity or relationship. A primary key identifies a row. A foreign key requires a reference to match an existing referenced key, subject to its null and deletion rules. Database constraints protect data even when several applications write it.

Normalization separates facts according to their dependencies. First normal form avoids repeating groups within a row; second removes partial dependency on part of a composite candidate key; third removes transitive dependency of non-key attributes on a key. These are modeling tools, not instructions to split every field into another table. A document title belongs with a document; a tenant's billing address belongs with the tenant.

## How it works

PostgreSQL enforces primary and unique constraints using unique indexes. A foreign key does not automatically create an index on its referencing columns. Such an index is often needed for joins and efficient parent deletes or updates. `NOT NULL`, `CHECK`, `UNIQUE` and foreign keys express different invariants. A nullable `CHECK` expression can evaluate to unknown and pass, so use `NOT NULL` independently when required.

## Example

```sql
CREATE TABLE tenants (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name text NOT NULL
);
CREATE TABLE documents (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    tenant_id bigint NOT NULL REFERENCES tenants(id),
    source_key text NOT NULL,
    status text NOT NULL CHECK (status IN ('pending','ready','failed')),
    created_at timestamptz NOT NULL DEFAULT now(),
    UNIQUE (tenant_id, source_key)
);
CREATE INDEX documents_tenant_idx ON documents (tenant_id);
```

The uniqueness rule makes ingestion deduplication authoritative. An application-side “does it exist?” check alone races with another request.

🗣️ Say it: your ~60-second answer

## Strong answer

“I would store document metadata once and reference it from chunks. I would enforce tenant-scoped source identity with a unique constraint. I might copy tenant ID onto chunks to simplify tenant filtering, but would define how consistency is maintained. I would denormalize a frequently read count only after measuring the joins or aggregations and choosing how to repair drift.”

⚠️ Defend it: what breaks and what it costs

## Failure modes

Missing tenant conditions expose data. Cascading deletes can unexpectedly remove millions of rows. Storing tenant names on every chunk creates inconsistent updates. Floating-point amounts introduce rounding surprises; use an appropriate numeric type for monetary values. Treating generated IDs as gapless counters fails because aborted transactions can consume sequence values.

## Trade-offs

Normalization reduces contradictory facts but adds joins. Denormalization improves some reads but creates write coordination and repair work. JSONB is useful for evolving metadata; important query predicates and invariants often deserve explicit columns. Neither schema flexibility nor normalization replaces access control.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

- How do you prevent a chunk from referencing a document in another tenant?
- What happens when a parent document is deleted?
- Why can a normal unique constraint permit multiple nulls?

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.
