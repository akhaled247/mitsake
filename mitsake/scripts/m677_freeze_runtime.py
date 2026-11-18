"""Hash the M677 parity and local latency implementation before its run."""
from __future__ import annotations

import hashlib
import importlib.util
import json
import platform
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
OUT = EXP / "M-677_runtime_implementation_freeze_v3.json"
SOURCES = (
    ROOT / "mitsake/scrabble_engine/m677_streaming_likelihood.py",
    ROOT / "mitsake/scrabble_engine/exact_rack_belief.py",
    ROOT / "mitsake/scrabble_engine/opponent_belief.py",
    ROOT / "mitsake/scrabble_engine/native_bridge.py",
    ROOT / "mitsake/scrabble_native/src/lib.rs",
    ROOT / "mitsake/scrabble_native/src/movegen.rs",
    ROOT / "mitsake/scripts/m677_runtime_parity.py",
    ROOT / "mitsake/tests/test_m677_streaming_likelihood.py",
    Path(__file__).resolve(),
)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    if OUT.exists():
        raise SystemExit("refusing to overwrite the M677 source freeze")
    expected_python = (ROOT / "mitsake/.venv/Scripts/python.exe").resolve()
    if Path(sys.executable).resolve() != expected_python:
        raise SystemExit("use the pinned mitsake virtualenv")
    import scrabble_native

    native_spec = importlib.util.find_spec("scrabble_native.scrabble_native")
    if native_spec is None or not native_spec.origin:
        raise SystemExit("native extension unavailable")
    native = Path(native_spec.origin).resolve()
    if not hasattr(scrabble_native, "softmax_action_probabilities_streaming"):
        raise SystemExit("native streaming reducer export unavailable")
    payload = {
        "experiment_id": "M-677",
        "status": "FROZEN_PRE_LOCAL_RUN",
        "seeds": [6770001, 6770020],
        "command": ".venv\\Scripts\\python.exe scripts\\m677_runtime_parity.py",
        "python_executable": str(expected_python),
        "python_version": sys.version,
        "platform": platform.platform(),
        "native_extension": str(native),
        "native_extension_sha256": sha256(native),
        "sources": [
            {"path": str(path.relative_to(ROOT)), "bytes": path.stat().st_size,
             "sha256": sha256(path)}
            for path in SOURCES
        ],
    }
    OUT.write_text(json.dumps(payload, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(payload, indent=2))


if __name__ == "__main__":
    main()
