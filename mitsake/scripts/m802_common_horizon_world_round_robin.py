"""M802: equal-horizon round-robin PEG continuation over finalists and worlds."""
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

SEEDS = tuple(range(8020001, 8020009))
CAPTURE_CAP_S = 600.0
DECISION_CAP_MS = 6000.0
PREREG = VAULT / "M-802_common_horizon_world_round_robin_preregistration.md"
FREEZE = VAULT / "M-802_common_horizon_world_round_robin_freeze.json"
POSITIONS = VAULT / "M-802_common_horizon_world_round_robin_positions.json"
RESULTS = VAULT / "M-802_common_horizon_world_round_robin_results.json"
PROGRESS = VAULT / "M-802_common_horizon_world_round_robin_progress.jsonl"


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def write_once(path: Path, value: object) -> None:
    if path.exists():
        raise SystemExit(f"refusing to overwrite frozen M802 artifact: {path}")
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    tmp.replace(path)


def capture(lexicon):
    started = time.perf_counter()
    positions, attempts = [], []
    for seed in SEEDS:
        if time.perf_counter() - started >= CAPTURE_CAP_S:
            raise SystemExit("M802 fixed seed capture exceeded 600 seconds")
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
                unseen = {t: int(n) for t, n in view.unseen.items() if n}
                if sum(unseen.values()) != view.opponent_rack_size + 1:
                    raise SystemExit(f"unseen conservation failed at seed {seed}")
                positions.append({
                    "seed": seed, "state": game.to_dict(), "root_player": game.turn,
                    "generation_turn_index": turn_index,
                    "descriptor": {
                        "bag_count": 1, "root_rack_size": len(game.racks[game.turn]),
                        "opponent_rack_size": len(game.racks[1 - game.turn]),
                        "unseen_count": sum(unseen.values()),
                        "unique_unseen_faces": len(unseen), "unseen_multiplicities": unseen,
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
                raise SystemExit(f"one-tile move did not decrement bag at seed {seed}")
        else:
            attempt["status"] = "TURN_LIMIT"
        attempts.append(attempt)
    return positions, attempts


def run_arm(state_data, lexicon, *, round_robin: bool, seed: int):
    game = Game.from_dict(copy.deepcopy(state_data), lexicon)
    game.assert_tile_invariant()
    view = game.public_view(game.turn)
    agent = SearchAgent(
        seed=seed, candidates=12, trials=64, exact_endgame=False,
        rollout_depth=2, rollout_depth_ms_cap=DECISION_CAP_MS,
        candidate_pool="equity_score_union", depth2_peg1_iterative_tt=True,
        depth2_peg1_shared_tt=False, depth2_peg1_group_duplicate_draws=False,
        depth2_peg1_round_robin_worlds=round_robin,
    )
    cpu0, wall0 = time.process_time(), time.perf_counter()
    move = agent.choose(view)
    wall_ms = 1000 * (time.perf_counter() - wall0)
    cpu_ms = 1000 * (time.process_time() - cpu0)
    if move is None or agent.last_stats is None:
        raise RuntimeError("M802 search returned no move or SearchStats")
    witness = Game.from_dict(copy.deepcopy(state_data), lexicon)
    witness.apply(move)
    witness.assert_tile_invariant()
    stats = agent.last_stats
    return {
        "round_robin": round_robin, "action": action_key(move),
        "wall_ms_observed": wall_ms, "process_cpu_ms": cpu_ms,
        "stats": {
            "depth2_cap_hit": stats.depth2_cap_hit,
            "peg1_preendgame_finalists": stats.peg1_preendgame_finalists,
            "peg1_preendgame_stage0_ranks": list(stats.peg1_preendgame_stage0_ranks),
            "peg1_preendgame_worlds_completed": stats.peg1_preendgame_worlds_completed,
            "peg1_preendgame_nodes": stats.peg1_preendgame_nodes,
            "peg1_preendgame_fallback": stats.peg1_preendgame_fallback,
            "peg1_iterative_tt_max_completed_depth": stats.peg1_iterative_tt_max_completed_depth,
        },
        "legal_apply_and_tile_invariant": True,
    }


def main() -> int:
    for path in (FREEZE, POSITIONS, RESULTS, PROGRESS):
        if path.exists():
            raise SystemExit(f"refusing to overwrite M802 artifact: {path}")
    if not PREREG.is_file() or not rust_engine_enabled():
        raise SystemExit("M802 preregistration missing or Rust engine disabled")
    parser = argparse.ArgumentParser()
    parser.add_argument("--preflight", action="store_true")
    args = parser.parse_args()
    lexicon = get_cached_lexicon(default_lexicon_path())
    lexicon_path = Path(lexicon.path).resolve()
    if args.preflight:
        for treatment in (False, True):
            SearchAgent(
                seed=1, candidates=12, trials=64, exact_endgame=False,
                rollout_depth=2, rollout_depth_ms_cap=DECISION_CAP_MS,
                candidate_pool="equity_score_union", depth2_peg1_iterative_tt=True,
                depth2_peg1_shared_tt=False, depth2_peg1_group_duplicate_draws=False,
                depth2_peg1_round_robin_worlds=treatment,
            )
        print(json.dumps({"experiment_id": "M-802", "preflight": "PASS",
                          "python": sys.executable, "rust_engine": rust_engine_enabled(),
                          "games_played": 0, "search_calls": 0,
                          "official_match_seeds_reserved": False}, sort_keys=True))
        return 0

    helper = Path(__import__("m797_peg1_shared_tt_pilot").__file__).resolve()
    sources = (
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
        ROOT / "mitsake" / "scrabble_native" / "src" / "lib.rs", lexicon_path,
    )
    hashes = {str(p.relative_to(ROOT)): sha256(p.read_bytes()) for p in sources}
    write_once(FREEZE, {
        "experiment_id": "M-802", "status": "FROZEN_BEFORE_POSITION_COLLECTION",
        "registered_at_utc": datetime.now(timezone.utc).isoformat(),
        "source_hashes": hashes, "local_position_seeds": list(SEEDS),
        "official_match_seeds_reserved": False, "macondo_invocations": 0,
        "python": sys.version, "python_executable": sys.executable,
        "platform": platform.platform(), "rust_engine_enabled": rust_engine_enabled(),
        "lexicon": {"name": lexicon.name, "path": str(lexicon_path),
                    "sha256": hashes[str(lexicon_path.relative_to(ROOT))]},
        "decision_cap_ms": DECISION_CAP_MS,
        "arms": {"control": {"world_major": True, "shared_tt": False, "grouped_draws": False},
                 "treatment": {"common_horizon_round_robin": True,
                               "shared_tt": False, "grouped_draws": False}},
    })

    started = time.perf_counter()
    positions, attempts = capture(lexicon)
    write_once(POSITIONS, {
        "experiment_id": "M-802", "status": "POSITIONS_FROZEN_BEFORE_SEARCH",
        "position_count": len(positions), "attempts": attempts,
        "capture_elapsed_seconds": round(time.perf_counter() - started, 3),
        "positions": positions,
    })
    result = {"experiment_id": "M-802", "status": "RUNNING",
              "freeze_sha256": sha256(FREEZE.read_bytes()),
              "positions_sha256": sha256(POSITIONS.read_bytes()),
              "position_count": len(positions), "search_calls": 0,
              "macondo_invocations": 0, "official_match_seeds_reserved": False,
              "position_results": []}
    PROGRESS.write_text("", encoding="utf-8")
    failure = None
    with PROGRESS.open("a", encoding="utf-8") as progress:
        for index, row in enumerate(positions):
            arms, order = {}, (["control", "treatment"] if index % 2 == 0 else ["treatment", "control"])
            for arm in order:
                try:
                    arms[arm] = run_arm(row["state"], lexicon,
                                        round_robin=(arm == "treatment"), seed=80210000 + index)
                except Exception as exc:
                    failure = {"position_index": index, "seed": row["seed"],
                               "arm": arm, "error_type": type(exc).__name__, "error": str(exc)}
                    break
                result["search_calls"] += 1
                s = arms[arm]["stats"]
                progress.write(json.dumps({
                    "position_index": index, "seed": row["seed"], "arm": arm,
                    "common_depth": s["peg1_iterative_tt_max_completed_depth"],
                    "world_mass": s["peg1_preendgame_worlds_completed"],
                    "cap_hit": s["depth2_cap_hit"], "nodes": s["peg1_preendgame_nodes"],
                    "wall_ms": arms[arm]["wall_ms_observed"],
                }, sort_keys=True) + "\n")
                progress.flush()
            result["position_results"].append({
                "index": index, "seed": row["seed"], "descriptor": row["descriptor"],
                "arm_order": order, "arms": arms, "complete_pair": len(arms) == 2,
                "same_finalist_support": len(arms) == 2 and all(
                    arms[x]["stats"]["peg1_preendgame_finalists"] == arms["control"]["stats"]["peg1_preendgame_finalists"]
                    and arms[x]["stats"]["peg1_preendgame_stage0_ranks"] == arms["control"]["stats"]["peg1_preendgame_stage0_ranks"]
                    for x in arms
                ),
            })
            if failure:
                break
    result["failure"] = failure
    paired = [r for r in result["position_results"] if r["complete_pair"] and r["same_finalist_support"]]
    treatment_full_depth1 = 0
    depth3_pairs = []
    for row in paired:
        t = row["arms"]["treatment"]["stats"]
        expected = 4 * row["descriptor"]["unseen_count"]
        if t["peg1_iterative_tt_max_completed_depth"] >= 1 and t["peg1_preendgame_worlds_completed"] == expected:
            treatment_full_depth1 += 1
        c = row["arms"]["control"]["stats"]
        if (c["peg1_iterative_tt_max_completed_depth"] == 3
                and t["peg1_iterative_tt_max_completed_depth"] == 3
                and c["peg1_preendgame_worlds_completed"] == expected
                and t["peg1_preendgame_worlds_completed"] == expected):
            depth3_pairs.append(row)
    criteria = {
        "treatment_common_depth1_on_all_four_finalists_and_worlds_at_least_six": treatment_full_depth1 >= 6,
        "same_finalist_support_at_least_six_pairs": len(paired) >= 6,
        "depth3_values_actions_match_when_both_complete": all(
            r["arms"]["control"]["action"] == r["arms"]["treatment"]["action"] for r in depth3_pairs
        ),
    }
    result["mechanism_summary"] = {
        "paired_same_support_positions": len(paired),
        "treatment_complete_common_depth1_positions": treatment_full_depth1,
        "both_full_depth3_positions": len(depth3_pairs), "criteria": criteria,
    }
    result["status"] = "MECHANISM_GATE_PASS" if all(criteria.values()) else (
        "IMPLEMENTATION_OR_ENVIRONMENT_FAILURE" if failure else "MECHANISM_GATE_FAIL"
    )
    write_once(RESULTS, result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
