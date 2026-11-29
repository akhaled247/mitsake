"""M799: create reachable one-bag states with a sustained legal intervention."""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import os
import platform
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
VAULT = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
sys.path.insert(0, str(ROOT / "mitsake"))
sys.path.insert(0, str(ROOT / "mitsake" / "scripts"))
os.environ["SCRABBLE_ENGINE"] = "rust"

from scrabble_engine.agents import GreedyAgent, SearchAgent, rust_engine_enabled
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import generate_plays
from m797_peg1_shared_tt_pilot import action_key, run_arm

SEEDS = tuple(range(7990001, 7990009))
CAPTURE_WALL_SECONDS = 600.0
DECISION_CAP_MS = 6000.0
PREREG = VAULT / "M-799_sustained_one_tile_shared_tt_preregistration.md"
FREEZE = VAULT / "M-799_sustained_one_tile_shared_tt_freeze.json"
POSITIONS = VAULT / "M-799_sustained_one_tile_shared_tt_positions.json"
RESULTS = VAULT / "M-799_sustained_one_tile_shared_tt_results.json"
PROGRESS = VAULT / "M-799_sustained_one_tile_shared_tt_progress.jsonl"


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def write_once(path: Path, value: object) -> None:
    if path.exists():
        raise SystemExit(f"refusing to overwrite frozen M799 artifact: {path}")
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    tmp.replace(path)


def action_preference(play) -> tuple:
    return (play.score, action_key(play)["placements"])


def capture(lexicon) -> tuple[list[dict], list[dict]]:
    started = time.perf_counter()
    positions: list[dict] = []
    attempts: list[dict] = []
    for seed in SEEDS:
        if time.perf_counter() - started >= CAPTURE_WALL_SECONDS:
            raise SystemExit("M799 fixed local seed capture exceeded 600 seconds")
        game = Game.new(lexicon, seed=seed)
        greedy = GreedyAgent()
        attempt = {
            "seed": seed,
            "status": "RUNNING",
            "intervention_turns": 0,
            "intervention_unavailable_turns": 0,
        }
        for turn_index in range(120):
            if game.over:
                attempt["status"] = "GAME_ENDED_BEFORE_ONE_BAG"
                break
            bag_count = len(game.bag)
            if bag_count == 1:
                game.assert_tile_invariant()
                view = game.public_view(game.turn)
                unseen_count = sum(view.unseen.values())
                if unseen_count != view.opponent_rack_size + 1:
                    raise SystemExit(f"unseen-tile conservation failed at seed {seed}")
                positions.append({
                    "seed": seed,
                    "generation_turn_index": turn_index,
                    "position_reached_by": "sustained_legal_one_tile_intervention",
                    "state": game.to_dict(),
                    "root_player": game.turn,
                    "descriptor": {
                        "bag_count": bag_count,
                        "root_rack_size": len(game.racks[game.turn]),
                        "opponent_rack_size": len(game.racks[1 - game.turn]),
                        "unseen_count": unseen_count,
                        "board_tiles": game.board.tile_count(),
                        "intervention_turns": attempt["intervention_turns"],
                        "intervention_unavailable_turns": attempt["intervention_unavailable_turns"],
                    },
                })
                attempt["status"] = "CAPTURED_ONE_BAG_STATE"
                break

            view = game.public_view(game.turn)
            move = None
            if 1 < bag_count <= 20:
                single_tile = [
                    play for play in generate_plays(view.board, view.rack, view.lexicon)
                    if len(play.placements) == 1
                ]
                if single_tile:
                    move = max(single_tile, key=action_preference)
                    attempt["intervention_turns"] += 1
                else:
                    attempt["intervention_unavailable_turns"] += 1
            if move is None:
                move = greedy.choose(view)
            old_bag = len(game.bag)
            game.apply(move)
            game.assert_tile_invariant()
            if 1 < old_bag <= 20 and len(move.placements) == 1 and len(game.bag) != old_bag - 1:
                raise SystemExit(f"one-tile intervention failed to decrement bag at seed {seed}")
        else:
            attempt["status"] = "TURN_LIMIT"
        attempts.append(attempt)
    return positions, attempts


