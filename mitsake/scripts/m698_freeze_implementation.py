"""Create the one-shot M698 implementation/environment freeze."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import platform
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
ENGINE = ROOT / "mitsake"
sys.path.insert(0, str(ENGINE))

SOURCES = (
    "mitsake/scrabble_engine/agents.py",
    "mitsake/scrabble_engine/board.py",
    "mitsake/scrabble_engine/endgame.py",
    "mitsake/scrabble_engine/game.py",
    "mitsake/scrabble_engine/lexicon.py",
    "mitsake/scrabble_engine/m675_exact_search.py",
    "mitsake/scrabble_engine/m675_information_set.py",
    "mitsake/scrabble_engine/m681_oracle.py",
    "mitsake/scrabble_engine/m698_search_audit.py",
    "mitsake/scrabble_engine/moves.py",
    "mitsake/scrabble_engine/native_bridge.py",
    "mitsake/scrabble_engine/rules.py",
    "mitsake/scrabble_engine/tiles.py",
    "mitsake/scrabble_native/Cargo.toml",
    "mitsake/scrabble_native/src/endgame.rs",
    "mitsake/scrabble_native/src/lib.rs",
    "mitsake/scrabble_native/src/movegen.rs",
    "mitsake/scrabble_native/src/search.rs",
    "mitsake/scripts/m698_choose_actions.py",
    "mitsake/scripts/m698_collect_public.py",
    "mitsake/scripts/m698_freeze_cohort.py",
    "mitsake/scripts/m698_freeze_implementation.py",
    "mitsake/scripts/m698_score_actions.py",
    "mitsake/scripts/m698_validate_tier1.py",
    "mitsake/tests/test_m675_information_set.py",
    "mitsake/tests/test_m681_root_policy.py",
    "mitsake/tests/test_m698_search_audit.py",
)


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    from scrabble_engine.lexicon import default_lexicon_path
    import scrabble_native.scrabble_native as native

    exp = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
    out = exp / "M-698_implementation_freeze.json"
    if out.exists():
        raise FileExistsError(f"refusing to overwrite implementation freeze: {out}")
    tier1_path = exp / "M-698_tier1_results.json"
    tier1 = json.loads(tier1_path.read_text(encoding="utf-8"))
    if tier1.get("tier1") != "PASS" or tier1.get("focused_pytest_return_code") != 0:
        raise SystemExit("M698 Tier 1 artifact is absent or failed")
    native_path = Path(native.__file__).resolve()
    if str(native_path) != tier1["native_extension_path"] or _sha(native_path) != tier1["native_extension_sha256"]:
        raise SystemExit("loaded native extension differs from Tier 1 smoke-tested binary")

    frozen_files = []
    for relative in SOURCES:
        path = ROOT / relative
        frozen_files.append({"path": relative, "bytes": path.stat().st_size,
                             "sha256": _sha(path)})
    lexicon_path = Path(default_lexicon_path()).resolve()
    rustc = subprocess.run(["rustc", "--version"], capture_output=True,
                           text=True, check=True, timeout=15).stdout.strip()
    result = {
        "experiment": "M698",
        "status": "IMPLEMENTATION_FROZEN_BEFORE_SEED_USE",
        "created_utc_date": "2026-11-17",
        "frozen_files": frozen_files,
        "tier1_results_sha256": _sha(tier1_path),
        "python_executable": sys.executable,
        "python_version": sys.version,
        "platform": platform.platform(),
        "rustc_version": rustc,
        "native_extension_path": str(native_path),
        "native_extension_sha256": _sha(native_path),
        "lexicon_path": str(lexicon_path),
        "lexicon_sha256": _sha(lexicon_path),
        "seed_frames": {
            "development": [6980201, 6980500],
            "heldout": [6981001, 6981300],
        },
        "agent_arms": {
            "control": {"candidates": 6, "trials": 4, "rollout_depth": 1,
                        "candidate_pool": "equity", "reply_eval": "max_score",
                        "rollout_utility": "legacy", "rollout_depth_ms_cap": 2500.0},
            "treatment": {"candidates": 6, "trials": 4, "rollout_depth": 2,
                          "candidate_pool": "equity", "reply_eval": "max_score",
                          "rollout_utility": "legacy", "rollout_depth_ms_cap": 2500.0},
            "shared": {"seed": "sha256 of canonical public root record, modulo 2^31",
                       "exact_endgame": True, "exact_endgame_tile_threshold": 6,
                       "consider_exchanges": False,
                       "optional_search_features": "disabled/default false"},
        },
        "exact_oracle_caps": {"expansions": 250000, "seconds": 60, "rss_bytes": 2147483648},
        "cohort_minimums": {"development": 6, "heldout": 8,
                             "minimum_distinct_source_games_per_split": 5},
        "seed_use_status": "NONE; Tier 1 used only synthetic fixture seed 698",
    }
    result["freeze_sha256"] = hashlib.sha256(
        json.dumps(result, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    out.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"freeze_sha256": result["freeze_sha256"],
                      "frozen_files": len(frozen_files),
                      "native_extension_sha256": result["native_extension_sha256"],
                      "lexicon_sha256": result["lexicon_sha256"]}, indent=2))


if __name__ == "__main__":
    main()
