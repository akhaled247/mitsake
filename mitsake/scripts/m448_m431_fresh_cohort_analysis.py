"""Run the frozen M431 paired analysis on eligible M447 validation states."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
VAULT = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
TRACE = VAULT / "traces"
FREEZE = VAULT / "M-448_implementation_freeze.json"
OUTPUT = VAULT / "M-448_m431_fresh_cohort_regret_results.json"
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scrabble_engine.agents import SearchAgent
from scrabble_engine.board import Board
from scrabble_engine.endgame import game_from_public_view
from scrabble_engine.game import PublicView
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import Move, generate_plays, pass_move
from scrabble_engine.native_bridge import native_solve_exact
from scrabble_engine.rules import Placement
from scrabble_engine.tiles import Tile

os.environ["SCRABBLE_ENGINE"] = "rust"
ANALYSIS_CAP_SECONDS = 3600.0
MIN_SLATE = 16


def _hash(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def verify_freeze() -> dict:
    frozen = json.loads(FREEZE.read_text(encoding="utf-8"))
    if frozen.get("experiment_id") != "M-448" or frozen.get("analysis_cap_seconds") != ANALYSIS_CAP_SECONDS:
        raise RuntimeError("M448 freeze metadata mismatch")
    for item in frozen.get("files", []):
        path = REPO / item["path"]
        if not path.is_file() or path.stat().st_size != item["bytes"] or _hash(path) != item["sha256"]:
            raise RuntimeError(f"M448 frozen input mismatch: {item['path']}")
    return frozen


def _to_view(row: dict, lexicon) -> PublicView:
    state = row["public_state"]
    board = Board()
    for r, line in enumerate(state["board"]):
        for c, token in enumerate(line):
            if token != ".":
                board.place(r, c, Tile(token.upper(), token.islower()))
    rack = tuple(Tile("?", True) if token == "?" else Tile(token.upper(), token.islower())
                 for token in state["own_rack"])
    unseen = Counter({str(key): int(value) for key, value in state["unseen_counts"].items() if value})
    if (state["bag_count"] != 0 or sum(unseen.values()) != state["opponent_rack_size"] or
            len(rack) + state["opponent_rack_size"] > 6):
        raise ValueError("M448 requires a public bag-empty state with at most six combined rack tiles")
    return PublicView(board, rack, unseen, int(state["opponent_rack_size"]), 0,
                      tuple(state["scores"]), int(state["player"]), lexicon,
                      state["endgame_mode"], int(state["consecutive_zeros"]))


def _move_key(move: Move) -> tuple:
    return (move.kind, tuple(sorted((p.row, p.col, p.letter, bool(p.is_blank))
                                    for p in move.placements)), int(move.score))


def _agent(view: PublicView, keep_completed: bool, seed: int) -> SearchAgent:
    return SearchAgent(
        seed=seed, candidates=12, trials=8, rollout_depth=2,
        rollout_depth_ms_cap=5750.0, total_decision_deadline_ms=6000.0,
        search_cooperative_movegen_deadline=True, search_decision_deadline_reserve_ms=250.0,
        exact_endgame_tile_threshold=6, opponent_rack_model="uniform", reply_eval="max_score",
        exact_endgame_keep_completed_action=keep_completed, rollout_utility="legacy",
        candidate_pool="equity_score_union", depth2_inner_eval="score",
        depth2_objective="spread", depth2_transition="legacy")


def _continuation_utility(view: PublicView, move: Move) -> int:
    game = game_from_public_view(view)
    game.apply(move)
    if game.over:
        return int(game.scores[view.player] - game.scores[1 - view.player])
    return int(native_solve_exact(game, root_player=view.player, max_rack_tiles=6).score_diff)


def _collect_rows() -> list[dict]:
    audit_path = VAULT / "M-447_public_audit.json"
    audit = json.loads(audit_path.read_text(encoding="utf-8"))
    if (audit.get("experiment_id") != "M-447" or audit.get("status") != "PASS" or
            not audit.get("validation_gate", {}).get("open_m448_regret_analysis")):
        raise RuntimeError("M448 opening condition has not passed")
    manifest = json.loads((VAULT / "M-447_collection_manifest.json").read_text(encoding="utf-8"))
    if manifest.get("status") != "complete":
        raise RuntimeError("M447 collection is incomplete")
    manifest_by_batch = {
        batch["batch_id"]: batch for batch in manifest["batches"]
    }
    collected = []
    for batch_id in ("validation-01", "validation-02", "validation-03"):
        path = TRACE / f"M-447_{batch_id}.jsonl"
        batch_manifest = json.loads((VAULT / f"M-447_{batch_id}_manifest.json").read_text(encoding="utf-8"))
        if _hash(path) != batch_manifest.get("trace_sha256"):
            raise RuntimeError(f"M447 validation trace hash mismatch: {batch_id}")
        if batch_id not in manifest_by_batch or manifest_by_batch[batch_id].get("status") != "complete":
            raise RuntimeError(f"M447 aggregate batch status invalid: {batch_id}")
        for line in path.read_text(encoding="utf-8").splitlines():
            row = json.loads(line)
            state = row["public_state"]
            if (state["bag_count"] == 0 and len(state["own_rack"]) + state["opponent_rack_size"] <= 6
                    and int(row["candidate_slate_size"]) >= MIN_SLATE):
                collected.append(row)
    unique_groups = {int(row["seed"]) for row in collected}
    if len(unique_groups) < 5:
        raise RuntimeError("M448 validation group minimum failed")
    return collected


def _run(*, check_only: bool = False) -> dict:
    frozen = verify_freeze()
    audit = json.loads((VAULT / "M-447_public_audit.json").read_text(encoding="utf-8"))
    if not audit.get("validation_gate", {}).get("open_m448_regret_analysis"):
        raise RuntimeError("M448 audit gate is closed")
    if check_only:
        return {"status": "PREFLIGHT_PASS", "eligible_validation_rows": frozen["eligible_validation_rows"],
                "eligible_validation_groups": frozen["eligible_validation_groups"]}
    if OUTPUT.exists():
        raise FileExistsError("M448 result output already exists")
    started = time.perf_counter()
    deadline = started + ANALYSIS_CAP_SECONDS
    lexicon = get_cached_lexicon(default_lexicon_path())
    rows = _collect_rows()
    observations = []
    for index, row in enumerate(rows):
        if time.perf_counter() >= deadline:
            raise TimeoutError("M448 total analysis wall cap reached")
        view = _to_view(row, lexicon)
        oracle_game = game_from_public_view(view)
        oracle = native_solve_exact(oracle_game, root_player=view.player, max_rack_tiles=6)
        legal = generate_plays(view.board, view.rack, lexicon)
        legal_keys = {_move_key(move) for move in legal}
        if not legal:
            legal_keys.add(_move_key(pass_move()))
        arms = (("baseline", False), ("treatment", True))
        if index % 2:
            arms = tuple(reversed(arms))
        result = {}
        for arm, keep_completed in arms:
            agent = _agent(view, keep_completed, int(row["seed"]) + int(row["turn_index"]))
            decision_start = time.perf_counter()
            move = agent.choose(view)
            decision_ms = (time.perf_counter() - decision_start) * 1000.0
            if move is None:
                raise ValueError(f"empty action at {row['seed']}:{row['turn_index']}:{arm}")
            move_legal = _move_key(move) in legal_keys
            if not move_legal:
                raise ValueError(f"illegal action at {row['seed']}:{row['turn_index']}:{arm}")
            if decision_ms > 6250.0:
                raise TimeoutError(f"decision latency gate exceeded at {row['seed']}:{row['turn_index']}:{arm}")
            utility = _continuation_utility(view, move)
            stats = agent.last_stats
            regret = int(oracle.score_diff - utility)
            result[arm] = {
                "move": _move_key(move), "continuation_utility": utility, "regret": regret,
                "decision_ms": round(decision_ms, 3),
                "exact_nodes": int(getattr(stats, "exact_nodes", 0)),
                "exact_completed": bool(getattr(stats, "exact_solves", 0) == 1),
                "legal": move_legal,
            }
        observations.append({
            "seed": int(row["seed"]), "turn_index": int(row["turn_index"]),
            "candidate_slate_size": int(row["candidate_slate_size"]),
            "oracle_utility": int(oracle.score_diff), "oracle_nodes": int(oracle.nodes),
            "baseline": result["baseline"], "treatment": result["treatment"],
            "regret_delta": result["treatment"]["regret"] - result["baseline"]["regret"],
        })
        print(f"row={index + 1}/{len(rows)} seed={row['seed']} turn={row['turn_index']} "
              f"delta={observations[-1]['regret_delta']}", flush=True)
    grouped = defaultdict(list)
    for row in observations:
        grouped[row["seed"]].append(row["regret_delta"])
    group_results = [{"seed": seed, "eligible_rows": len(deltas), "mean_regret_delta": mean(deltas)}
                     for seed, deltas in sorted(grouped.items())]
    game_macro = mean(row["mean_regret_delta"] for row in group_results)
    improved_groups = sum(row["mean_regret_delta"] < 0 for row in group_results)
    all_complete = all(row[arm]["exact_completed"] for row in observations for arm in ("baseline", "treatment"))
    result = {
        "experiment_id": "M-448", "status": "COMPLETE",
        "source_audit_sha256": _hash(VAULT / "M-447_public_audit.json"),
        "validation_rows": len(observations), "validation_game_groups": len(group_results),
        "primary_game_macro_mean_regret_delta": game_macro,
        "improved_validation_groups": improved_groups,
        "all_validation_group_results": group_results,
        "all_arm_returns_legal": all(row[arm]["legal"] for row in observations for arm in ("baseline", "treatment")),
        "max_decision_ms": max(row[arm]["decision_ms"] for row in observations for arm in ("baseline", "treatment")),
        "incomplete_exact_solves": sum(not row[arm]["exact_completed"] for row in observations for arm in ("baseline", "treatment")),
        "exact_solves_complete_in_both_arms_all_rows": all_complete,
        "no_signal_because_all_solves_completed": all_complete,
        "prediction_pass": not all_complete and game_macro < 0 and improved_groups >= 3 and
                           all(row[arm]["legal"] for row in observations for arm in ("baseline", "treatment")) and
                           max(row[arm]["decision_ms"] for row in observations for arm in ("baseline", "treatment")) <= 6250.0,
        "elapsed_seconds": round(time.perf_counter() - started, 3),
        "validation_test_opened": True, "training_values_opened": False,
        "champion_default_ex182_changed": False,
        "observations": observations,
    }
    OUTPUT.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({key: result[key] for key in ("status", "validation_rows", "validation_game_groups",
        "primary_game_macro_mean_regret_delta", "improved_validation_groups", "max_decision_ms",
        "prediction_pass", "elapsed_seconds")}, sort_keys=True))
    return result


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--preflight", action="store_true")
    args = parser.parse_args(argv)
    _run(check_only=args.preflight)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
