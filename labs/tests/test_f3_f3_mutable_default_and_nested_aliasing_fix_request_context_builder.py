import asyncio
import json
import sqlite3
from pathlib import Path

import pytest

LAB_PATH = 'python-backend/f3_f3_mutable_default_and_nested_aliasing_fix_request_context_builder.py'
def test_request_contexts_do_not_share_nested_mutable_state(load_lab):
    module = load_lab(LAB_PATH)
    template = {"messages": [{"role": "system", "content": "base"}]}
    first = module.build_request_context_safe("one", template)
    second = module.build_request_context_safe("two", template)

    first["messages"][0]["content"] = "changed"
    first["tags"].append("seen")
    assert second["messages"][0]["content"] == "base"
    assert second["tags"] == []
    assert template["messages"][0]["content"] == "base"
