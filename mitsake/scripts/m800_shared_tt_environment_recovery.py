"""M800: one-shot shared-PEG-TT diagnostic on untouched M799 positions."""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import os
import platform
import statistics
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
VAULT = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
sys.path.insert(0, str(ROOT / "mitsake"))
sys.path.insert(0, str(ROOT / "mitsake" / "scripts"))
os.environ["SCRABBLE_ENGINE"] = "rust"

from scrabble_engine.agents import SearchAgent, rust_engine_enabled
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from m797_peg1_shared_tt_pilot import action_key, run_arm

PREREG = VAULT / "M-800_shared_tt_environment_recovery_preregistration.md"
M799_FREEZE = VAULT / "M-799_sustained_one_tile_shared_tt_freeze.json"
M799_POSITIONS = VAULT / "M-799_sustained_one_tile_shared_tt_positions.json"
FREEZE = VAULT / "M-800_shared_tt_environment_recovery_freeze.json"
RESULTS = VAULT / "M-800_shared_tt_environment_recovery_results.json"
PROGRESS = VAULT / "M-800_shared_tt_environment_recovery_progress.jsonl"
CAP_MS = 6000.0


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def write_once(path: Path, value: object) -> None:
    if path.exists():
        raise SystemExit(f"refusing to overwrite frozen M800 artifact: {path}")
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    tmp.replace(path)