def main() -> int:
    for path in (FREEZE, POSITIONS, RESULTS, PROGRESS):
        if path.exists():
            raise SystemExit(f"refusing to overwrite M799 artifact: {path}")
    if not PREREG.is_file():
        raise SystemExit(f"missing M799 preregistration: {PREREG}")
    if not rust_engine_enabled():
        raise SystemExit("M799 requires SCRABBLE_ENGINE=rust")

    parser = argparse.ArgumentParser()
    parser.add_argument("--preflight", action="store_true")
    args = parser.parse_args()
    lexicon = get_cached_lexicon(default_lexicon_path())
    lexicon_path = Path(lexicon.path).resolve()
    if not lexicon_path.is_file():
        raise SystemExit(f"NWL23 asset missing: {lexicon_path}")
    if args.preflight:
        for shared in (False, True):
            SearchAgent(
                seed=1, candidates=12, trials=64, exact_endgame=False,
                rollout_depth=2, rollout_depth_ms_cap=DECISION_CAP_MS,
                candidate_pool="equity_score_union", depth2_peg1_iterative_tt=True,
                depth2_peg1_shared_tt=shared,
            )
        print(json.dumps({
            "experiment_id": "M-799", "preflight": "PASS",
            "rust_engine": rust_engine_enabled(), "games_played": 0,
            "search_calls": 0, "macondo_invocations": 0,
            "official_match_seeds_reserved": False,
        }, sort_keys=True))
        return 0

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
        lexicon_path,
    )
    hashes = {str(p.relative_to(ROOT)): sha256(p.read_bytes()) for p in source_files}
    write_once(FREEZE, {
        "experiment_id": "M-799", "status": "FROZEN_BEFORE_POSITION_COLLECTION",
        "registered_at_utc": datetime.now(timezone.utc).isoformat(),
        "source_hashes": hashes, "local_position_seeds": list(SEEDS),
        "official_match_seeds_reserved": False, "macondo_invocations": 0,
        "python": sys.version, "platform": platform.platform(),
        "rust_engine_enabled": rust_engine_enabled(),
        "lexicon": {"name": lexicon.name, "path": str(lexicon_path), "sha256": hashes[str(lexicon_path.relative_to(ROOT))]},
        "decision_cap_ms": DECISION_CAP_MS,
        "target_policy": "Greedy above bag 20; at bag 2..20 choose highest-scoring legal one-tile play when available; otherwise Greedy",
    })

    capture_started = time.perf_counter()
    positions, attempts = capture(lexicon)
    write_once(POSITIONS, {
        "experiment_id": "M-799", "status": "POSITIONS_FROZEN_BEFORE_SEARCH",
        "position_count": len(positions), "attempts": attempts,
        "capture_elapsed_seconds": round(time.perf_counter() - capture_started, 3),
        "positions": positions,
    })
    result = {
        "experiment_id": "M-799",
        "status": "GENERATOR_FEASIBILITY_FAILED" if len(positions) < 6 else "RUNNING",
        "freeze_sha256": sha256(FREEZE.read_bytes()),
        "positions_sha256": sha256(POSITIONS.read_bytes()),
        "position_count": len(positions), "search_calls": 0,
        "macondo_invocations": 0, "official_match_seeds_reserved": False,
        "position_results": [],
    }
    PROGRESS.write_text("", encoding="utf-8")
    if len(positions) < 6:
        write_once(RESULTS, result)
        return 0

    with PROGRESS.open("a", encoding="utf-8") as progress:
        for index, row in enumerate(positions):
            arms = {}
            order = ["control", "treatment"] if index % 2 == 0 else ["treatment", "control"]
            for arm in order:
                arms[arm] = run_arm(
                    row["state"], lexicon, shared=(arm == "treatment"),
                    arm_seed=79910000 + index,
                )
                result["search_calls"] += 1
                progress.write(json.dumps({
                    "position_index": index, "local_seed": row["seed"], "arm": arm,
                    "cap_hit": arms[arm]["stats"]["depth2_cap_hit"],
                    "worlds_completed": arms[arm]["stats"]["peg1_preendgame_worlds_completed"],
                    "cross_world_hits": arms[arm]["stats"]["peg1_iterative_tt_cross_world_hits"],
                }, sort_keys=True) + "\n")
                progress.flush()
            full = all(
                not arm["stats"]["depth2_cap_hit"]
                and arm["stats"]["peg1_preendgame_finalists"] == 4
                and arm["stats"]["peg1_preendgame_worlds_completed"] == 4 * row["descriptor"]["unseen_count"]
                for arm in arms.values()
            )
            result["position_results"].append({
                "position_index": index, "local_seed": row["seed"], "arm_order": order,
                "arms": arms, "same_full_world_set": full,
                "paired_action_match": arms["control"]["action"] == arms["treatment"]["action"],
            })
    rows = result["position_results"]
    eligible = [r for r in rows if r["same_full_world_set"]]
    treatment_hits = sum(r["arms"]["treatment"]["stats"]["peg1_iterative_tt_cross_world_hits"] > 0 for r in rows)
    import statistics
    node_ratios = [
        r["arms"]["treatment"]["stats"]["peg1_preendgame_nodes"] /
        max(1, r["arms"]["control"]["stats"]["peg1_preendgame_nodes"])
        for r in eligible
    ]
    wall_ratios = [
        r["arms"]["treatment"]["wall_ms_observed"] /
        max(1e-9, r["arms"]["control"]["wall_ms_observed"])
        for r in eligible
    ]
    criteria = {
        "treatment_complete_full_worlds_at_least_six_positions": len(eligible) >= 6,
        "cross_world_hits_at_least_four_positions": treatment_hits >= 4,
        "paired_actions_match_on_full_positions": all(r["paired_action_match"] for r in eligible),
        "median_node_ratio_le_0_75": bool(node_ratios) and statistics.median(node_ratios) <= 0.75,
        "median_wall_ratio_le_0_85": bool(wall_ratios) and statistics.median(wall_ratios) <= 0.85,
    }
    result["mechanism_summary"] = {
        "full_paired_positions": len(eligible), "treatment_positions_with_cross_world_hits": treatment_hits,
        "median_node_ratio": statistics.median(node_ratios) if node_ratios else None,
        "median_wall_ratio": statistics.median(wall_ratios) if wall_ratios else None,
        "criteria": criteria,
    }
    result["status"] = "MECHANISM_GATE_PASS" if all(criteria.values()) else "MECHANISM_GATE_FAIL"
    write_once(RESULTS, result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
