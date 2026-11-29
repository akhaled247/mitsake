"""M806: anytime common-depth alpha-beta with greedy leaves on bagless states."""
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
os.environ["SCRABBLE_ENGINE"] = "rust"

import scrabble_native
from scrabble_engine.agents import GreedyAgent, SearchAgent, _rank_search_candidates, rust_engine_enabled
from scrabble_engine.endgame import game_from_public_view
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import generate_plays, pass_move
from scrabble_engine.native_bridge import _ensure_trie, _normalize_rng_state, pack_board_cells

SEEDS = tuple(range(8060101, 8060117))
CAPTURE_CAP_S = 600.0
DECISION_CAP_MS = 6000
LOW_BAND = (7, 10)
HIGH_BAND = (11, 14)
PER_BAND = 4
DEEP_WIDTH = 4
MAX_DEPTH = 6
ROOT_WIDTH = 12

PREFIX = "M-806_bagless_horizon_endgame"
PREREG = VAULT / f"{PREFIX}_preregistration.md"
FREEZE = VAULT / f"{PREFIX}_freeze.json"
POSITIONS = VAULT / f"{PREFIX}_positions.json"
RESULTS = VAULT / f"{PREFIX}_results.json"
PROGRESS = VAULT / f"{PREFIX}_progress.jsonl"


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def write_once(path: Path, value: object) -> None:
    if path.exists():
        raise SystemExit(f"refusing to overwrite frozen M806 artifact: {path}")
    temp = path.with_suffix(path.suffix + ".tmp")
    temp.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    temp.replace(path)


def action_key(move) -> dict:
    return {
        "kind": move.kind,
        "placements": [[p.row, p.col, p.letter, bool(p.is_blank)] for p in move.placements],
        "exchange": list(move.exchange),
        "score": int(move.score),
    }


def total_rack_tiles(game: Game) -> int:
    return len(game.racks[0]) + len(game.racks[1])


def band_for(total: int) -> str | None:
    if LOW_BAND[0] <= total <= LOW_BAND[1]:
        return "low"
    if HIGH_BAND[0] <= total <= HIGH_BAND[1]:
        return "high"
    return None


def capture(lexicon):
    started = time.perf_counter()
    positions, attempts = [], []
    by_band = {"low": 0, "high": 0}
    greedy = GreedyAgent()
    for seed in SEEDS:
        if time.perf_counter() - started >= CAPTURE_CAP_S:
            break
        game = Game.new(lexicon, seed=seed)
        attempt = {"seed": seed, "status": "RUNNING", "captured": []}
        for turn_index in range(160):
            if game.over:
                attempt["status"] = "GAME_ENDED"
                break
            if not game.bag:
                total = total_rack_tiles(game)
                band = band_for(total)
                if band and by_band[band] < PER_BAND:
                    view = game.public_view(game.turn)
                    if sum(view.unseen.values()) != view.opponent_rack_size:
                        raise RuntimeError("bag-empty public unseen count != opponent rack size")
                    positions.append({
                        "seed": seed, "turn_index": turn_index, "band": band,
                        "state": game.to_dict(),
                        "descriptor": {
                            "bag_count": 0,
                            "root_rack_size": len(game.racks[game.turn]),
                            "opponent_rack_size": len(game.racks[1 - game.turn]),
                            "total_rack_tiles": total,
                            "board_tiles": game.board.tile_count(),
                            "legal_root_plays": len(generate_plays(view.board, view.rack, lexicon)),
                        },
                    })
                    by_band[band] += 1
                    attempt["captured"].append({"turn_index": turn_index, "band": band, "total": total})
                    if all(count >= PER_BAND for count in by_band.values()):
                        attempt["status"] = "CAPTURE_TARGET_MET"
                        break
            view = game.public_view(game.turn)
            move = None
            bag_count = len(game.bag)
            if 1 < bag_count <= 20:
                singles = [p for p in generate_plays(view.board, view.rack, lexicon) if len(p.placements) == 1]
                if singles:
                    move = max(singles, key=lambda p: (p.score, tuple((x.row, x.col, x.letter, x.is_blank) for x in p.placements)))
            if move is None:
                move = greedy.choose(view)
            game.apply(move)
            game.assert_tile_invariant()
        else:
            attempt["status"] = "TURN_LIMIT"
        if attempt["status"] == "RUNNING":
            attempt["status"] = "SEED_EXHAUSTED"
        attempts.append(attempt)
        if all(count >= PER_BAND for count in by_band.values()):
            break
    return positions, attempts, by_band, time.perf_counter() - started


