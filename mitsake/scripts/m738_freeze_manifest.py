"""Create the immutable M738 code/runtime/champion freeze before seed reservation."""
from __future__ import annotations

import hashlib
import importlib
import json
import platform
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
OUT = EXP / "M-738_implementation_freeze_v05.json"
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
FILES = (
    "scrabble_engine/m738_qd.py", "scrabble_engine/m738_exact.py",
    "scrabble_engine/m738_oracle.py", "scrabble_engine/m738_discovery.py",
    "scrabble_engine/m738_analysis.py", "scrabble_engine/m675_exact_search.py",
    "scrabble_engine/m675_information_set.py", "scrabble_engine/m675_oracle.py",
    "scrabble_engine/agents.py", "scrabble_engine/native_bridge.py",
    "scripts/m735_discovery.py", "scripts/m377_paired_sequential_move_identification.py",
    "scripts/m738_collect_roots.py", "scripts/m738_freeze_pairs.py",
    "scripts/m738_score_exact.py", "scripts/m738_analyze_results.py",
    "scripts/m738_freeze_manifest.py", "scripts/m738_tier2_fixture.py",
    "tests/test_m738_qd.py", "pyproject.toml", "scrabble_native/Cargo.toml",
    "scrabble_native/Cargo.lock", "scrabble_native/src/lib.rs",
    "scrabble_native/src/search.rs", "scrabble_native/src/game.rs",
    "scrabble_native/src/endgame.rs", "scrabble_native/src/ismcts.rs",
)


def _hash(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def freeze() -> dict:
    if OUT.exists():
        raise FileExistsError("M738 implementation freeze already exists")
    champion = REPO / "ai-vault-scrabble" / "AI_Vault" / "CHAMPION_REGISTRY.md"
    from scrabble_engine.lexicon import default_lexicon_path
    native = importlib.import_module("scrabble_native")
    native_package = Path(native.__file__).resolve().parent
    native_path = next(native_package.glob("scrabble_native*.pyd"))
    lexicon = default_lexicon_path().resolve()
    files = {str(path.relative_to(REPO)).replace("\\", "/"): _hash(path)
             for path in (ROOT / relative for relative in FILES)}
    payload = {
        "experiment": "M738", "status": "IMPLEMENTATION_FROZEN_PRE_SOURCE",
        "python": sys.version, "platform": platform.platform(),
        "champion_id": "champion-guarded-legacy-depth1",
        "champion_registry_sha256": _hash(champion),
        "lexicon": str(lexicon.relative_to(REPO)).replace("\\", "/"),
        "lexicon_sha256": _hash(lexicon),
        "native_extension": str(native_path),
        "native_extension_sha256": _hash(native_path),
        "source_files": files,
        "limits": {"fixture_seconds": 900, "per_root_seconds": 120,
                   "per_root_expansions": 250000, "per_root_rss_bytes": 2147483648,
                   "aggregate_seconds": 14400},
        "seed_reservations": [],
    }
    payload["freeze_sha256"] = hashlib.sha256(json.dumps(
        payload, sort_keys=True, separators=(",", ":"), ensure_ascii=True
    ).encode("ascii")).hexdigest()
    OUT.write_text(json.dumps(payload, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    return {"status": payload["status"], "freeze_sha256": payload["freeze_sha256"],
            "file_count": len(files)}


if __name__ == "__main__":
    print(json.dumps(freeze(), indent=2))
