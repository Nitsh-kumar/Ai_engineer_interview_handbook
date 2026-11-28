import asyncio
import json
import sqlite3
from pathlib import Path

import pytest

LAB_PATH = 'applied-ai/02_2_reciprocal_rank_fusion_rrf_plus_deduplication_in_pure_python.py'
def test_rrf_deduplicates_each_list_and_breaks_ties_deterministically(load_lab):
    module = load_lab(LAB_PATH)
    tied = module.reciprocal_rank_fusion(
        [[{"chunk_id": "b"}], [{"chunk_id": "a"}]], top_n=2
    )
    assert [item["chunk_id"] for item in tied] == ["a", "b"]

    fused = module.reciprocal_rank_fusion(
        [[{"chunk_id": "x"}, {"chunk_id": "y"}, {"chunk_id": "x"}]],
        top_n=2,
    )
    assert [item["chunk_id"] for item in fused] == ["x", "y"]
    assert fused[0]["rrf_score"] == round(1 / 61, 6)
