"""F4. SQL: Tenant Document Totals (`LEFT JOIN` Without Fan-Out) + Latest Job Per Document (`ROW_NUMBER()`)."""

QUERY = r"""-- Part A: Report every tenant's document count and completed-job count (including tenants with 0 docs/jobs)
-- Pre-aggregating jobs per document prevents 1-to-many join fan-out from multiplying document counts.
WITH doc_job_Rollup AS (
    SELECT
        d.id AS doc_id,
        d.tenant_id,
        COUNT(j.id) FILTER (WHERE j.status = 'COMPLETED') AS completed_jobs
    FROM documents d
    LEFT JOIN jobs j
        ON j.doc_id = d.id
    GROUP BY d.id, d.tenant_id
)
SELECT
    t.id AS tenant_id,
    t.name AS tenant_name,
    COUNT(r.doc_id) AS total_documents,
    COALESCE(SUM(r.completed_jobs), 0) AS total_completed_jobs
FROM tenants t
LEFT JOIN doc_job_Rollup r
    ON r.tenant_id = t.id
GROUP BY t.id, t.name
ORDER BY t.id;

-- Part B: Return the single latest job per document with a deterministic tie-breaker (created_at DESC, id DESC)
WITH ranked_jobs AS (
    SELECT
        j.id AS job_id,
        j.doc_id,
        j.status,
        j.created_at,
        ROW_NUMBER() OVER (
            PARTITION BY j.doc_id
            ORDER BY j.created_at DESC, j.id DESC
        ) AS rn
    FROM jobs j
)
SELECT job_id, doc_id, status, created_at
FROM ranked_jobs
WHERE rn = 1;"""
