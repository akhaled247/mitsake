"""Create/verify the M711 implementation and runtime freeze."""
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

EXP = AI_VAULT_ROOT / "experiments"
FREEZE = EXP / "M-711_implementation_freeze.json"
FILES = [
    "ai-vault-scrabble/AI_Vault/experiments/M-711_batched_public_one_reply_root_ranking_preregistration.md",
    "mitsake/scrabble_engine/m711_one_reply.py",
    "mitsake/scrabble_engine/m709_one_reply.py",
    "mitsake/scripts/m711_collect_states.py",
    "mitsake/scripts/m711_freeze_cohort.py",
    "mitsake/scripts/m711_run.py",
    "mitsake/scripts/m711_freeze.py",
    "mitsake/scripts/m711_freeze_development.py",
    "mitsake/tests/test_m711_one_reply.py",
    "mitsake/tests/test_m709_one_reply.py",
    "mitsake/scrabble_engine/native_bridge.py",
    "mitsake/scrabble_engine/game.py",
    "mitsake/scrabble_engine/moves.py",
    "mitsake/scrabble_engine/evaluate.py",
    "mitsake/scrabble_engine/board.py",
    "mitsake/scrabble_engine/rules.py",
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
        "experiment": "M711",
        "status": "FROZEN_PRE_COLLECTION",
        "purpose": "fresh bounded one-reply root ranking using exact batched max-score replies",
        "python": platform.python_version(),
        "pytest": importlib.metadata.version("pytest"),
        "source_sha256": {relative: digest(ROOT / relative) for relative in FILES},
        "native_extension": str(extension),
        "native_sha256": digest(extension),
        "lexicon": str(lexicon),
        "lexicon_sha256": digest(lexicon),
        "seed_range": [7110201, 7110240],
        "development_seed_range": [7110201, 7110220],
        "heldout_seed_range": [7110221, 7110240],
        "selected_roots_per_split": 5,
        "max_seconds_per_root": 20,
        "max_combined_reply_expansions_per_root": 100_000,
    }


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "freeze"
    expected = document()
    if mode == "freeze":
        if FREEZE.exists():
            raise FileExistsError(f"refusing to overwrite M711 source freeze: {FREEZE}")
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
            raise SystemExit("M711 source/runtime freeze mismatch")
        print(recorded)
    else:
        raise SystemExit("usage: python scripts/m711_freeze.py [freeze|verify]")


if __name__ == "__main__":
    main()
