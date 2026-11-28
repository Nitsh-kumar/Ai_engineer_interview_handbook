import asyncio
import json
import sqlite3
from pathlib import Path

import pytest

LAB_PATH = 'applied-ai/03_3_vectorized_cosine_similarity_and_top_k_retrieval_in_numpy_zero_norm_safe.py'
def test_cosine_search_handles_empty_zero_norm_and_large_k(load_lab):
    np = pytest.importorskip("numpy")
    module = load_lab(LAB_PATH)
    matrix = np.array([[1.0, 0.0], [0.0, 0.0], [0.0, 1.0]])

    assert module.top_k_cosine_similarity(np.zeros(2), matrix) == []
    results = module.top_k_cosine_similarity(np.array([1.0, 0.0]), matrix, k=10)
    assert [index for index, _ in results] == [0, 2, 1]
    assert results[0][1] == pytest.approx(1.0)
    assert module.top_k_cosine_similarity(np.ones(2), np.empty((0, 2))) == []