def main() -> int:
    for path in (FREEZE, RESULTS, PROGRESS):
        if path.exists():
            raise SystemExit(f"refusing to overwrite M800 artifact: {path}")
    if not PREREG.is_file() or not M799_FREEZE.is_file() or not M799_POSITIONS.is_file():
        raise SystemExit("M800 preregistration or immutable M799 inputs are missing")
    if not rust_engine_enabled():
        raise SystemExit("M800 requires SCRABBLE_ENGINE=rust")
    import scrabble_native
    if not hasattr(scrabble_native, "last_depth2_root_movegen_ms"):
        raise SystemExit(f"native extension lacks depth-2 accessor: {scrabble_native.__file__}")

    parser = argparse.ArgumentParser()
    parser.add_argument("--preflight", action="store_true")
    args = parser.parse_args()
    lexicon = get_cached_lexicon(default_lexicon_path())
    lexicon_path = Path(lexicon.path).resolve()
    if args.preflight:
        for shared in (False, True):
            SearchAgent(
                seed=1, candidates=12, trials=64, exact_endgame=False,
                rollout_depth=2, rollout_depth_ms_cap=CAP_MS,
                candidate_pool="equity_score_union", depth2_peg1_iterative_tt=True,
                depth2_peg1_shared_tt=shared,
            )
        print(json.dumps({
            "experiment_id": "M-800", "preflight": "PASS",
            "python": sys.executable, "native_extension": scrabble_native.__file__,
            "depth2_accessor": True, "games_played": 0, "search_calls": 0,
            "official_match_seeds_reserved": False,
        }, sort_keys=True))
        return 0

    m799_freeze = json.loads(M799_FREEZE.read_text(encoding="utf-8"))
    frozen_positions = json.loads(M799_POSITIONS.read_text(encoding="utf-8"))
    if frozen_positions.get("position_count") != 8 or len(frozen_positions.get("positions", [])) != 8:
        raise SystemExit("M799 frozen position cohort is not the preregistered eight states")
    if frozen_positions.get("status") != "POSITIONS_FROZEN_BEFORE_SEARCH":
        raise SystemExit("M799 position cohort is not marked frozen before search")
    rows = frozen_positions["positions"][1:]
    if len(rows) != 7 or rows[0]["seed"] != 7990002:
        raise SystemExit("M800 recovery cohort does not match the registered untouched seven states")

    helper_path = Path(__import__("m797_peg1_shared_tt_pilot").__file__).resolve()
    source_files = (
        Path(__file__).resolve(), PREREG, helper_path,
        ROOT / "mitsake" / "scrabble_engine" / "agents.py",
        ROOT / "mitsake" / "scrabble_engine" / "game.py",
        ROOT / "mitsake" / "scrabble_engine" / "native_bridge.py",
        ROOT / "mitsake" / "scrabble_engine" / "moves.py",
        ROOT / "mitsake" / "scrabble_engine" / "search_stats.py",
        ROOT / "mitsake" / "scrabble_native" / "src" / "endgame.rs",
        ROOT / "mitsake" / "scrabble_native" / "src" / "game.rs",
        ROOT / "mitsake" / "scrabble_native" / "src" / "movegen.rs",
        ROOT / "mitsake" / "scrabble_native" / "src" / "rules.rs",
        ROOT / "mitsake" / "scrabble_native" / "src" / "search.rs",
        ROOT / "mitsake" / "scrabble_native" / "src" / "lib.rs",
        lexicon_path, M799_FREEZE, M799_POSITIONS,
    )
    hashes = {str(p.relative_to(ROOT)): sha256(p.read_bytes()) for p in source_files}
    write_once(FREEZE, {
        "experiment_id": "M-800", "status": "FROZEN_BEFORE_SEARCH",
        "registered_at_utc": datetime.now(timezone.utc).isoformat(),
        "source_hashes": hashes,
        "m799_freeze_sha256": sha256(M799_FREEZE.read_bytes()),
        "m799_positions_sha256": sha256(M799_POSITIONS.read_bytes()),
        "included_position_seeds": [r["seed"] for r in rows],
        "excluded_seed": 7990001,
        "excluded_reason": "first control invocation in M799 raised after native depth-2 call; result was not persisted",
        "official_match_seeds_reserved": False, "macondo_invocations": 0,
        "python": sys.version, "python_executable": sys.executable,
        "native_extension": scrabble_native.__file__, "platform": platform.platform(),
        "native_accessor_verified": True, "rust_engine_enabled": rust_engine_enabled(),
        "lexicon": {"name": lexicon.name, "path": str(lexicon_path), "sha256": hashes[str(lexicon_path.relative_to(ROOT))]},
        "decision_cap_ms": CAP_MS,
        "arms": {"control": {"shared_tt": False}, "treatment": {"shared_tt": True}},
    })

    result = {
        "experiment_id": "M-800", "status": "RUNNING",
        "freeze_sha256": sha256(FREEZE.read_bytes()),
        "position_count": len(rows), "search_calls": 0,
        "macondo_invocations": 0, "official_match_seeds_reserved": False,
        "position_results": [],
    }
    PROGRESS.write_text("", encoding="utf-8")
    failure = None
    with PROGRESS.open("a", encoding="utf-8") as progress:
        for index, row in enumerate(rows):
            game = Game.from_dict(copy.deepcopy(row["state"]), lexicon)
            game.assert_tile_invariant()
            arms = {}
            order = ["control", "treatment"] if index % 2 == 0 else ["treatment", "control"]
            for arm in order:
                try:
                    arms[arm] = run_arm(
                        row["state"], lexicon, shared=(arm == "treatment"),
                        arm_seed=80010000 + index,
                    )
                except Exception as exc:
                    failure = {
                        "position_index": index, "seed": row["seed"],
                        "arm": arm, "error_type": type(exc).__name__, "error": str(exc),
                        "native_accessor_present_after_error": hasattr(scrabble_native, "last_depth2_root_movegen_ms"),
                    }
                    break
                result["search_calls"] += 1
                record = {
                    "position_index": index, "local_seed": row["seed"], "arm": arm,
                    "search_call_completed": True,
                    "cap_hit": arms[arm]["stats"]["depth2_cap_hit"],
                    "worlds_completed": arms[arm]["stats"]["peg1_preendgame_worlds_completed"],
                    "cross_world_hits": arms[arm]["stats"]["peg1_iterative_tt_cross_world_hits"],
                }
                progress.write(json.dumps(record, sort_keys=True) + "\n")
                progress.flush()
            pair = {
                "position_index": index, "local_seed": row["seed"], "arm_order": order,
                "arms": arms, "complete_pair": len(arms) == 2,
            }
            if len(arms) == 2:
                pair["same_full_world_set"] = all(
                    not a["stats"]["depth2_cap_hit"]
                    and a["stats"]["peg1_preendgame_finalists"] == 4
                    and a["stats"]["peg1_preendgame_worlds_completed"] == 4 * row["descriptor"]["unseen_count"]
                    for a in arms.values()
                )
                pair["paired_action_match"] = arms["control"]["action"] == arms["treatment"]["action"]
            result["position_results"].append(pair)
            if failure:
                break

    result["failure"] = failure
    pairs = [r for r in result["position_results"] if r.get("complete_pair")]
    eligible = [r for r in pairs if r.get("same_full_world_set")]
    hits = sum(r["arms"]["treatment"]["stats"]["peg1_iterative_tt_cross_world_hits"] > 0 for r in pairs)
    nodes = [r["arms"]["treatment"]["stats"]["peg1_preendgame_nodes"] /
             max(1, r["arms"]["control"]["stats"]["peg1_preendgame_nodes"]) for r in eligible]
    walls = [r["arms"]["treatment"]["wall_ms_observed"] /
             max(1e-9, r["arms"]["control"]["wall_ms_observed"]) for r in eligible]
    criteria = {
        "at_least_six_full_pairs": len(eligible) >= 6,
        "cross_world_hits_in_at_least_four_treatment_positions": hits >= 4,
        "actions_match_on_every_complete_pair": all(r.get("paired_action_match", False) for r in pairs),
        "median_node_ratio_le_0_75": bool(nodes) and statistics.median(nodes) <= 0.75,
        "median_wall_ratio_le_0_85": bool(walls) and statistics.median(walls) <= 0.85,
    }
    result["mechanism_summary"] = {
        "complete_pairs": len(pairs), "full_pairs": len(eligible),
        "treatment_positions_with_cross_world_hits": hits,
        "median_node_ratio": statistics.median(nodes) if nodes else None,
        "median_wall_ratio": statistics.median(walls) if walls else None,
        "criteria": criteria,
    }
    result["status"] = "MECHANISM_GATE_PASS" if all(criteria.values()) else (
        "IMPLEMENTATION_OR_ENVIRONMENT_FAILURE" if failure else "MECHANISM_GATE_FAIL"
    )
    write_once(RESULTS, result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
