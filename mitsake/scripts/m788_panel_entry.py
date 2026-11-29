"""Verify the frozen M788 native extension before entering EX-043."""

from __future__ import annotations

import hashlib
import importlib
import os
import runpy
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def main() -> None:
    expected = Path(os.environ["M788_EXPECTED_NATIVE_EXTENSION"]).resolve()
    script = Path(sys.argv[1]).resolve()
    module = importlib.import_module("scrabble_native.scrabble_native")
    loaded = Path(module.__file__).resolve()
    if loaded != expected:
        raise SystemExit(f"wrong native extension loaded: {loaded}; expected {expected}")
    actual_hash = hashlib.sha256(loaded.read_bytes()).hexdigest()
    if actual_hash != os.environ["M788_EXPECTED_NATIVE_SHA256"]:
        raise SystemExit(f"native extension hash mismatch: {actual_hash}")
    os.environ["M788_LOADED_NATIVE_SHA256"] = actual_hash
    sys.argv = [str(script), *sys.argv[2:]]
    runpy.run_path(str(script), run_name="__main__")


if __name__ == "__main__":
    main()