def public_state_check(state, lexicon):
    game = Game.from_dict(copy.deepcopy(state), lexicon)
    if game.over or game.bag:
        raise RuntimeError("M806 fixture must be a live bag-empty state")
    game.assert_tile_invariant()
    view = game.public_view(game.turn)
    if sum(view.unseen.values()) != view.opponent_rack_size:
        raise RuntimeError("public unseen multiset does not reconstruct opponent rack")
    reconstructed = game_from_public_view(view)
    reconstructed.assert_tile_invariant()
    original = sorted((tile.letter, bool(tile.is_blank)) for tile in game.racks[1 - view.player])
    rebuilt = sorted((tile.letter, bool(tile.is_blank)) for tile in reconstructed.racks[1 - view.player])
    if rebuilt != original:
        raise RuntimeError("public-view rack multiset reconstruction disagrees with tile conservation")
    return game, view, reconstructed


def run_control(state, lexicon, index):
    game = Game.from_dict(copy.deepcopy(state), lexicon)
    view = game.public_view(game.turn)
    agent = SearchAgent(seed=80610000 + index, rollout_depth_ms_cap=float(DECISION_CAP_MS))
    wall0, cpu0 = time.perf_counter(), time.process_time()
    move = agent.choose(view)
    wall_ms = 1000.0 * (time.perf_counter() - wall0)
    cpu_ms = 1000.0 * (time.process_time() - cpu0)
    if move is None:
        raise RuntimeError("default control returned no move")
    witness = Game.from_dict(copy.deepcopy(state), lexicon)
    witness.apply(move)
    witness.assert_tile_invariant()
    stats = agent.last_stats
    return {
        "action": action_key(move), "wall_ms": wall_ms, "process_cpu_ms": cpu_ms,
        "legal_apply_and_tile_invariant": True,
        "stats": {"exact_solves": stats.exact_solves if stats else 0,
                  "depth2_cap_hit": stats.depth2_cap_hit if stats else False,
                  "exact_nodes": stats.exact_nodes if stats else 0,
                  "rollout_depth_used": stats.rollout_depth_used if stats else 0},
    }


def candidate_key(move):
    return (move.direction == "H", tuple(
        (p.row, p.col, ord(p.letter) - ord("A"), bool(p.is_blank)) for p in move.placements
    ))


