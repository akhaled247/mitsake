"""Assert and record the frozen native extension before launching the panel."""
from __future__ import annotations

import hashlib
import importlib
import os
import runpy
import sys
from pathlib import Path


def main() -> None:
    expected = Path(os.environ["M794_EXPECTED_NATIVE_EXTENSION"]).resolve()
    script = Path(sys.argv[1]).resolve()
    native_module = importlib.import_module("scrabble_native.scrabble_native")
    loaded = Path(native_module.__file__).resolve()
    if loaded != expected:
        raise SystemExit(f"wrong native extension loaded: {loaded}; expected {expected}")
    h = hashlib.sha256(loaded.read_bytes()).hexdigest()
    expected_hash = os.environ["M794_EXPECTED_NATIVE_SHA256"]
    if h != expected_hash:
        raise SystemExit(f"native extension hash mismatch: {h}")
    os.environ["M794_LOADED_NATIVE_SHA256"] = h
    sys.argv = [str(script), *sys.argv[2:]]
    runpy.run_path(str(script), run_name="__main__")


if __name__ == "__main__":
    main()
