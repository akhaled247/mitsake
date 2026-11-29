"""M797: bounded real-position pilot for shared PEG1 transposition tables."""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import os
import platform
import random
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
VAULT = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
sys.path.insert(0, str(ROOT / "mitsake"))
os.environ["SCRABBLE_ENGINE"] = "rust"

from scrabble_engine.agents import GreedyAgent, SearchAgent, rust_engine_enabled
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon

SEEDS = tuple(range(7970001, 7970009))
CAPTURE_WALL_SECONDS = 600.0
DECISION_CAP_MS = 6000.0
EXPECTED_FINALISTS = 4
EXPECTED_WORLDS = 8  # validated per position against unseen multiplicity

PREREG = VAULT / "M-797_peg1_shared_tt_pilot_preregistration.md"
FREEZE = VAULT / "M-797_peg1_shared_tt_freeze.json"
POSITIONS = VAULT / "M-797_peg1_shared_tt_positions.json"
RESULTS = VAULT / "M-797_peg1_shared_tt_pilot.json"
PROGRESS = VAULT / "M-797_peg1_shared_tt_progress.jsonl"


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def refuse_existing_outputs() -> None:
    for path in (FREEZE, POSITIONS, RESULTS, PROGRESS):
        if path.exists():
            raise SystemExit(f"refusing to overwrite M797 artifact: {path}")
    if not PREREG.is_file():
        raise SystemExit(f"missing preregistration: {PREREG}")


def write_json_once(path: Path, value: object) -> None:
    if path.exists():
        raise SystemExit(f"refusing to overwrite M797 artifact: {path}")
    temp = path.with_suffix(path.suffix + ".tmp")
    temp.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    temp.replace(path)


def action_key(move) -> dict:
    return {
        "kind": move.kind,
        "placements": [
            [p.row, p.col, p.letter, bool(p.is_blank)] for p in move.placements
        ],
        "exchange": list(move.exchange),
        "score": int(move.score),
    }


def capture_positions(lexicon) -> list[dict]:
    started = time.perf_counter()
    rows: list[dict] = []
    for seed in SEEDS:
        if time.perf_counter() - started >= CAPTURE_WALL_SECONDS:
            raise SystemExit("M797 fixed seed capture exceeded its 600-second wall cap")
        game = Game.new(lexicon, seed=seed)
        agents = [GreedyAgent(), GreedyAgent()]
        for _ in range(120):
            if game.over:
                break
            if len(game.bag) == 1:
                game.assert_tile_invariant()
                view = game.public_view(game.turn)
                if view.bag_count != 1:
                    raise SystemExit(f"bag-count mismatch at local seed {seed}")
                unseen_count = sum(view.unseen.values())
                if unseen_count != view.opponent_rack_size + 1:
                    raise SystemExit(f"unseen conservation mismatch at local seed {seed}")
                state = game.to_dict()
                rows.append(
                    {
                        "seed": seed,
                        "state": state,
                        "root_player": game.turn,
                        "descriptor": {
                            "bag_count": len(game.bag),
                            "root_rack_size": len(game.racks[game.turn]),
                            "opponent_rack_size": len(game.racks[1 - game.turn]),
                            "unseen_count": unseen_count,
                            "legal_history_turns": len(game.history),
                            "board_tiles": game.board.tile_count(),
                        },
                    }
                )
                break
            view = game.public_view(game.turn)
            move = agents[game.turn].choose(view)
            game.apply(move)
        else:
            raise SystemExit(f"M797 game exceeded 120 turns at local seed {seed}")
    return rows


def run_arm(state_data: dict, lexicon, *, shared: bool, arm_seed: int) -> dict:
    game = Game.from_dict(copy.deepcopy(state_data), lexicon)
    game.assert_tile_invariant()
    view = game.public_view(game.turn)
    agent = SearchAgent(
        seed=arm_seed,
        candidates=12,
        trials=64,
        exact_endgame=False,
        rollout_depth=2,
        rollout_depth_ms_cap=DECISION_CAP_MS,
        candidate_pool="equity_score_union",
        depth2_peg1_iterative_tt=True,
        depth2_peg1_shared_tt=shared,
    )
    started_cpu = time.process_time()
    started_wall = time.perf_counter()
    move = agent.choose(view)
    wall_ms = (time.perf_counter() - started_wall) * 1000.0
    cpu_ms = (time.process_time() - started_cpu) * 1000.0
    if move is None:
        raise SystemExit("M797 search returned no move")
    witness = Game.from_dict(copy.deepcopy(state_data), lexicon)
    witness.apply(move)
    witness.assert_tile_invariant()
    stats = agent.last_stats
    if stats is None:
        raise SystemExit("M797 search produced no SearchStats")
    names = (
        "full_decision_wall_ms",
        "depth2_cap_hit",
        "depth2_effective_cap_ms",
        "peg1_preendgame_finalists",
        "peg1_preendgame_worlds_completed",
        "peg1_preendgame_nodes",
        "peg1_preendgame_fallback",
        "peg1_preendgame_elapsed_ms",
        "peg1_iterative_tt_stage0_candidates",
        "peg1_iterative_tt_stage0_worlds_per_candidate",
        "peg1_iterative_tt_probes",
        "peg1_iterative_tt_hits",
        "peg1_iterative_tt_cutoffs",
        "peg1_iterative_tt_cross_world_probes",
        "peg1_iterative_tt_cross_world_hits",
        "peg1_iterative_tt_max_completed_depth",
        "peg1_bstar_expansions",
        "peg1_bstar_proof_terminations",
    )
    return {
        "shared_tt": shared,
        "action": action_key(move),
        "wall_ms_observed": wall_ms,
        "process_cpu_ms": cpu_ms,
        "stats": {name: getattr(stats, name) for name in names},
        "legal_apply_and_tile_invariant": True,
    }


