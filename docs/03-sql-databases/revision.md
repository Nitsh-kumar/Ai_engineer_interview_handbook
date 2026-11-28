## SQL / Databases — 27 questions

<a id="q-075"></a>1. **What belongs in a normalized schema?**

→ <a id="ans-q-075"></a>One authoritative home per fact; functional dependencies; avoid redundant tenant metadata; denormalize only with update and repair rules.

<a id="q-076"></a>2. **Primary key versus foreign key?**

→ <a id="ans-q-076"></a>Row identity versus referential integrity; unique/index support; referencing-side index not automatically created in PostgreSQL.

<a id="q-077"></a>3. **Why are database constraints needed if validation exists?**

→ <a id="ans-q-077"></a>Concurrent writers race; unique, check and not-null rules protect every writer; application validation improves errors.

<a id="q-078"></a>4. **Inner join versus left join?** 60-MIN CORE

→ <a id="ans-q-078"></a>Matching rows versus preserving left rows; right-table filters in WHERE can remove unmatched rows.

<a id="q-079"></a>5. **Why do joined counts become wrong?**

→ <a id="ans-q-079"></a>One-to-many fan-out; multiple children multiply rows; pre-aggregate or use EXISTS; define result grain.

<a id="q-080"></a>6. **WHERE versus HAVING?**

→ <a id="ans-q-080"></a>Filter input rows versus aggregate groups; COUNT(*) counts rows; COUNT(column) excludes null.

<a id="q-081"></a>7. **NOT EXISTS versus NOT IN?**

→ <a id="ans-q-081"></a>Absence test; null in NOT IN can produce unknown; explicit null semantics.

<a id="q-082"></a>8. **When should you use a CTE?**

→ <a id="ans-q-082"></a>Readable named query steps; eligible PostgreSQL CTEs can inline; materialization is version and query dependent.

<a id="q-083"></a>9. **Aggregation versus window function?**

→ <a id="ans-q-083"></a>Collapse groups versus retain each row; partition, order and frame; deterministic tie-breaker.

<a id="q-084"></a>10. **Latest record per group?**

→ <a id="ans-q-084"></a>ROW_NUMBER partitioned by entity; timestamp plus ID ordering; filter in outer query; suitable index.

<a id="q-085"></a>11. **How does a B-tree help?**

→ <a id="ans-q-085"></a>Balanced sorted access; equality, range and compatible order; heap visits and write overhead.

<a id="q-086"></a>12. **How do you order a composite index?**

→ <a id="ans-q-086"></a>Actual equality/range/order workload; leading keys matter; PostgreSQL18 skip-scan nuance; inspect plan.

<a id="q-087"></a>13. **What is index selectivity?**

→ <a id="ans-q-087"></a>Fraction excluded or matched; low-selectivity lookup can cost more than scan; distribution and statistics matter.

<a id="q-088"></a>14. **What is a covering index?**

→ <a id="ans-q-088"></a>Search keys plus included payload; index-only scan also needs visibility support; wider index increases write cost.

<a id="q-089"></a>15. **How do you read an execution plan?**

→ <a id="ans-q-089"></a>Estimates versus actual rows; loops; scan/join/sort; buffers; EXPLAIN ANALYZE executes statements.

<a id="q-090"></a>16. **Why does an index go unused?**

→ <a id="ans-q-090"></a>Large result fraction, small table, expression/cast mismatch, poor estimates, composite order, prepared-plan distribution.

<a id="q-091"></a>17. **What are ACID guarantees?**

→ <a id="ans-q-091"></a>Database atomicity, invariants, isolation and configured durability; no automatic atomicity with external APIs.

<a id="q-092"></a>18. **Dirty, non-repeatable and phantom reads?**

→ <a id="ans-q-092"></a>Uncommitted changes, changed row reread, changed matching set; PostgreSQL-specific isolation guarantees.

<a id="q-093"></a>19. **Repeatable Read versus Serializable?**

→ <a id="ans-q-093"></a>Stable snapshot versus serial-equivalent successful outcome; PostgreSQL RR prevents phantoms but permits write skew; full-transaction retry.

<a id="q-094"></a>20. **Optimistic versus pessimistic locking?**

→ <a id="ans-q-094"></a>Version compare-and-set versus row lock; conflicts versus waiting; short transactions; handle zero-row updates.

<a id="q-095"></a>21. **How do you handle deadlocks?** 60-MIN CORE

→ <a id="ans-q-095"></a>Consistent acquisition order; short lock duration; database aborts participant; bounded full-transaction retry.

<a id="q-096"></a>22. **How should connection pools be sized?**

→ <a id="ans-q-096"></a>Total across processes/services; database capacity; acquisition timeout; leaks and long transactions; backpressure.

<a id="q-097"></a>23. **What is N+1 and how do you fix it?**

→ <a id="ans-q-097"></a>Parent query plus per-parent child query; batch/eager loading; avoid huge join fan-out; measure query count.

<a id="q-098"></a>24. **Offset versus cursor pagination?**

→ <a id="ans-q-098"></a>Deep skip cost and shifting pages versus indexed continuation; stable composite order; tenant scope; no automatic frozen snapshot.

<a id="q-099"></a>25. **Replication, partitioning or sharding?**

→ <a id="ans-q-099"></a>Copies for availability/reads with lag; table split for pruning/lifecycle; cross-node ownership for distribution with routing and transaction complexity.

<a id="q-100"></a>26. **How do you enforce fail-closed multi-tenant isolation in PostgreSQL + pgvector?** 60-MIN CORE

→ <a id="ans-q-100"></a>Combine four required pieces: (1) `ALTER TABLE ... ENABLE ROW LEVEL SECURITY`, (2) `ALTER TABLE ... FORCE ROW LEVEL SECURITY` so table owners are also subject to RLS, (3) an explicit `CREATE POLICY ... USING (tenant_id = current_setting('app.current_tenant_id', true)::uuid) WITH CHECK (...)`, and (4) connecting via a non-superuser role without `BYPASSRLS` that binds `SELECT set_config('app.current_tenant_id', $1, true)` inside each transaction.

<a id="q-101"></a>27. **What pgvector parameters control the recall vs. latency trade-off on HNSW indexes?**

→ <a id="ans-q-101"></a>Build-time `m` (max edges per node) and `ef_construction`; query-time `SET LOCAL hnsw.ef_search = 100`.
