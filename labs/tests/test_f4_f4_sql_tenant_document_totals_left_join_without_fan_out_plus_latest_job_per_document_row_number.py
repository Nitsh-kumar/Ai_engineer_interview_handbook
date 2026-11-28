import asyncio
import json
import sqlite3
from pathlib import Path

import pytest

LAB_PATH = 'python-backend/f4_f4_sql_tenant_document_totals_left_join_without_fan_out_plus_latest_job_per_document_row_number.py'
def test_tenant_rollup_and_latest_job_queries_avoid_fanout(load_lab):
    module = load_lab(LAB_PATH)
    rollup_sql, latest_sql = module.QUERY.split("\n-- Part B:", 1)
    latest_sql = latest_sql.split("\n", 1)[1]
    db = sqlite3.connect(":memory:")
    db.executescript(
        "CREATE TABLE tenants (id INTEGER PRIMARY KEY, name TEXT);"
        "CREATE TABLE documents (id TEXT PRIMARY KEY, tenant_id INTEGER);"
        "CREATE TABLE jobs (id TEXT PRIMARY KEY, doc_id TEXT, status TEXT, created_at TEXT);"
        "INSERT INTO tenants VALUES (1, 'one'), (2, 'empty');"
        "INSERT INTO documents VALUES ('d1', 1), ('d2', 1);"
        "INSERT INTO jobs VALUES "
        "('j1', 'd1', 'COMPLETED', '2025-01-01'), "
        "('j2', 'd1', 'FAILED', '2025-01-01'), "
        "('j3', 'd2', 'COMPLETED', '2025-01-02');"
    )

    assert db.execute(rollup_sql).fetchall() == [(1, "one", 2, 2), (2, "empty", 0, 0)]
    assert sorted(db.execute(latest_sql).fetchall()) == [
        ("j2", "d1", "FAILED", "2025-01-01"),
        ("j3", "d2", "COMPLETED", "2025-01-02"),
    ]