def main() -> int:
    refuse_existing_outputs()
    if not rust_engine_enabled():
        raise SystemExit("M797 requires the Rust engine")
    lexicon = get_cached_lexicon(default_lexicon_path())
    lexicon_path = Path(lexicon.path).resolve()
    if not lexicon_path.is_file():
        raise SystemExit(f"NWL23 lexicon is missing: {lexicon_path}")
    parser = argparse.ArgumentParser()
    parser.add_argument("--preflight", action="store_true")
    args = parser.parse_args()
    if args.preflight:
        agents = [
            SearchAgent(
                seed=1,
                candidates=12,
                trials=64,
                exact_endgame=False,
                rollout_depth=2,
                rollout_depth_ms_cap=DECISION_CAP_MS,
                candidate_pool="equity_score_union",
                depth2_peg1_iterative_tt=True,
                depth2_peg1_shared_tt=shared,
            )
            for shared in (False, True)
        ]
        print(
            json.dumps(
                {
                    "experiment_id": "M-797",
                    "preflight": "PASS",
                    "rust_engine": rust_engine_enabled(),
                    "candidate_count": len(agents),
                    "games_played": 0,
                    "macondo_invocations": 0,
                    "official_match_seeds_reserved": False,
                },
                sort_keys=True,
            )
        )
        return 0

    source_files = (
        Path(__file__).resolve(),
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
    hashes = {str(path.relative_to(ROOT)): sha256(path.read_bytes()) for path in source_files}
    freeze = {
        "experiment_id": "M-797",
        "status": "FROZEN_BEFORE_POSITION_COLLECTION",
        "registered_at_utc": datetime.now(timezone.utc).isoformat(),
        "preregistration_sha256": sha256(PREREG.read_bytes()),
        "source_hashes": hashes,
        "local_position_seeds": list(SEEDS),
        "official_match_seeds_reserved": False,
        "macondo_invocations": 0,
        "python": sys.version,
        "platform": platform.platform(),
        "rust_engine_enabled": rust_engine_enabled(),
        "lexicon": {"name": lexicon.name, "path": str(lexicon_path), "sha256": hashes[str(lexicon_path.relative_to(ROOT))]},
        "arms": {
            "control": {"peg1_iterative_tt": True, "peg1_shared_tt": False},
            "treatment": {"peg1_iterative_tt": True, "peg1_shared_tt": True},
        },
        "decision_cap_ms": DECISION_CAP_MS,
    }
    write_json_once(FREEZE, freeze)

    capture_started = time.perf_counter()
    positions = capture_positions(lexicon)
    position_data = {
        "experiment_id": "M-797",
        "status": "POSITIONS_FROZEN_BEFORE_SEARCH",
        "position_count": len(positions),
        "capture_elapsed_seconds": time.perf_counter() - capture_started,
        "positions": positions,
    }
    write_json_once(POSITIONS, position_data)

    results = {
        "experiment_id": "M-797",
        "status": "RUNNING",
        "freeze_sha256": sha256(FREEZE.read_bytes()),
        "positions_sha256": sha256(POSITIONS.read_bytes()),
        "position_count": len(positions),
        "position_results": [],
        "macondo_invocations": 0,
        "official_match_seeds_reserved": False,
    }
    PROGRESS.write_text("", encoding="utf-8")
    with PROGRESS.open("a", encoding="utf-8") as progress:
        for index, row in enumerate(positions):
            result = {
                "position_index": index,
                "local_seed": row["seed"],
                "arm_order": ["control", "treatment"] if index % 2 == 0 else ["treatment", "control"],
                "arms": {},
            }
            for arm in result["arm_order"]:
                result["arms"][arm] = run_arm(
                    row["state"],
                    lexicon,
                    shared=(arm == "treatment"),
                    arm_seed=79710000 + index,
                )
                progress.write(
                    json.dumps(
                        {
                            "position_index": index,
                            "local_seed": row["seed"],
                            "arm": arm,
                            "completed": True,
                            "shared_tt": result["arms"][arm]["shared_tt"],
                            "cap_hit": result["arms"][arm]["stats"]["depth2_cap_hit"],
                            "worlds_completed": result["arms"][arm]["stats"]["peg1_preendgame_worlds_completed"],
                            "cross_world_hits": result["arms"][arm]["stats"]["peg1_iterative_tt_cross_world_hits"],
                        },
                        sort_keys=True,
                    )
                    + "\n"
                )
                progress.flush()
            result["paired_action_match"] = result["arms"]["control"]["action"] == result["arms"]["treatment"]["action"]
            result["same_full_world_set"] = all(
                not arm["stats"]["depth2_cap_hit"]
                and arm["stats"]["peg1_preendgame_finalists"] == EXPECTED_FINALISTS
                and arm["stats"]["peg1_preendgame_worlds_completed"]
                == EXPECTED_FINALISTS * row["descriptor"]["unseen_count"]
                for arm in result["arms"].values()
            )
            results["position_results"].append(result)

    results["status"] = "COMPLETE" if len(positions) == len(SEEDS) else "CAPTURE_INCOMPLETE"
    write_json_once(RESULTS, results)
    return 0 if results["status"] == "COMPLETE" else 2


if __name__ == "__main__":
    raise SystemExit(main())
