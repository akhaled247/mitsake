"""Create the M628 post-development code/data freeze before held-out access."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXPERIMENTS = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
RUNNER = ROOT / "mitsake" / "scripts" / "m628_shared_history_search.py"
ANALYZER = ROOT / "mitsake" / "scripts" / "m628_analyze_shared_history.py"
TESTS = ROOT / "mitsake" / "tests" / "test_m628_shared_history_search.py"
PREREG = EXPERIMENTS / "M-628_shared_history_search_preregistration.md"
DEV_RESULTS = EXPERIMENTS / "M-628_development_results.json"
DEV_ANALYSIS = EXPERIMENTS / "M-628_development_analysis.json"
FREEZE = EXPERIMENTS / "M-628_implementation_freeze.json"


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    if FREEZE.exists():
        raise FileExistsError(f"refusing to replace existing freeze: {FREEZE}")
    dev = json.loads(DEV_RESULTS.read_text(encoding="utf-8"))
    analysis = json.loads(DEV_ANALYSIS.read_text(encoding="utf-8"))
    if dev.get("status") != "COMPLETE" or analysis.get("status") != "ANALYZED":
        raise RuntimeError("development collection and analysis must be complete")
    if analysis.get("source_results_sha256") != digest(DEV_RESULTS):
        raise RuntimeError("development analysis does not match the collected result bytes")
    if dev.get("runner_sha256") != digest(RUNNER):
        raise RuntimeError("runner changed since development collection")
    if dev.get("preregistration_sha256") != digest(PREREG):
        raise RuntimeError("preregistration changed since development collection")

    source_files = {
        f"mitsake/scrabble_engine/{name}": digest(ROOT / "mitsake" / "scrabble_engine" / name)
        for name in ("game.py", "agents.py", "moves.py", "rules.py", "board.py", "tiles.py")
    }
    lexicon = ROOT / "mitsake" / "lexicons" / "nwl23.txt"
    freeze = {
        "experiment_id": "M-628",
        "status": "FROZEN_AFTER_DEVELOPMENT",
        "frozen_before_heldout_access": True,
        "preregistration_sha256": digest(PREREG),
        "runner_sha256": digest(RUNNER),
        "analyzer_sha256": digest(ANALYZER),
        "test_sha256": digest(TESTS),
        "source_sha256": source_files,
        "lexicon": {"path": "mitsake/lexicons/nwl23.txt", "sha256": digest(lexicon)},
        "seed_split": {
            "development": list(range(20270693, 20270713)),
            "heldout": list(range(20270713, 20270733)),
        },
        "world_sampling": {
            "proposal_seed": "(game_seed * 1_000_003 + turn_index * 9_176 + 628) mod 2^32",
            "proposal_cap": 512,
            "max_alternative_worlds": 64,
            "swap_count": "uniform integer 1..3",
            "common_draw_suffix": 14,
            "deduplicate_by": "opponent rack multiset",
        },
        "capture_and_compute_caps": {
            "turn_index_inclusive": [8, 35],
            "minimum_board_tiles": 8,
            "minimum_bag_tiles": 21,
            "legal_play_count_inclusive": [2, 64],
            "per_seed_seconds": 60,
            "aggregate_seconds": 1200,
        },
        "decision_and_value": {
            "policy": "deterministic Greedy self-play, then common Greedy root/opponent path",
            "continuation": "complete legal action support followed by one deterministic Greedy reply",
            "shared_value": "max action mean value over equally weighted retained worlds",
            "worldwise_value": "mean of per-world maximum action value",
            "action_tie_break": "lexicographically smallest (kind, tie_key(move))",
            "selected_group": "most distinct opponent racks, then smallest observation SHA-256",
        },
        "bootstrap": {"resamples": 20_000, "random_seed": 6282026, "cluster": "game seed"},
        "development_results_sha256": digest(DEV_RESULTS),
        "development_analysis_sha256": digest(DEV_ANALYSIS),
        "development_analysis": {
            "eligible_groups": analysis["eligible_group_seed_count"],
            "divergent_best_action_seeds": analysis["divergent_best_action_seed_count"],
            "mean_gap_zero_filled": analysis["mean_gap_points_zero_filled"],
            "timeout_seeds": analysis["timeout_seeds"],
            "primary_interval_available": analysis["primary_inference_available"],
        },
    }
    FREEZE.write_text(json.dumps(freeze, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"freeze": str(FREEZE), "sha256": digest(FREEZE)}, sort_keys=True))


if __name__ == "__main__":
    main()