def run_treatment(state, lexicon, index):
    wall0, cpu0 = time.perf_counter(), time.process_time()
    game, view, reconstructed = public_state_check(state, lexicon)
    plays = generate_plays(view.board, view.rack, lexicon)
    if not plays:
        move = pass_move()
        witness = Game.from_dict(copy.deepcopy(state), lexicon)
        witness.apply(move)
        witness.assert_tile_invariant()
        return {
            "action": action_key(move), "common_depth": 0, "value": None, "nodes": 0,
            "wall_ms": 1000.0 * (time.perf_counter() - wall0),
            "process_cpu_ms": 1000.0 * (time.process_time() - cpu0), "fallback": "PASS_NO_LEGAL_PLAY",
            "candidate_count": 0, "all_candidate_keys_valid": True,
            "legal_apply_and_tile_invariant": True,
        }

    ranked = _rank_search_candidates(plays, view, candidates=ROOT_WIDTH, candidate_pool="equity_score_union")
    keys = [candidate_key(move) for move in ranked]
    _ensure_trie(lexicon)
    state_data = reconstructed.to_dict()
    rng_state = _normalize_rng_state(state_data["rng_state"])
    raw_valid, selected_key, value, completed_depth, nodes, search_elapsed_ms, shortlist_width = (
        scrabble_native.evaluate_bounded_peg_endgame_root_candidates_broad_screen(
            reconstructed.endgame_mode,
            reconstructed.turn,
            (reconstructed.scores[0], reconstructed.scores[1]),
            reconstructed.consecutive_zeros,
            reconstructed.over,
            [[t.token() for t in reconstructed.racks[0]], [t.token() for t in reconstructed.racks[1]]][0],
            [[t.token() for t in reconstructed.racks[0]], [t.token() for t in reconstructed.racks[1]]][1],
            [t.token() for t in reconstructed.bag],
            pack_board_cells(reconstructed.board), rng_state,
            keys, DECISION_CAP_MS, DEEP_WIDTH, MAX_DEPTH,
        )
    )
    if not all(raw_valid):
        raise RuntimeError("native endgame evaluator rejected a frozen legal candidate")
    keyed = {candidate_key(move): move for move in ranked}
    selected_key = None if selected_key is None else (bool(selected_key[0]), tuple(tuple(x) for x in selected_key[1]))
    move = keyed.get(selected_key) if selected_key is not None else None
    fallback = None
    if move is None:
        move = ranked[0]
        fallback = "STATIC_TOP_RANKED_NO_COMPLETE_HORIZON"
    witness = Game.from_dict(copy.deepcopy(state), lexicon)
    witness.apply(move)
    witness.assert_tile_invariant()
    return {
        "action": action_key(move), "common_depth": int(completed_depth),
        "value": None if value is None else int(value), "nodes": int(nodes),
        "search_elapsed_ms": float(search_elapsed_ms), "fallback": fallback,
        "wall_ms": 1000.0 * (time.perf_counter() - wall0),
        "process_cpu_ms": 1000.0 * (time.process_time() - cpu0),
        "candidate_count": len(ranked), "shortlist_width": int(shortlist_width),
        "candidate_keys": [
            [key[0], [list(p) for p in key[1]]] for key in keys
        ],
        "all_candidate_keys_valid": True,
        "legal_apply_and_tile_invariant": True,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--preflight", action="store_true")
    args = parser.parse_args()
    if not PREREG.is_file() or not rust_engine_enabled():
        raise SystemExit("M806 preregistration missing or Rust engine disabled")
    if any(path.exists() for path in (FREEZE, POSITIONS, RESULTS, PROGRESS)):
        raise SystemExit("refusing to overwrite an M806 frozen artifact")
    lexicon = get_cached_lexicon(default_lexicon_path())
    if args.preflight:
        SearchAgent(seed=1, rollout_depth_ms_cap=float(DECISION_CAP_MS))
        if not hasattr(scrabble_native, "evaluate_bounded_peg_endgame_root_candidates_broad_screen"):
            raise SystemExit("native common-horizon endgame evaluator is not loaded")
        print(json.dumps({"experiment_id": "M-806", "preflight": "PASS",
                          "python": sys.executable, "rust_engine": rust_engine_enabled(),
                          "search_calls": 0, "games_played": 0,
                          "official_match_seeds_reserved": False}, sort_keys=True))
        return 0

    source_paths = (
        Path(__file__).resolve(), PREREG,
        ROOT / "mitsake" / "scrabble_engine" / "agents.py",
        ROOT / "mitsake" / "scrabble_engine" / "endgame.py",
        ROOT / "mitsake" / "scrabble_engine" / "game.py",
        ROOT / "mitsake" / "scrabble_engine" / "moves.py",
        ROOT / "mitsake" / "scrabble_engine" / "native_bridge.py",
        ROOT / "mitsake" / "scrabble_native" / "src" / "endgame.rs",
        ROOT / "mitsake" / "scrabble_native" / "src" / "game.rs",
        ROOT / "mitsake" / "scrabble_native" / "src" / "lib.rs",
        Path(lexicon.path).resolve(),
    )
    source_hashes = {str(path.relative_to(ROOT)): sha256(path.read_bytes()) for path in source_paths}
    write_once(FREEZE, {
        "experiment_id": "M-806", "status": "FROZEN_BEFORE_POSITION_COLLECTION",
        "registered_at_utc": datetime.now(timezone.utc).isoformat(),
        "source_hashes": source_hashes, "local_position_seeds": list(SEEDS),
        "required_states_per_band": PER_BAND, "decision_cap_ms": DECISION_CAP_MS,
        "root_width": ROOT_WIDTH, "candidate_pool": "equity_score_union",
        "deep_width": DEEP_WIDTH, "max_depth": MAX_DEPTH,
        "official_match_seeds_reserved": False, "macondo_invocations": 0,
        "python": sys.version, "python_executable": sys.executable,
        "platform": platform.platform(), "rust_engine_enabled": rust_engine_enabled(),
        "lexicon": {"name": lexicon.name, "path": str(Path(lexicon.path).resolve()),
                    "sha256": source_hashes[str(Path(lexicon.path).resolve().relative_to(ROOT))]},
    })

    positions, attempts, by_band, capture_seconds = capture(lexicon)
    write_once(POSITIONS, {
        "experiment_id": "M-806", "status": "POSITIONS_FROZEN_BEFORE_SEARCH",
        "positions": positions, "attempts": attempts, "counts_by_band": by_band,
        "capture_elapsed_seconds": capture_seconds,
        "target_met": all(count >= PER_BAND for count in by_band.values()),
    })
    result = {"experiment_id": "M-806", "status": "RUNNING",
              "freeze_sha256": sha256(FREEZE.read_bytes()),
              "positions_sha256": sha256(POSITIONS.read_bytes()),
              "capture_target_met": all(count >= PER_BAND for count in by_band.values()),
              "search_calls": 0, "position_results": [], "macondo_invocations": 0,
              "official_match_seeds_reserved": False}
    PROGRESS.write_text("", encoding="utf-8")
    failure = None
    with PROGRESS.open("a", encoding="utf-8") as progress:
        for index, row in enumerate(positions):
            arms = {}
            order = ["control", "treatment"] if index % 2 == 0 else ["treatment", "control"]
            for arm in order:
                try:
                    arms[arm] = run_control(row["state"], lexicon, index) if arm == "control" else run_treatment(row["state"], lexicon, index)
                except Exception as exc:
                    failure = {"index": index, "seed": row["seed"], "arm": arm,
                               "error_type": type(exc).__name__, "error": str(exc)}
                    break
                result["search_calls"] += 1
                progress.write(json.dumps({
                    "index": index, "seed": row["seed"], "band": row["band"], "arm": arm,
                    "completed_depth": arms[arm].get("common_depth"),
                    "wall_ms": arms[arm]["wall_ms"],
                }, sort_keys=True) + "\n")
                progress.flush()
            result["position_results"].append({
                "index": index, "seed": row["seed"], "band": row["band"],
                "descriptor": row["descriptor"], "arm_order": order, "arms": arms,
                "complete_pair": len(arms) == 2,
            })
            if failure:
                break

    pairs = [row for row in result["position_results"] if row["complete_pair"]]
    depth1 = sum(row["arms"]["treatment"].get("common_depth", 0) >= 1 for row in pairs)
    depth2 = sum(row["arms"]["treatment"].get("common_depth", 0) >= 2 for row in pairs)
    integrity_ok = all(
        arm.get("legal_apply_and_tile_invariant", False)
        for row in pairs for arm in row["arms"].values()
    )
    treatment_walls = [row["arms"]["treatment"]["wall_ms"] for row in pairs]
    timing_ok = all(value <= 7200.0 for value in treatment_walls)
    summary = {
        "eligible_positions": len(positions), "paired_positions": len(pairs),
        "depth1_complete_positions": depth1, "depth2_or_more_positions": depth2,
        "integrity_ok": integrity_ok,
        "all_treatment_calls_under_7200ms": timing_ok,
        "depth1_gate_at_least_six_of_eight": depth1 >= 6 and len(pairs) == 8,
        "depth2_gate_at_least_four_of_eight": depth2 >= 4,
        "status": "FEASIBILITY_GATE_PASS" if (
            len(positions) == 8 and len(pairs) == 8 and depth1 >= 6 and depth2 >= 4 and integrity_ok and timing_ok
        ) else "FEASIBILITY_GATE_FAIL",
    }
    result["failure"] = failure
    result["summary"] = summary
    result["status"] = "IMPLEMENTATION_OR_ENVIRONMENT_FAILURE" if failure else summary["status"]
    write_once(RESULTS, result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
