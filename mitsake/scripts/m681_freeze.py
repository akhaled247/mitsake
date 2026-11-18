"""Create the M681 source/native/lexicon freeze before local state seeds."""
from __future__ import annotations

import hashlib
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
OUT = EXP / "M-681_implementation_freeze.json"
SOURCES = (
    "ai-vault-scrabble/AI_Vault/experiments/M-681_public_information_root_search_preregistration.md",
    "mitsake/scripts/m681_freeze.py",
    "mitsake/scripts/m681_collect.py",
    "mitsake/scripts/m681_freeze_cohort.py",
    "mitsake/scripts/m681_run.py",
    "mitsake/scripts/m681_freeze_development.py",
    "mitsake/tests/test_m681_root_policy.py",
    "mitsake/scrabble_engine/m681_root_policy.py",
    "mitsake/scrabble_engine/m681_oracle.py",
    "mitsake/scrabble_engine/m675_exact_search.py",
    "mitsake/scrabble_engine/m675_information_set.py",
    "mitsake/scrabble_engine/agents.py",
    "mitsake/scrabble_engine/game.py",
    "mitsake/scrabble_engine/evaluate.py",
    "mitsake/scrabble_engine/moves.py",
    "mitsake/scrabble_engine/board.py",
    "mitsake/scrabble_engine/rules.py",
    "mitsake/scrabble_engine/tiles.py",
    "mitsake/scrabble_engine/endgame.py",
    "mitsake/scrabble_engine/klv2_reader.py",
    "mitsake/scrabble_engine/kwg_reader.py",
)


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def freeze() -> None:
    if OUT.exists():
        raise FileExistsError(f"refusing to overwrite M681 freeze: {OUT}")
    rows = []
    for relative in SOURCES:
        path = ROOT / relative
        if not path.is_file():
            raise FileNotFoundError(f"required M681 source missing: {relative}")
        rows.append({"path": relative, "bytes": path.stat().st_size, "sha256": digest(path)})
    spec = importlib.util.find_spec("scrabble_native")
    if spec is None or not spec.origin:
        raise RuntimeError("pinned Rust extension scrabble_native is unavailable")
    native = Path(spec.origin).resolve()
    lexicon = ROOT / "mitsake/lexicons/nwl23.txt"
    leave_table = ROOT / ".tools/macondo-v0.13.8/data/lexica/gaddag/NWL23.klv2"
    payload = {
        "experiment": "M681",
        "status": "FROZEN_PRE_COLLECTION",
        "frozen_files": rows,
        "native_extension": str(native),
        "native_bytes": native.stat().st_size,
        "native_sha256": digest(native),
        "lexicon_path": str(lexicon.resolve()),
        "lexicon_bytes": lexicon.stat().st_size,
        "lexicon_sha256": digest(lexicon),
        "leave_table_path": str(leave_table.resolve()),
        "leave_table_bytes": leave_table.stat().st_size,
        "leave_table_sha256": digest(leave_table),
        "search_caps": {"expansions": 250000, "seconds": 60, "rss_bytes": 2147483648},
        "seed_block": [6810201, 6810240],
    }
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
    payload["freeze_sha256"] = hashlib.sha256(canonical).hexdigest()
    OUT.write_text(json.dumps(payload, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"freeze": str(OUT.relative_to(ROOT)),
                      "freeze_sha256": payload["freeze_sha256"],
                      "source_files": len(rows), "native_sha256": payload["native_sha256"],
                      "lexicon_sha256": payload["lexicon_sha256"]}, indent=2))


if __name__ == "__main__":
    freeze()
