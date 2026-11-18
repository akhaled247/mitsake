"""Freeze M710's exact max-reply batch parity and latency inputs."""
from __future__ import annotations

import hashlib
import importlib.metadata
import json
import platform
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))

import scrabble_native
from scrabble_engine.lexicon import default_lexicon_path
from scrabble_engine.repo_layout import AI_VAULT_ROOT

EXPERIMENTS = AI_VAULT_ROOT / "experiments"
FREEZE = EXPERIMENTS / "M-710_implementation_freeze.json"
FILES = [
    "ai-vault-scrabble/AI_Vault/experiments/M-710_native_max_reply_batch_preregistration.md",
    "mitsake/scripts/m710_freeze.py",
    "mitsake/scripts/m710_runtime_batch.py",
    "mitsake/tests/test_m710_max_reply_batch.py",
    "mitsake/scrabble_engine/native_bridge.py",
    "mitsake/scrabble_engine/moves.py",
    "mitsake/scrabble_engine/game.py",
    "mitsake/scrabble_engine/agents.py",
    "mitsake/scrabble_engine/lexicon.py",
    "mitsake/scrabble_engine/tiles.py",
    "mitsake/pyproject.toml",
]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def document():
    extension = sorted(Path(scrabble_native.__file__).resolve().parent.glob("*.pyd"))[0]
    lexicon = Path(default_lexicon_path()).resolve()
    return {
        "experiment": "M710",
        "status": "FROZEN_PRE_COLLECTION",
        "purpose": "exact parity and latency test for native max-reply batching",
        "python": platform.python_version(),
        "pytest": importlib.metadata.version("pytest"),
        "source_sha256": {
            relative: digest(ROOT / relative) for relative in FILES
        },
        "native_extension": str(extension),
        "native_sha256": digest(extension),
        "lexicon": str(lexicon),
        "lexicon_sha256": digest(lexicon),
        "seed_range": [7100201, 7100220],
        "plies_before_snapshot": 12,
        "rack_support_count": 16,
        "paired_repetitions": 5,
        "latency_gate_median_ratio": 0.80,
        "latency_gate_state_wins": 15,
        "latency_gate_p90_ratio": 1.10,
    }


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "freeze"
    expected = document()
    if mode == "freeze":
        if FREEZE.exists():
            raise FileExistsError(f"refusing to overwrite M710 freeze: {FREEZE}")
        encoded = json.dumps(expected, sort_keys=True, separators=(",", ":")).encode()
        expected["freeze_sha256"] = hashlib.sha256(encoded).hexdigest()
        FREEZE.write_text(json.dumps(expected, sort_keys=True, indent=2) + "\n", encoding="utf-8")
        print(expected["freeze_sha256"])
    elif mode == "verify":
        frozen = json.loads(FREEZE.read_text(encoding="utf-8"))
        recorded = frozen.pop("freeze_sha256")
        encoded = json.dumps(frozen, sort_keys=True, separators=(",", ":")).encode()
        actual = hashlib.sha256(encoded).hexdigest()
        if actual != recorded or frozen != expected:
            raise SystemExit("M710 implementation freeze mismatch")
        print(recorded)
    else:
        raise SystemExit("usage: python scripts/m710_freeze.py [freeze|verify]")


if __name__ == "__main__":
    main()
