---
title: "Text-to-SQL and sandboxed code-execution agents"
original_id: "8.11"
part: "10-agents"
priority: unset
status: todo
last_verified: ""
tags: []
---

# Text-to-SQL and sandboxed code-execution agents

## Concept

**Text-to-SQL** and **Code-Execution Agents** translate natural language into executable queries or Python scripts. Because executing model-generated code or SQL carries severe security and data-exfiltration risk, production systems never connect an LLM directly to a write-capable database role or host Python interpreter.

VISUAL CHEAT SHEET**Safe Text-to-SQL & Sandboxed Code Execution Pipeline**

**💡 5-Stage Defense for Text-to-SQL & Code Agents:**

1. **Schema Linking & Semantic Layer:** Retrieve only the 5–8 relevant table DDL definitions, foreign keys, and curated metric formulas (avoid dumping 400 tables into the prompt).
2. **AST Parse & Policy Gate (`sqlglot`):** Parse generated SQL into an Abstract Syntax Tree; reject multi-statement queries, DDL/DML (`DROP`, `UPDATE`, `INSERT`, `COPY`, `pg_sleep`), andunauthorized tables; inject mandatory `LIMIT 200`.
3. **Read-Only DB Role + RLS + Timeout:** Execute inside a read-only database user with `SET LOCAL statement_timeout = '3000ms'` and tenant Row-Level Security (`app.current_tenant_id`).
4. **Bounded Self-Correction (`EXPLAIN` / Error Loop):** If Postgres returns a syntax or column-name error, feed the error back for at most N=2 repair attempts.
5. **MicroVM Sandbox for Python Code:** Run model-generated Python inside an ephemeral rootless container or Firecracker/gVisor microVM with `--network=none`, memory/CPU cgroups, and no access to host environment variables.

![Text-to-SQL Safety and Validation Pipeline](../../assets/diagrams/10-agents-text-to-sql-and-sandboxed-code-execution-agents-1.svg)

Figure 8.7 — Defense-in-depth Text-to-SQL pipeline combining schema linking, AST validation, `EXPLAIN` cost checks, and tenant-scoped read-only execution.

```sql
# Layered Text-to-SQL AST Validator (sqlglot) + Read-Only RLS-Enforced Executor
import sqlglot
from sqlglot import exp

ALLOWED_TABLES = {"orders", "order_items", "invoices", "products"}
FORBIDDEN_FUNCTIONS = {"pg_sleep", "pg_read_file", "pg_terminate_backend", "dblink", "lo_import"}

def validate_and_bound_sql(raw_sql: str, max_rows: int = 100) -> str:
    '''
    Validates generated SQL via full AST inspection (not regex/keyword string matching):
    1. Rejects multi-statement queries and non-SELECT statements.
    2. Inspects every Table node across main queries, subqueries, UNIONs, and CTEs.
    3. Blocks dangerous database functions and enforces a bounded LIMIT.
    Note: AST validation is paired with a read-only DB role + FORCE ROW LEVEL SECURITY.
    '''
     statements = sqlglot.parse(raw_sql, read="postgres")
    if len(statements) != 1 or statements[0] is None:
        raise ValueError("Exactly one SQL statement is required.")
    tree = statements[0]
    if not isinstance(tree, exp.Select):
        raise ValueError(f"Only SELECT queries are permitted; got {type(tree).__name__}.")

    cte_aliases = {cte.alias_or_name.lower() for cte in tree.find_all(exp.CTE) if cte.alias_or_name}
    referenced_tables = {
        tbl.name.lower()
        for tbl in tree.find_all(exp.Table)
        if tbl.name and tbl.name.lower() not in cte_aliases
    }
    if not referenced_tables:
        raise ValueError("Query must reference at least one allowlisted table.")
    disallowed = referenced_tables - ALLOWED_TABLES
    if disallowed:
        raise ValueError(f"Query references unauthorized tables: {sorted(disallowed)}")

    for fn_node in tree.find_all(exp.Anonymous, exp.Func):
        fn_name = (fn_node.sql_name() or "").lower()
        if fn_name in FORBIDDEN_FUNCTIONS:
            raise ValueError(f"Disallowed database function: {fn_name}")

    limit_node = tree.args.get("limit")
    if limit_node is None:
        tree = tree.limit(max_rows)
    return tree.sql(dialect="postgres")

async def execute_safe_sql(conn, raw_sql: str, tenant_id: str) -> list[dict]:
    # Connection must use a restricted role (no SUPERUSER / no BYPASSRLS) on tables with
    # ENABLE + FORCE ROW LEVEL SECURITY and an active policy checking app.current_tenant_id.
    safe_sql = validate_and_bound_sql(raw_sql)
    async with conn.transaction(readonly=True):
        await conn.execute("SET LOCAL statement_timeout = '3000ms'")
        await conn.execute("SELECT set_config('app.current_tenant_id', $1, true)", tenant_id)
        rows = await conn.fetch(safe_sql)
        return [dict(r) for r in rows]
```
