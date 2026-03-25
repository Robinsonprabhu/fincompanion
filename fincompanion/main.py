"""
Thin wrapper.

The real implementation lives in `fincompanion/backend/main.py` (rule-based agents + optional translation).
This wrapper makes `uvicorn main:app` work reliably from the project root.
"""

from __future__ import annotations

import importlib.util
import os
import sys
from types import ModuleType


_ROOT_DIR = os.path.dirname(__file__)
_BACKEND_DIR = os.path.join(_ROOT_DIR, "backend")
_BACKEND_MAIN_PATH = os.path.join(_BACKEND_DIR, "main.py")

# Make `backend/` discoverable so `companion_backend/` can be imported as a top-level package.
if _BACKEND_DIR not in sys.path:
    sys.path.insert(0, _BACKEND_DIR)


def _load_backend_main() -> ModuleType:
    spec = importlib.util.spec_from_file_location("backend_main", _BACKEND_MAIN_PATH)
    if spec is None or spec.loader is None:  # pragma: no cover
        raise RuntimeError("Failed to load backend main module")
    mod = importlib.util.module_from_spec(spec)
    sys.modules["backend_main"] = mod
    spec.loader.exec_module(mod)
    return mod


_backend_main = _load_backend_main()
app = _backend_main.app
