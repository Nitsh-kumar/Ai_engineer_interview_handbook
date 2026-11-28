from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import sys

import pytest


@pytest.fixture
def load_lab():
    def load(relative_path: str):
        path = Path(__file__).resolve().parents[1] / relative_path
        name = "lab_" + path.stem
        spec = spec_from_file_location(name, path)
        if spec is None or spec.loader is None:
            raise ImportError(f"Unable to load lab module: {path}")
        module = module_from_spec(spec)
        sys.modules[name] = module
        spec.loader.exec_module(module)
        return module

    return load
