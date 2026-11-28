import asyncio
import json
import sqlite3
from pathlib import Path

import pytest

LAB_PATH = 'applied-ai/05_5_structure_aware_recursive_chunker_with_strict_overlap_budget_and_codec_aware_token_reconstruction.py'
def test_chunker_enforces_overlap_inside_the_token_budget(load_lab):
    module = load_lab(LAB_PATH)
    chunks = module.recursive_token_chunker(
        "a b c d\n\ne f g h", max_tokens=4, overlap_tokens=2
    )

    assert [chunk["text"] for chunk in chunks] == ["a b c d", "c d e f", "e f g h"]
    assert all(chunk["token_count"] <= 4 for chunk in chunks)
    with pytest.raises(ValueError):
        module.recursive_token_chunker("text", max_tokens=4, overlap_tokens=4)
