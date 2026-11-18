"""Freeze the M676 label-blind local latency probe before its seed run."""
from __future__ import annotations

import hashlib
import importlib.util
import json
import platform
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))

from scrabble_engine.lexicon import default_lexicon_path

EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
OUT = EXP / "M-676_runtime_implementation_freeze_v2.json"
SOURCES = (
    ROOT / "mitsake/scrabble_engine/exact_rack_belief.py",
    ROOT / "mitsake/scrabble_engine/m676_action_belief.py",
    ROOT / "mitsake/scrabble_engine/opponent_belief.py",
    ROOT / "mitsake/scripts/m676_runtime_feasibility.py",
    ROOT / "mitsake/tests/test_m676_exact_rack_belief.py",
    Path(__file__).resolve(),
)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    if OUT.exists():
        raise SystemExit(f"refusing to overwrite source freeze: {OUT}")
    if Path(sys.executable).resolve() != (ROOT / "mitsake/.venv/Scripts/python.exe").resolve():
        raise SystemExit("run with the repository's pinned mitsake/.venv Python")
    import scrabble_native

    native_spec = importlib.util.find_spec("scrabble_native.scrabble_native")
    if native_spec is None or not native_spec.origin:
        raise SystemExit("native extension is unavailable")
    native_path = Path(native_spec.origin).resolve()
    lexicon_candidates = [Path(default_lexicon_path()).resolve()]
    payload = {
        "experiment_id": "M-676",
        "status": "FROZEN_PRE_LOCAL_FEASIBILITY",
        "local_seed_range": [6760001, 6760020],
        "command": ".venv\\Scripts\\python.exe scripts\\m676_runtime_feasibility.py",
        "python_executable": str(Path(sys.executable).resolve()),
        "python_version": sys.version,
        "platform": platform.platform(),
        "native_extension": str(native_path),
        "native_extension_sha256": sha256(native_path),
        "native_exports_present": all(hasattr(scrabble_native, name) for name in (
            "softmax_action_probability", "last_depth2_root_movegen_ms"
        )),
        "lexicon_candidates": [
            {"path": str(path.resolve()), "sha256": sha256(path)}
            for path in lexicon_candidates
        ],
        "frozen_sources": [
            {"path": str(path.relative_to(ROOT)), "sha256": sha256(path), "bytes": path.stat().st_size}
            for path in SOURCES
        ],
    }
    OUT.write_text(json.dumps(payload, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(payload, indent=2))


if __name__ == "__main__":
    main()
