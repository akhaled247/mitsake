"""Verify the arm-specific native module before entering the frozen panel."""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import runpy
import sys

import scrabble_native


def main() -> None:
    native_path = Path(scrabble_native.__file__).resolve()
    digest = hashlib.sha256(native_path.read_bytes()).hexdigest()
    expected = os.environ["M938_EXPECTED_NATIVE_SHA256"]
    if digest != expected:
        raise RuntimeError(f"wrong native extension: {native_path} sha256={digest}")
    record = Path(os.environ["M938_EXTENSION_RECORD"])
    record.write_text(json.dumps({"path": str(native_path), "sha256": digest}, indent=2) + "\n")
    panel = os.environ["M938_PANEL_SCRIPT"]
    sys.argv = [panel, *sys.argv[1:]]
    runpy.run_path(panel, run_name="__main__")


if __name__ == "__main__":
    main()
