"""M801: exact multiplicity-weighted aggregation of duplicate PEG1 draw worlds."""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import os
import platform
import statistics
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
from m797_peg1_shared_tt_pilot import action_key

SEEDS = tuple(range(8010001, 8010009))
CAPTURE_CAP_S = 600.0
DECISION_CAP_MS = 6000.0
PREREG = VAULT / "M-801_exchangeable_final_draw_aggregation_preregistration.md"
FREEZE = VAULT / "M-801_exchangeable_final_draw_aggregation_freeze.json"
POSITIONS = VAULT / "M-801_exchangeable_final_draw_aggregation_positions.json"
RESULTS = VAULT / "M-801_exchangeable_final_draw_aggregation_results.json"
PROGRESS = VAULT / "M-801_exchangeable_final_draw_aggregation_progress.jsonl"


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def write_once(path: Path, value: object) -> None:
    if path.exists():
        raise SystemExit(f"refusing to overwrite frozen M801 artifact: {path}")
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    tmp.replace(path)


def capture(lexicon) -> tuple[list[dict], list[dict]]:
    started = time.perf_counter()
    positions, attempts = [], []
    for seed in SEEDS:
        if time.perf_counter() - started >= CAPTURE_CAP_S:
            raise SystemExit("M801 fixed seed capture exceeded 600 seconds")
        game = Game.new(lexicon, seed=seed)
        greedy = GreedyAgent()
        attempt = {"seed": seed, "status": "RUNNING", "intervention_turns": 0,
                   "intervention_unavailable_turns": 0}
        for turn_index in range(120):
            if game.over:
                attempt["status"] = "GAME_ENDED_BEFORE_ONE_BAG"
                break
            bag_count = len(game.bag)
            if bag_count == 1:
                game.assert_tile_invariant()
                view = game.public_view(game.turn)
                unseen = {token: int(count) for token, count in view.unseen.items() if count}
                unseen_count = sum(unseen.values())
                if unseen_count != view.opponent_rack_size + 1:
                    raise SystemExit(f"unseen conservation failed for local seed {seed}")
                positions.append({
                    "seed": seed, "generation_turn_index": turn_index,
                    "position_reached_by": "sustained_legal_one_tile_intervention",
                    "state": game.to_dict(), "root_player": game.turn,
                    "descriptor": {
                        "bag_count": 1, "root_rack_size": len(game.racks[game.turn]),
                        "opponent_rack_size": len(game.racks[1 - game.turn]),
                        "unseen_count": unseen_count,
                        "unique_unseen_faces": len(unseen),
                        "unseen_multiplicities": unseen,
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
                singles = [p for p in generate_plays(view.board, view.rack, view.lexicon)
                           if len(p.placements) == 1]
                if singles:
                    move = max(singles, key=lambda p: (p.score, action_key(p)["placements"]))
                    attempt["intervention_turns"] += 1
                else:
                    attempt["intervention_unavailable_turns"] += 1
            if move is None:
                move = greedy.choose(view)
            old_bag = len(game.bag)
            game.apply(move)
            game.assert_tile_invariant()
            if 1 < old_bag <= 20 and len(move.placements) == 1 and len(game.bag) != old_bag - 1:
                raise SystemExit(f"one-tile intervention did not decrement bag at seed {seed}")
        else:
            attempt["status"] = "TURN_LIMIT"
        attempts.append(attempt)
    return positions, attempts


def run_arm(state_data: dict, lexicon, *, grouped: bool, seed: int) -> dict:
    game = Game.from_dict(copy.deepcopy(state_data), lexicon)
    game.assert_tile_invariant()
    view = game.public_view(game.turn)
    agent = SearchAgent(
        seed=seed, candidates=12, trials=64, exact_endgame=False,
        rollout_depth=2, rollout_depth_ms_cap=DECISION_CAP_MS,
        candidate_pool="equity_score_union", depth2_peg1_iterative_tt=True,
        depth2_peg1_shared_tt=False,
        depth2_peg1_group_duplicate_draws=grouped,
    )
    cpu_started, wall_started = time.process_time(), time.perf_counter()
    move = agent.choose(view)
    wall_ms = 1000 * (time.perf_counter() - wall_started)
    cpu_ms = 1000 * (time.process_time() - cpu_started)
    if move is None or agent.last_stats is None:
        raise RuntimeError("M801 search returned no move or SearchStats")
    witness = Game.from_dict(copy.deepcopy(state_data), lexicon)
    witness.apply(move)
    witness.assert_tile_invariant()
    names = (
        "depth2_cap_hit", "peg1_preendgame_finalists", "peg1_preendgame_worlds_completed",
        "peg1_preendgame_nodes", "peg1_preendgame_fallback",
        "peg1_preendgame_stage0_ranks", "peg1_preendgame_elapsed_ms",
    )
    stats = {name: getattr(agent.last_stats, name) for name in names}
    return {
        "grouped_duplicate_draws": grouped, "action": action_key(move),
        "wall_ms_observed": wall_ms, "process_cpu_ms": cpu_ms,
        "stats": stats, "legal_apply_and_tile_invariant": True,
    }


def main() -> int:
    for path in (FREEZE, POSITIONS, RESULTS, PROGRESS):
        if path.exists():
            raise SystemExit(f"refusing to overwrite M801 artifact: {path}")
    if not PREREG.is_file() or not rust_engine_enabled():
        raise SystemExit("M801 preregistration missing or Rust engine disabled")
    parser = argparse.ArgumentParser()
    parser.add_argument("--preflight", action="store_true")
    args = parser.parse_args()
    lexicon = get_cached_lexicon(default_lexicon_path())
    lexicon_path = Path(lexicon.path).resolve()
    if args.preflight:
        for grouped in (False, True):
            SearchAgent(
                seed=1, candidates=12, trials=64, exact_endgame=False,
                rollout_depth=2, rollout_depth_ms_cap=DECISION_CAP_MS,
                candidate_pool="equity_score_union", depth2_peg1_iterative_tt=True,
                depth2_peg1_shared_tt=False,
                depth2_peg1_group_duplicate_draws=grouped,
            )
        print(json.dumps({
            "experiment_id": "M-801", "preflight": "PASS",
            "rust_engine": rust_engine_enabled(), "python": sys.executable,
            "games_played": 0, "search_calls": 0,
            "official_match_seeds_reserved": False,
        }, sort_keys=True))
        return 0

    helper = Path(__import__("m797_peg1_shared_tt_pilot").__file__).resolve()
    source_files = (
        Path(__file__).resolve(), PREREG, helper,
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
        "experiment_id": "M-801", "status": "FROZEN_BEFORE_POSITION_COLLECTION",
        "registered_at_utc": datetime.now(timezone.utc).isoformat(),
        "source_hashes": hashes, "local_position_seeds": list(SEEDS),
        "official_match_seeds_reserved": False, "macondo_invocations": 0,
        "python": sys.version, "python_executable": sys.executable,
        "platform": platform.platform(), "rust_engine_enabled": rust_engine_enabled(),
        "lexicon": {"name": lexicon.name, "path": str(lexicon_path),
                    "sha256": hashes[str(lexicon_path.relative_to(ROOT))]},
        "decision_cap_ms": DECISION_CAP_MS,
        "arms": {"control": {"physical_draw_expansion": True, "shared_tt": False},
                 "treatment": {"group_duplicate_draws": True, "shared_tt": False}},
    })

    started = time.perf_counter()
    positions, attempts = capture(lexicon)
    write_once(POSITIONS, {
        "experiment_id": "M-801", "status": "POSITIONS_FROZEN_BEFORE_SEARCH",
        "position_count": len(positions), "attempts": attempts,
        "capture_elapsed_seconds": round(time.perf_counter() - started, 3),
        "positions": positions,
    })
    result = {
        "experiment_id": "M-801", "status": "RUNNING",
        "freeze_sha256": sha256(FREEZE.read_bytes()),
        "positions_sha256": sha256(POSITIONS.read_bytes()),
        "position_count": len(positions), "search_calls": 0,
        "macondo_invocations": 0, "official_match_seeds_reserved": False,
        "position_results": [],
    }
    PROGRESS.write_text("", encoding="utf-8")
    failure = None
    with PROGRESS.open("a", encoding="utf-8") as progress:
        for index, row in enumerate(positions):
            arms = {}
            order = ["control", "treatment"] if index % 2 == 0 else ["treatment", "control"]
            for arm in order:
                try:
                    arms[arm] = run_arm(
                        row["state"], lexicon, grouped=(arm == "treatment"),
                        seed=80110000 + index,
                    )
                except Exception as exc:
                    failure = {"position_index": index, "seed": row["seed"],
                               "arm": arm, "error_type": type(exc).__name__, "error": str(exc)}
                    break
                result["search_calls"] += 1
                stats = arms[arm]["stats"]
                progress.write(json.dumps({
                    "position_index": index, "seed": row["seed"], "arm": arm,
                    "cap_hit": stats["depth2_cap_hit"],
                    "physical_equivalent_world_mass": stats["peg1_preendgame_worlds_completed"],
                    "nodes": stats["peg1_preendgame_nodes"],
                    "wall_ms": arms[arm]["wall_ms_observed"],
                }, sort_keys=True) + "\n")
                progress.flush()
            result["position_results"].append({
                "position_index": index, "seed": row["seed"], "arm_order": order,
                "descriptor": row["descriptor"], "arms": arms,
                "complete_pair": len(arms) == 2,
                "paired_action_match": len(arms) == 2 and arms["control"]["action"] == arms["treatment"]["action"],
                "same_finalist_support": len(arms) == 2 and all(
                    arms[a]["stats"]["peg1_preendgame_finalists"] == arms["control"]["stats"]["peg1_preendgame_finalists"]
                    and arms[a]["stats"]["peg1_preendgame_stage0_ranks"] == arms["control"]["stats"]["peg1_preendgame_stage0_ranks"]
                    for a in arms
                ),
            })
            if failure:
                break
    result["failure"] = failure
    rows = result["position_results"]
    paired = [r for r in rows if r["complete_pair"] and r["same_finalist_support"]]
    duplicate_positions = sum(r["descriptor"]["unique_unseen_faces"] < r["descriptor"]["unseen_count"] for r in paired)
    mass_ratios, efficiency_ratios = [], []
    mass_lift_positions = 0
    full_pairs = []
    for row in paired:
        control, treatment = row["arms"]["control"]["stats"], row["arms"]["treatment"]["stats"]
        cm = control["peg1_preendgame_worlds_completed"]
        tm = treatment["peg1_preendgame_worlds_completed"]
        mass_ratios.append((tm + 1e-9) / (cm + 1e-9))
        if tm >= 1.25 * cm and tm > cm:
            mass_lift_positions += 1
        cn, tn = control["peg1_preendgame_nodes"], treatment["peg1_preendgame_nodes"]
        if cm > 0 and tm > 0 and cn > 0 and tn > 0:
            efficiency_ratios.append((tm / tn) / (cm / cn))
        expected = 4 * row["descriptor"]["unseen_count"]
        if (not control["depth2_cap_hit"] and not treatment["depth2_cap_hit"]
                and cm == expected and tm == expected):
            full_pairs.append(row)
    criteria = {
        "duplicate_faces_in_at_least_six_positions": duplicate_positions >= 6,
        "same_finalist_support_on_at_least_six_pairs": len(paired) >= 6,
        "at_least_25_percent_more_completed_mass_on_six_pairs": mass_lift_positions >= 6,
        "median_mass_per_node_ratio_ge_1_25": bool(efficiency_ratios) and statistics.median(efficiency_ratios) >= 1.25,
        "complete_pair_action_match_when_both_full": all(r["paired_action_match"] for r in full_pairs),
    }
    result["mechanism_summary"] = {
        "paired_same_support_positions": len(paired), "positions_with_duplicate_faces": duplicate_positions,
        "positions_with_25pct_mass_lift": mass_lift_positions,
        "median_completed_mass_ratio": statistics.median(mass_ratios) if mass_ratios else None,
        "median_mass_per_node_ratio": statistics.median(efficiency_ratios) if efficiency_ratios else None,
        "full_world_pairs": len(full_pairs), "criteria": criteria,
    }
    result["status"] = "MECHANISM_GATE_PASS" if all(criteria.values()) else (
        "IMPLEMENTATION_OR_ENVIRONMENT_FAILURE" if failure else "MECHANISM_GATE_FAIL"
    )
    write_once(RESULTS, result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
