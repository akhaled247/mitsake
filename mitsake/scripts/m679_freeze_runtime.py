"""Freeze the M679 Rust extension and paired local runtime runner."""
from __future__ import annotations

import hashlib
import importlib.util
import json
import platform
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))
OUT = ROOT / "ai-vault-scrabble/AI_Vault/experiments/M-679_runtime_freeze.json"
SOURCES = (
    ROOT / "mitsake/scrabble_native/src/lib.rs",
    ROOT / "mitsake/scrabble_native/src/movegen.rs",
    ROOT / "mitsake/scrabble_engine/native_bridge.py",
    ROOT / "mitsake/scrabble_engine/exact_rack_belief.py",
    ROOT / "mitsake/scrabble_engine/rack_support.py",
    ROOT / "mitsake/scripts/m679_runtime_local.py",
    ROOT / "mitsake/tests/test_m679_shared_superrack.py",
    Path(__file__).resolve(),
)


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    if OUT.exists():
        raise SystemExit("refusing to overwrite M679 runtime freeze")
    expected_python = (ROOT / "mitsake/.venv/Scripts/python.exe").resolve()
    if Path(sys.executable).resolve() != expected_python:
        raise SystemExit("use the pinned mitsake virtualenv")
    import scrabble_native

    native = importlib.util.find_spec("scrabble_native.scrabble_native")
    if native is None or not native.origin:
        raise SystemExit("native extension missing")
    native_path = Path(native.origin).resolve()
    if not hasattr(scrabble_native, "softmax_action_probabilities_shared_superrack"):
        raise SystemExit("shared super-rack native export missing")
    payload = {
        "experiment_id": "M-679",
        "status": "FROZEN_PRE_LOCAL_RUNTIME",
        "local_seed_range": [6790001, 6790020],
        "command": ".venv\\Scripts\\python.exe scripts\\m679_runtime_local.py",
        "python_executable": str(expected_python),
        "python_version": sys.version,
        "platform": platform.platform(),
        "native_extension": str(native_path),
        "native_extension_sha256": digest(native_path),
        "sources": [
            {"path": str(path.relative_to(ROOT)), "bytes": path.stat().st_size,
             "sha256": digest(path)}
            for path in SOURCES
        ],
    }
    OUT.write_text(json.dumps(payload, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(payload, indent=2))


if __name__ == "__main__":
    main()
