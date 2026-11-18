"""Write the one-shot M731 implementation freeze before fixture collection."""
from __future__ import annotations

import hashlib
import json
import os
import platform
import sys
from pathlib import Path

ENGINE = Path(__file__).resolve().parents[1]
REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ENGINE))
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
OUT = EXP / "M-731_implementation_freeze.json"
FILES = (
    "mitsake/scripts/m731_freeze.py",
    "mitsake/scripts/m731_collect_roots.py",
    "mitsake/scripts/m731_score_roots.py",
    "mitsake/scripts/m731_analyze.py",
    "mitsake/scrabble_engine/m731_oracle.py",
    "mitsake/scrabble_engine/m699_belief_dag.py",
    "mitsake/scrabble_engine/m675_exact_search.py",
    "mitsake/scrabble_engine/m675_information_set.py",
    "mitsake/scrabble_engine/m675_oracle.py",
    "mitsake/scrabble_engine/m692_public_data.py",
    "mitsake/scrabble_engine/game.py",
    "mitsake/scrabble_engine/agents.py",
    "mitsake/scrabble_engine/board.py",
    "mitsake/scrabble_engine/moves.py",
    "mitsake/scrabble_engine/native_bridge.py",
    "mitsake/scrabble_engine/move_gen_context.py",
    "mitsake/scrabble_engine/evaluate.py",
    "mitsake/scrabble_engine/tiles.py",
    "mitsake/scrabble_engine/lexicon.py",
    "mitsake/tests/test_m731_information_set.py",
    "ai-vault-scrabble/AI_Vault/experiments/M-731_bag_one_information_set_regret_preregistration.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-731_preregistration_amendment01_synthetic_tier1.md",
)


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    if OUT.exists():
        raise FileExistsError("M731 source freeze already exists")
    for split in ("fixture", "development", "heldout"):
        if (EXP / f"M-731_{split}_roots.json").exists() or (EXP / f"M-731_{split}_values.jsonl").exists():
            raise RuntimeError("M731 data exists before implementation freeze")
    frozen_files = []
    for relative in FILES:
        path = REPO / relative
        frozen_files.append({"path": relative, "bytes": path.stat().st_size, "sha256": sha(path)})
    import scrabble_native
    effective_engine = os.environ.get("SCRABBLE_ENGINE", "rust").strip().lower()
    if effective_engine != "rust":
        raise RuntimeError("M731 requires the registered Rust engine baseline")
    native_files = sorted(Path(scrabble_native.__file__).resolve().parent.glob("*.pyd"))
    if len(native_files) != 1:
        raise RuntimeError(f"expected exactly one loaded Rust extension, found {len(native_files)}")
    native_path = native_files[0]
    lexicon_path = REPO / "mitsake" / "lexicons" / "nwl23.txt"
    if not lexicon_path.is_file():
        from scrabble_engine.lexicon import default_lexicon_path
        lexicon_path = Path(default_lexicon_path()).resolve()
    prereg_path = EXP / "M-731_bag_one_information_set_regret_preregistration.md"
    amendment_path = EXP / "M-731_preregistration_amendment01_synthetic_tier1.md"
    payload = {
        "experiment": "M731", "status": "FROZEN_PRE_FIXTURE",
        "primary_family": "Search structure and endgame solving",
        "python": platform.python_version(),
        "platform": platform.platform(),
        "scrabble_engine_env": os.environ.get("SCRABBLE_ENGINE"),
        "effective_engine": effective_engine,
        "preregistration_sha256": sha(prereg_path),
        "preregistration_amendment01_sha256": sha(amendment_path),
        "native_binary": {"path": str(native_path.relative_to(REPO)), "bytes": native_path.stat().st_size,
                          "sha256": sha(native_path)},
        "lexicon": {"path": str(lexicon_path.relative_to(REPO)), "bytes": lexicon_path.stat().st_size,
                    "sha256": sha(lexicon_path)},
        "search_agent_config": {
            "seed": "source_seed", "candidates": 6, "trials": 4,
            "exact_endgame": True, "exact_endgame_tile_threshold": 6,
            "opponent_rack_model": "uniform", "reply_eval": "max_score",
            "rollout_utility": "legacy", "rollout_depth": 1,
            "reject_score_sacrifice_override": True,
        },
        "caps": {"max_expansions_per_root": 250000,
                 "max_wall_seconds_per_root": 60.0,
                 "max_rss_bytes": 2 * 1024**3},
        "frozen_files": frozen_files,
    }
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
    payload["freeze_sha256"] = hashlib.sha256(canonical).hexdigest()
    OUT.write_text(json.dumps(payload, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": payload["status"], "frozen_files": len(frozen_files),
                      "freeze_sha256": payload["freeze_sha256"],
                      "native_sha256": sha(native_path), "lexicon_sha256": sha(lexicon_path)}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
