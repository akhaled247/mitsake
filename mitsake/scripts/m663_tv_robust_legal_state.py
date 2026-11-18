"""M663 fresh legal-state transfer diagnostic for M662's TV-robust rule."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import random
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))

from scrabble_engine.board import Board
from scrabble_engine.evaluate import equity, leave_value, remaining_letters, tie_key
from scrabble_engine.game import Game, PublicView
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import generate_exchanges, pass_move
from scrabble_engine.native_bridge import native_list_plays
from scrabble_engine.opponent_model_choice import (
    score_root_actions,
    score_root_actions_tv_robust,
)
from scrabble_engine.tiles import Tile

EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
COHORT = EXP / "M-663_public_state_cohort.json"
SOURCE_FREEZE = EXP / "M-663_source_freeze.json"
FREEZE = EXP / "M-663_implementation_freeze.json"
TRAIN = EXP / "M-663_training_decisions.json"
DECISION_FREEZE = EXP / "M-663_decision_freeze.json"
HELDOUT = EXP / "M-663_heldout_payoffs.json"
ANALYSIS = EXP / "M-663_analysis.json"
STATE_SEEDS = tuple(range(66310001, 66310033))
TRAIN_WORLD_ROOT = 66320001
HELDOUT_WORLD_ROOT = 66330001
BOOTSTRAP_SEED = 66350001
MIN_GAMES = 24
DELTA = 0.10
MODEL_WEIGHTS = (1.0, 1.0, 1.0)
SOURCE_PATHS = (
    "ai-vault-scrabble/AI_Vault/experiments/M-663_tv_robust_legal_state_transfer_preregistration.md",
    "docs/plan/benchmark-seeds.md",
    "mitsake/scripts/m663_tv_robust_legal_state.py",
    "mitsake/tests/test_m663_tv_robust_legal_state.py",
    "mitsake/lexicons/nwl23.txt",
    "mitsake/scrabble_engine/board.py",
    "mitsake/scrabble_engine/evaluate.py",
    "mitsake/scrabble_engine/game.py",
    "mitsake/scrabble_engine/klv2_reader.py",
    "mitsake/scrabble_engine/lexicon.py",
    "mitsake/scrabble_engine/moves.py",
    "mitsake/scrabble_engine/native_bridge.py",
    "mitsake/scrabble_engine/opponent_model_choice.py",
    "mitsake/scrabble_engine/rules.py",
    "mitsake/scrabble_engine/tiles.py",
    "mitsake/scrabble_native/src/board.rs",
    "mitsake/scrabble_native/src/lib.rs",
    "mitsake/scrabble_native/src/movegen.rs",
    "mitsake/scrabble_native/src/rules.rs",
    "mitsake/scrabble_native/src/score.rs",
    "mitsake/scrabble_native/src/trie.rs",
    "mitsake/.venv/Lib/site-packages/scrabble_native/scrabble_native.cp313-win_amd64.pyd",
)


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _tile(token: str) -> Tile:
    return Tile(token.upper() if token.islower() else token, token.islower() or token == "?")


def _move_key(move) -> tuple:
    return (
        move.kind,
        move.direction,
        tuple(sorted((p.row, p.col, p.letter, p.is_blank) for p in move.placements)),
        move.score,
    )


def _move_id(move) -> str:
    return hashlib.sha256(
        json.dumps(_move_key(move), separators=(",", ":"), ensure_ascii=True).encode()
    ).hexdigest()[:20]


def _equity_key(board: Board, rack: tuple[Tile, ...], move, lexicon_name: str) -> tuple:
    return (equity(board, rack, move, lexicon_name=lexicon_name), move.score, tie_key(move))


def _root_candidates(plays: list, board: Board, rack: tuple[Tile, ...], lexicon_name: str) -> list:
    by_equity = sorted(
        plays, key=lambda m: _equity_key(board, rack, m, lexicon_name), reverse=True
    )[:4]
    by_score = sorted(plays, key=lambda m: (m.score, tie_key(m)), reverse=True)[:8]
    unique = {_move_id(move): move for move in by_equity + by_score}
    return sorted(
        unique.values(),
        key=lambda m: _equity_key(board, rack, m, lexicon_name),
        reverse=True,
    )[:12]


def _public_state(game: Game, seed: int, ply: int, plays: list, lexicon_name: str) -> dict:
    view = game.public_view()
    return {
        "seed": seed,
        "game_id": f"m663-local-{seed}",
        "ply": ply,
        "board": [[None if tile is None else tile.token() for tile in row] for row in view.board.grid],
        "rack": [tile.token() for tile in view.rack],
        "unseen": dict(sorted(view.unseen.items())),
        "opponent_rack_size": view.opponent_rack_size,
        "bag_count": view.bag_count,
        "scores": list(view.scores),
        "player": view.player,
        "endgame_mode": view.endgame_mode,
        "consecutive_zeros": view.consecutive_zeros,
        "legal_count": len(plays),
        "candidate_ids": [_move_id(move) for move in _root_candidates(plays, view.board, view.rack, lexicon_name)],
    }


def _view(state: dict, lex) -> PublicView:
    board = Board()
    for row, line in enumerate(state["board"]):
        for col, token in enumerate(line):
            if token is not None:
                board.grid[row][col] = _tile(token)
    board.sync_placed_count()
    return PublicView(
        board,
        tuple(_tile(token) for token in state["rack"]),
        Counter(state["unseen"]),
        state["opponent_rack_size"],
        state["bag_count"],
        tuple(state["scores"]),
        state["player"],
        lex,
        state["endgame_mode"],
        state["consecutive_zeros"],
    )


def _collect(timeout_seconds: float = 600.0) -> dict:
    started = time.monotonic()
    lex = get_cached_lexicon(str(default_lexicon_path()))
    states = []
    for seed in STATE_SEEDS:
        if time.monotonic() - started > timeout_seconds:
            raise TimeoutError("M663 public state collection exceeded 600 seconds")
        game = Game.new(lex, seed=seed)
        policy_rng = random.Random(seed ^ 0x663A11)
        for ply in range(120):
            if time.monotonic() - started > timeout_seconds:
                raise TimeoutError("M663 public state collection exceeded 600 seconds")
            if game.over:
                break
            view = game.public_view()
            plays = native_list_plays(view.board, view.rack, lex)
            if (
                ply >= 8
                and view.bag_count >= 10
                and len(view.rack) == 7
                and len(plays) >= 40
            ):
                states.append(_public_state(game, seed, ply, plays, lex.name))
                break
            if plays:
                ranked = sorted(
                    plays,
                    key=lambda move: _equity_key(view.board, view.rack, move, lex.name),
                    reverse=True,
                )
                game.apply(ranked[policy_rng.randrange(min(8, len(ranked)))])
            else:
                exchanges = generate_exchanges(view.rack, view.bag_count)
                game.apply(exchanges[0] if exchanges else pass_move())

    result = {
        "experiment": "M663",
        "stage": "PUBLIC_STATES_ONLY",
        "seed_block": [STATE_SEEDS[0], STATE_SEEDS[-1]],
        "seed_count": len(STATE_SEEDS),
        "state_count": len(states),
        "distinct_game_count": len({state["game_id"] for state in states}),
        "states": states,
        "hidden_rack_values_opened": False,
        "reply_values_generated": False,
        "elapsed_seconds": time.monotonic() - started,
        "timeout_seconds": timeout_seconds,
        "passed_feasibility": len(states) >= MIN_GAMES,
    }
    COHORT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: result[key] for key in (
        "stage", "state_count", "distinct_game_count", "elapsed_seconds", "passed_feasibility"
    )}, indent=2))
    return result


def collect() -> None:
    _collect()


def freeze_sources() -> None:
    source_hashes = {path: _sha(ROOT / path) for path in SOURCE_PATHS}
    frozen = {
        "experiment": "M663",
        "status": "SOURCE_AND_TESTS_FROZEN_BEFORE_COLLECTION",
        "source_sha256": source_hashes,
        "state_seeds": [STATE_SEEDS[0], STATE_SEEDS[-1]],
        "train_world_root": TRAIN_WORLD_ROOT,
        "heldout_world_root": HELDOUT_WORLD_ROOT,
        "bootstrap_seed": BOOTSTRAP_SEED,
        "delta": DELTA,
        "model_weights": MODEL_WEIGHTS,
        "collection_timeout_seconds": 600,
        "scoring_timeout_seconds": 1800,
    }
    SOURCE_FREEZE.write_text(json.dumps(frozen, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": frozen["status"], "source_count": len(source_hashes)}))


def freeze_cohort() -> None:
    if not COHORT.exists():
        raise SystemExit("collect public states before freezing")
    if not SOURCE_FREEZE.exists():
        raise SystemExit("freeze implementation and tests before collection")
    source_freeze = json.loads(SOURCE_FREEZE.read_text(encoding="utf-8"))
    for rel, expected in source_freeze["source_sha256"].items():
        if _sha(ROOT / rel) != expected:
            raise SystemExit(f"M663 source changed after pre-collection freeze: {rel}")
    cohort = json.loads(COHORT.read_text(encoding="utf-8"))
    if not cohort["passed_feasibility"]:
        raise SystemExit("public-state minimum failed; refusing to freeze scoring")
    frozen = {
        "experiment": "M663",
        "status": "FROZEN_BEFORE_TRAINING_VALUES",
        "source_freeze_sha256": _sha(SOURCE_FREEZE),
        "cohort_sha256": _sha(COHORT),
        "source_sha256": source_freeze["source_sha256"],
        "train_world_root": TRAIN_WORLD_ROOT,
        "heldout_world_root": HELDOUT_WORLD_ROOT,
        "worlds_per_state": {"training": 3, "heldout": 6},
        "delta": DELTA,
        "model_weights": MODEL_WEIGHTS,
        "leave_value_backend": "handcrafted TILE_LEAVE fallback; NWL23 KLV2 artifact absent in this workspace",
        "hard_scoring_seconds": 1800,
    }
    FREEZE.write_text(json.dumps(frozen, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": frozen["status"], "cohort_sha256": frozen["cohort_sha256"]}))


def _verify_freeze() -> tuple[dict, dict, object]:
    if not FREEZE.exists() or not COHORT.exists():
        raise SystemExit("M663 cohort and source freeze are required")
    frozen = json.loads(FREEZE.read_text(encoding="utf-8"))
    cohort = json.loads(COHORT.read_text(encoding="utf-8"))
    if _sha(SOURCE_FREEZE) != frozen["source_freeze_sha256"]:
        raise SystemExit("M663 source-freeze hash mismatch")
    if _sha(COHORT) != frozen["cohort_sha256"]:
        raise SystemExit("M663 cohort hash mismatch")
    for rel, expected in frozen["source_sha256"].items():
        if _sha(ROOT / rel) != expected:
            raise SystemExit(f"M663 source hash mismatch: {rel}")
    if not cohort["passed_feasibility"]:
        raise SystemExit("M663 cohort infeasible")
    lex = get_cached_lexicon(str(default_lexicon_path()))
    return frozen, cohort, lex


def _candidate_moves(state: dict, lex) -> tuple[PublicView, list]:
    view = _view(state, lex)
    all_plays = native_list_plays(view.board, view.rack, lex)
    candidates = _root_candidates(all_plays, view.board, view.rack, lex.name)
    ids = [_move_id(move) for move in candidates]
    if len(candidates) != len(set(ids)) or ids != state["candidate_ids"]:
        raise ValueError(f"candidate regeneration mismatch for {state['game_id']}")
    return view, candidates


def _sample_rack(unseen: Counter, size: int, rng: random.Random) -> tuple[Tile, ...]:
    bag = [token for token, count in sorted(unseen.items()) for _ in range(count)]
    if size > len(bag):
        raise ValueError("opponent rack exceeds public unseen multiset")
    return tuple(_tile(token) for token in rng.sample(bag, size))


def _board_after(board: Board, move) -> Board:
    result = board.copy()
    for placement in move.placements:
        result.place(placement.row, placement.col, Tile(placement.letter, placement.is_blank))
    return result


def _reply_policy_scores(board: Board, rack: tuple[Tile, ...], lex) -> tuple[float, float, float]:
    replies = native_list_plays(board, rack, lex)
    if not replies:
        return (0.0, 0.0, 0.0)
    by_score = max(replies, key=lambda move: (move.score, tie_key(move)))
    by_equity = max(
        replies,
        key=lambda move: _equity_key(board, rack, move, lex.name),
    )
    eqs = [equity(board, rack, move, lexicon_name=lex.name) for move in replies]
    max_eq = max(eqs)
    weights = [math.exp((value - max_eq) / 4.0) for value in eqs]
    softmax_score = sum(weight * move.score for weight, move in zip(weights, replies)) / sum(weights)
    return (float(by_score.score), float(by_equity.score), float(softmax_score))


def _payoff_matrix(state: dict, lex, world_root: int, world_count: int,
                   deadline: float | None = None) -> list[list[float]]:
    view, candidates = _candidate_moves(state, lex)
    sums = [[0.0, 0.0, 0.0] for _ in candidates]
    state_index = int(state["seed"]) - STATE_SEEDS[0]
    for world_index in range(world_count):
        if deadline is not None and time.monotonic() >= deadline:
            raise TimeoutError("M663 scoring exceeded 1,800-second hard cap")
        rng_seed = world_root ^ (int(state["seed"]) << 8) ^ state_index ^ world_index
        opponent_rack = _sample_rack(view.unseen, view.opponent_rack_size, random.Random(rng_seed))
        for action_index, move in enumerate(candidates):
            if deadline is not None and time.monotonic() >= deadline:
                raise TimeoutError("M663 scoring exceeded 1,800-second hard cap")
            board = _board_after(view.board, move)
            reply_scores = _reply_policy_scores(board, opponent_rack, lex)
            # The frozen proxy uses the remaining own rack after the root play.
            own_leave = leave_value(remaining_letters(view.rack, move.placements), lexicon_name=lex.name)
            root_value = float(move.score) + own_leave
            for model_index, reply_score in enumerate(reply_scores):
                sums[action_index][model_index] += root_value - reply_score
    return [[value / world_count for value in row] for row in sums]


def train() -> None:
    frozen, cohort, lex = _verify_freeze()
    rows = []
    started = time.monotonic()
    deadline = started + float(frozen["hard_scoring_seconds"])
    for state in cohort["states"]:
        matrix = _payoff_matrix(state, lex, TRAIN_WORLD_ROOT, 3, deadline)
        nominal_choice, nominal_values = score_root_actions(
            matrix, model_weights=MODEL_WEIGHTS, criterion="posterior_predictive"
        )
        robust_choice, robust_values = score_root_actions_tv_robust(
            matrix, model_weights=MODEL_WEIGHTS, delta=DELTA
        )
        rows.append({
            "game_id": state["game_id"],
            "seed": state["seed"],
            "candidate_ids": state["candidate_ids"],
            "training_payoff_matrix": matrix,
            "nominal_choice_index": nominal_choice,
            "robust_choice_index": robust_choice,
            "nominal_values": nominal_values,
            "robust_values": robust_values,
        })
    result = {
        "experiment": "M663",
        "stage": "TRAINING_CHOICES_FROZEN",
        "freeze_sha256": _sha(FREEZE),
        "rows": rows,
        "heldout_values_read": False,
        "elapsed_seconds": time.monotonic() - started,
    }
    TRAIN.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"stage": result["stage"], "rows": len(rows), "elapsed_seconds": result["elapsed_seconds"]}))


def seal_decisions() -> None:
    frozen, cohort, _ = _verify_freeze()
    if not TRAIN.exists():
        raise SystemExit("training decisions are required before sealing")
    train_data = json.loads(TRAIN.read_text(encoding="utf-8"))
    if train_data["stage"] != "TRAINING_CHOICES_FROZEN" or train_data["heldout_values_read"]:
        raise SystemExit("invalid M663 training decision artifact")
    if len(train_data["rows"]) != len(cohort["states"]):
        raise SystemExit("training decisions do not cover the frozen cohort")
    decision_freeze = {
        "experiment": "M663",
        "status": "HELDOUT_SEALED_UNTIL_DECISION_HASHED",
        "source_freeze_sha256": _sha(FREEZE),
        "training_decisions_sha256": _sha(TRAIN),
        "game_count": len(train_data["rows"]),
    }
    DECISION_FREEZE.write_text(json.dumps(decision_freeze, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(decision_freeze, indent=2))


def heldout() -> None:
    frozen, cohort, lex = _verify_freeze()
    if not TRAIN.exists() or not DECISION_FREEZE.exists():
        raise SystemExit("seal training choices before opening held-out worlds")
    train_data = json.loads(TRAIN.read_text(encoding="utf-8"))
    decision_freeze = json.loads(DECISION_FREEZE.read_text(encoding="utf-8"))
    if _sha(TRAIN) != decision_freeze["training_decisions_sha256"]:
        raise SystemExit("M663 training decisions changed after selection freeze")
    if _sha(FREEZE) != decision_freeze["source_freeze_sha256"]:
        raise SystemExit("M663 source freeze changed after decision seal")
    started = time.monotonic()
    remaining_seconds = float(frozen["hard_scoring_seconds"]) - float(train_data["elapsed_seconds"])
    deadline = started + max(0.0, remaining_seconds)
    output = []
    for state, decision in zip(cohort["states"], train_data["rows"]):
        if state["game_id"] != decision["game_id"]:
            raise ValueError("M663 training/state order mismatch")
        matrix = _payoff_matrix(state, lex, HELDOUT_WORLD_ROOT, 6, deadline)
        output.append({
            "game_id": state["game_id"],
            "heldout_payoff_matrix": matrix,
            "nominal_choice_index": decision["nominal_choice_index"],
            "robust_choice_index": decision["robust_choice_index"],
            "candidate_ids": state["candidate_ids"],
        })
    result = {
        "experiment": "M663",
        "stage": "HELDOUT_PAYOFFS",
        "decision_freeze_sha256": _sha(DECISION_FREEZE),
        "rows": output,
        "elapsed_seconds": time.monotonic() - started,
    }
    HELDOUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"stage": result["stage"], "rows": len(output), "elapsed_seconds": result["elapsed_seconds"]}))


def _bootstrap_ci(values: list[float]) -> tuple[float, float, float]:
    rng = random.Random(BOOTSTRAP_SEED)
    count = len(values)
    replicates = []
    for _ in range(20000):
        sample = [values[rng.randrange(count)] for _ in range(count)]
        replicates.append(sum(sample) / count)
    replicates.sort()
    lower = replicates[math.ceil(0.025 * len(replicates)) - 1]
    upper = replicates[math.ceil(0.975 * len(replicates)) - 1]
    return sum(values) / count, lower, upper


def analyze() -> None:
    if not HELDOUT.exists() or not TRAIN.exists() or not DECISION_FREEZE.exists():
        raise SystemExit("M663 held-out, training, and decision-freeze artifacts are required")
    frozen, cohort, _ = _verify_freeze()
    held = json.loads(HELDOUT.read_text(encoding="utf-8"))
    train_data = json.loads(TRAIN.read_text(encoding="utf-8"))
    decision_freeze = json.loads(DECISION_FREEZE.read_text(encoding="utf-8"))
    if held["decision_freeze_sha256"] != _sha(DECISION_FREEZE):
        raise SystemExit("M663 held-out decision-freeze hash mismatch")
    if _sha(TRAIN) != decision_freeze["training_decisions_sha256"]:
        raise SystemExit("M663 training decision hash mismatch")
    if train_data["freeze_sha256"] != _sha(FREEZE):
        raise SystemExit("M663 training source-freeze hash mismatch")
    if len(held["rows"]) != len(train_data["rows"]):
        raise SystemExit("M663 held-out/training row count mismatch")
    started = time.monotonic()
    primary = []
    nominal_delta = []
    changed = 0
    for train_row, hold_row in zip(train_data["rows"], held["rows"]):
        if train_row["game_id"] != hold_row["game_id"]:
            raise ValueError("M663 held-out/training order mismatch")
        if train_row["candidate_ids"] != hold_row["candidate_ids"]:
            raise ValueError("M663 candidate action identity mismatch")
        matrix = hold_row["heldout_payoff_matrix"]
        robust_choice = hold_row["robust_choice_index"]
        nominal_choice = hold_row["nominal_choice_index"]
        _, robust_values = score_root_actions_tv_robust(
            matrix, model_weights=MODEL_WEIGHTS, delta=DELTA
        )
        _, nominal_values = score_root_actions(
            matrix, model_weights=MODEL_WEIGHTS, criterion="posterior_predictive"
        )
        primary.append(robust_values[robust_choice] - robust_values[nominal_choice])
        nominal_delta.append(nominal_values[robust_choice] - nominal_values[nominal_choice])
        changed += robust_choice != nominal_choice

    primary_stats = _bootstrap_ci(primary)
    nominal_stats = _bootstrap_ci(nominal_delta)
    scoring_seconds = float(held["elapsed_seconds"]) + float(train_data["elapsed_seconds"])
    analysis_seconds = time.monotonic() - started
    result = {
        "experiment": "M663",
        "primary_family": "Opponent action/reply policy",
        "state_count": len(primary),
        "primary_robust_value_delta_mean_ci95": primary_stats,
        "nominal_value_delta_mean_ci95": nominal_stats,
        "choice_change_count": changed,
        "choice_change_fraction": changed / len(primary) if primary else None,
        "cohort_gate": len(primary) >= MIN_GAMES and len(primary) == len(cohort["states"]),
        "mechanism_gate": bool(primary and changed / len(primary) >= 0.10),
        "primary_gate": bool(primary and primary_stats[0] >= 1.0 and primary_stats[1] > 0.0),
        "nominal_guardrail": bool(nominal_stats[0] > -2.0),
        "scoring_seconds": scoring_seconds,
        "analysis_seconds": analysis_seconds,
        "combined_seconds": scoring_seconds + analysis_seconds,
        "runtime_gate": scoring_seconds + analysis_seconds <= 1800.0,
        "local_decision_value_only": True,
        "strength_claim_authorized": False,
    }
    result["advance_to_strength_preregistration"] = all(
        result[key] for key in ("cohort_gate", "mechanism_gate", "primary_gate", "nominal_guardrail", "runtime_gate")
    )
    ANALYSIS.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("stage", choices=("source-freeze", "collect", "cohort-freeze", "train", "seal", "heldout", "analyze"))
    args = parser.parse_args()
    {
        "collect": collect,
        "source-freeze": freeze_sources,
        "cohort-freeze": freeze_cohort,
        "train": train,
        "seal": seal_decisions,
        "heldout": heldout,
        "analyze": analyze,
    }[args.stage]()


if __name__ == "__main__":
    main()
