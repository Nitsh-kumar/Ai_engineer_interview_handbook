import json
from typing import Iterable, Iterator

def stream_valid_jsonl_batches(lines: Iterable[str], batch_size: int = 100) -> Iterator[list[dict]]:
    '''Lazily parses JSONL records and yields bounded batches without loading the full file into memory.'''
    if batch_size <= 0:
        raise ValueError("batch_size must be > 0")
    batch: list[dict] = []
    for raw_line in lines:
        stripped = raw_line.strip()
        if not stripped:
            continue
        record = json.loads(stripped)
        if not isinstance(record, dict):
            raise ValueError("Each JSONL line must decode to a JSON object")
        batch.append(record)
        if len(batch) == batch_size:
            yield batch
            batch = []
    if batch:
        yield batch
