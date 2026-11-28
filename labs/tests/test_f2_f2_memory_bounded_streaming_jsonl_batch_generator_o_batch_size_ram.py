import asyncio
import json
import sqlite3
from pathlib import Path

import pytest

LAB_PATH = 'python-backend/f2_f2_memory_bounded_streaming_jsonl_batch_generator_o_batch_size_ram.py'
def test_jsonl_batches_are_lazy_bounded_and_validate_records(load_lab):
    module = load_lab(LAB_PATH)
    consumed = []

    def lines():
        for line in ('{"id": 1}', "", '{"id": 2}', '{"id": 3}'):
            consumed.append(line)
            yield line

    batches = module.stream_valid_jsonl_batches(lines(), batch_size=2)
    assert consumed == []
    assert next(batches) == [{"id": 1}, {"id": 2}]
    assert len(consumed) == 3
    assert list(batches) == [[{"id": 3}]]
    with pytest.raises(ValueError):
        list(module.stream_valid_jsonl_batches(["[]"]))
    with pytest.raises(ValueError):
        list(module.stream_valid_jsonl_batches([], batch_size=0))
