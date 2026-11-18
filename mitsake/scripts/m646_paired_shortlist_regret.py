"""M646 exact paired shortlist oracle; the common full-action reference cancels."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import random
import statistics
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))

from scrabble_engine.board import Board
from scrabble_engine.evaluate import equity, exposure_penalty, tie_key
from scrabble_engine.game import Game, PublicView
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import Move, generate_plays, pass_move, generate_exchanges
from scrabble_engine.native_bridge import native_list_plays
from scrabble_engine.search_sampling import stable_candidate_id
from scrabble_engine.tiles import Tile

EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
COHORT = EXP / "M-646_public_state_cohort.json"
FREEZE = EXP / "M-646_implementation_freeze.json"
OUTCOMES = EXP / "M-646_paired_shortlist_outcomes.json"
ANALYSIS = EXP / "M-646_paired_shortlist_analysis.json"
SEEDS = list(range(64610001, 64610065))
WORLD_SEED_ROOT = 64620001
BOOTSTRAP_SEED = 64650001
HARD_CAP_SECONDS = 1800
WORLD_COUNT = 8


def _move_key(move):
    return (move.kind, move.direction,
            tuple(sorted((p.row, p.col, p.letter, p.is_blank) for p in move.placements)), move.score)


def _action_id(move):
    return hashlib.sha256(json.dumps(_move_key(move), separators=(",", ":")).encode()).hexdigest()[:20]


def _equity_key(board, rack, move, lex_name):
    return (equity(board, rack, move, lexicon_name=lex_name), move.score, tie_key(move))


def control_selector(plays: list[Move], view: PublicView) -> list[Move]:
    by_equity = sorted(plays, key=lambda m: _equity_key(view.board, view.rack, m, view.lexicon.name), reverse=True)[:4]
    by_score = sorted(plays, key=lambda m: (m.score, tie_key(m)), reverse=True)[:8]
    unique = {_action_id(m): m for m in by_equity + by_score}
    return sorted(unique.values(), key=lambda m: _equity_key(view.board, view.rack, m, view.lexicon.name), reverse=True)[:12]


def _dominates(a, b):
    return all(x >= y for x, y in zip(a, b)) and any(x > y for x, y in zip(a, b))


def treatment_selector(plays: list[Move], view: PublicView, control: list[Move]) -> list[Move]:
    protected = sorted(control, key=lambda m: _equity_key(view.board, view.rack, m, view.lexicon.name), reverse=True)[:8]
    protected_ids = {_action_id(m) for m in protected}
    remaining = []
    for move in plays:
        aid = _action_id(move)
        if aid not in protected_ids:
            obj = (float(move.score), equity(view.board, view.rack, move, lexicon_name=view.lexicon.name),
                   -float(exposure_penalty(view.board, move.placements)))
            remaining.append((move, aid, obj))
    ordered = []
    while remaining and len(ordered) < 4:
        front = [row for row in remaining if not any(
            other is not row and _dominates(other[2], row[2]) for other in remaining
        )]
        distance = {row[1]: 0.0 for row in front}
        for axis in range(3):
            ranked = sorted(front, key=lambda r: (r[2][axis], r[1]))
            if len(ranked) <= 2:
                for row in ranked:
                    distance[row[1]] = math.inf
                continue
            span = ranked[-1][2][axis] - ranked[0][2][axis]
            distance[ranked[0][1]] = distance[ranked[-1][1]] = math.inf
            if span:
                for i in range(1, len(ranked) - 1):
                    row = ranked[i]
                    if not math.isinf(distance[row[1]]):
                        distance[row[1]] += (ranked[i + 1][2][axis] - ranked[i - 1][2][axis]) / span
        front.sort(key=lambda r: (distance[r[1]], r[2][1], r[2][0], tie_key(r[0])), reverse=True)
        ordered.extend(front)
        front_ids = {r[1] for r in front}
        remaining = [r for r in remaining if r[1] not in front_ids]
    fringe = [r[0] for r in ordered[:4]]
    if len(fringe) < 4:
        fringe_ids = {_action_id(m) for m in fringe}
        fringe.extend(m for m in control if _action_id(m) not in protected_ids
                      and _action_id(m) not in fringe_ids and len(fringe) < 4)
    selected = {_action_id(m): m for m in protected + fringe}
    return sorted(selected.values(), key=lambda m: _equity_key(view.board, view.rack, m, view.lexicon.name), reverse=True)[:12]


def _tile(token):
    return Tile(token.upper() if token.islower() else token, token.islower() or token == "?")


def _board_data(board):
    return [[None if tile is None else tile.token() for tile in row] for row in board.grid]


def _view_data(game, seed, ply, plays):
    view = game.public_view()
    return {"game_id": f"m646-{seed}", "seed": seed, "ply": ply,
            "board": _board_data(view.board), "rack": [t.token() for t in view.rack],
            "unseen": dict(sorted(view.unseen.items())), "opponent_rack_size": view.opponent_rack_size,
            "bag_count": view.bag_count, "scores": list(view.scores), "player": view.player,
            "endgame_mode": view.endgame_mode, "consecutive_zeros": view.consecutive_zeros,
            "legal_action_ids": sorted(_action_id(m) for m in plays), "legal_count": len(plays)}


def _load_view(state, lex):
    board = Board()
    for r, row in enumerate(state["board"]):
        for c, token in enumerate(row):
            if token is not None:
                board.grid[r][c] = _tile(token)
    board.sync_placed_count()
    return PublicView(board, tuple(_tile(t) for t in state["rack"]), Counter(state["unseen"]),
                      state["opponent_rack_size"], state["bag_count"], tuple(state["scores"]),
                      state["player"], lex, state["endgame_mode"], state["consecutive_zeros"])


def collect():
    lex = get_cached_lexicon(str(default_lexicon_path()))
    states = []
    for seed in SEEDS:
        game = Game.new(lex, seed=seed)
        policy_rng = random.Random(seed ^ 0x646A11)
        for ply in range(120):
            if game.over:
                break
            view = game.public_view()
            plays = native_list_plays(view.board, view.rack, lex)
            if ply >= 8 and view.bag_count >= 10 and len(view.rack) == 7 and len(plays) >= 40:
                states.append(_view_data(game, seed, ply, plays))
                break
            if plays:
                ranked = sorted(plays, key=lambda m: _equity_key(view.board, view.rack, m, lex.name), reverse=True)
                game.apply(ranked[policy_rng.randrange(min(8, len(ranked)))])
            else:
                options = generate_exchanges(view.rack, view.bag_count)
                game.apply(options[0] if options else pass_move())
    data = {"experiment_id": "M-646", "stage": "PUBLIC_ONLY_COHORT", "lexicon": {"name": lex.name, "path": lex.path},
            "seeds": SEEDS, "state_policy": "first eligible at/after ply 8; uniform among top 8 static-equity plays",
            "states": states, "distinct_games": len({s["game_id"] for s in states}),
            "hidden_rack_or_bag_order_serialized": False, "oracle_values_generated": False}
    COHORT.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"states": len(states), "games": data["distinct_games"], "path": str(COHORT)}))
    if len(states) < 24 or data["distinct_games"] < 24:
        print("STOP: preregistered cohort gate failed; no rack worlds/oracle values generated.")


def freeze():
    data = json.loads(COHORT.read_text(encoding="utf-8"))
    if len(data["states"]) < 24 or data["distinct_games"] < 24:
        raise SystemExit("M646 cohort minimum not met")
    paths = [Path(__file__), ROOT / "mitsake/scrabble_engine/agents.py", ROOT / "mitsake/scrabble_engine/evaluate.py",
             ROOT / "mitsake/scrabble_engine/game.py", ROOT / "mitsake/scrabble_engine/moves.py",
             ROOT / "mitsake/scrabble_engine/native_bridge.py", ROOT / "mitsake/scrabble_native/src/lib.rs",
             ROOT / "mitsake/scrabble_native/src/movegen.rs"]
    hashes = {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}
    frozen = {"experiment_id": "M-646", "status": "FROZEN_PRE_ORACLE",
              "cohort_sha256": hashlib.sha256(COHORT.read_bytes()).hexdigest(), "source_sha256": hashes,
              "world_seed_root": WORLD_SEED_ROOT, "worlds_per_state": WORLD_COUNT,
              "bootstrap_seed": BOOTSTRAP_SEED, "hard_cap_seconds": HARD_CAP_SECONDS,
              "full_action_reference_evaluated": False, "paired_endpoint_exactly_equivalent": True}
    FREEZE.write_text(json.dumps(frozen, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": frozen["status"], "path": str(FREEZE)}))


def _draw_worlds(unseen, n, rng):
    tokens = [token for token, count in sorted(unseen.items()) for _ in range(count)]
    return [[_tile(token) for token in rng.sample(tokens, n)] for _ in range(WORLD_COUNT)]


def _apply_action(board, move):
    result = board.copy()
    for p in move.placements:
        result.place(p.row, p.col, Tile(p.letter, p.is_blank))
    return result


def run_oracle():
    frozen = json.loads(FREEZE.read_text(encoding="utf-8"))
    if frozen["status"] != "FROZEN_PRE_ORACLE" or hashlib.sha256(COHORT.read_bytes()).hexdigest() != frozen["cohort_sha256"]:
        raise SystemExit("M646 freeze/cohort hash mismatch")
    cohort = json.loads(COHORT.read_text(encoding="utf-8"))
    lex = get_cached_lexicon(cohort["lexicon"]["path"])
    started = time.monotonic()
    records = []
    for state_index, state in enumerate(cohort["states"]):
        view = _load_view(state, lex)
        plays = native_list_plays(view.board, view.rack, lex)
        legal = {_action_id(m): m for m in plays}
        if sorted(legal) != state["legal_action_ids"]:
            raise RuntimeError(f"complete root action identity mismatch: {state['game_id']}")
        control = control_selector(plays, view)
        treatment = treatment_selector(plays, view, control)
        control_ids = [_action_id(m) for m in control]
        treatment_ids = [_action_id(m) for m in treatment]
        if len(control_ids) > 12 or len(treatment_ids) > 12 or len(set(treatment_ids)) != len(treatment_ids):
            raise RuntimeError("candidate set size/uniqueness failure")
        core = sorted(control, key=lambda m: _equity_key(view.board, view.rack, m, lex.name), reverse=True)[:8]
        if not {_action_id(m) for m in core}.issubset(set(treatment_ids)):
            raise RuntimeError("protected core missing")
        top_equity = max(plays, key=lambda m: _equity_key(view.board, view.rack, m, lex.name))
        if _action_id(top_equity) not in treatment_ids:
            raise RuntimeError("top equity action missing")

        union_ids = list(dict.fromkeys(control_ids + treatment_ids))
        if len(union_ids) > 16:
            raise RuntimeError("shortlist union exceeded registered 16-action bound")
        worlds_rng = random.Random(WORLD_SEED_ROOT + state["seed"] * 131 + state["ply"])
        worlds = _draw_worlds(view.unseen, view.opponent_rack_size, worlds_rng)
        world_ids = [hashlib.sha256("".join(sorted(t.token() for t in rack)).encode()).hexdigest()[:16]
                     for rack in worlds]
        action_world_values = {}
        for aid in union_ids:
            if time.monotonic() - started > HARD_CAP_SECONDS:
                raise TimeoutError("M646 registered 1,800-second hard cap reached")
            action = legal[aid]
            after = _apply_action(view.board, action)
            values = []
            for rack in worlds:
                replies = native_list_plays(after, rack, lex)
                best_reply = max((equity(after, rack, reply, lexicon_name=lex.name) for reply in replies), default=0.0)
                values.append(float(action.score) - best_reply)
            action_world_values[aid] = values
        means = {aid: sum(vals) / len(vals) for aid, vals in action_world_values.items()}
        control_best_id = max(control_ids, key=lambda aid: (means[aid], aid))
        treatment_best_id = max(treatment_ids, key=lambda aid: (means[aid], aid))
        b_value, t_value = means[control_best_id], means[treatment_best_id]
        d = b_value - t_value
        # Exact cancellation identity; no full-action optimum is computed.
        direct_synthetic_reference = max(b_value, t_value) + 123.456789
        direct_regret_difference = (direct_synthetic_reference - t_value) - (direct_synthetic_reference - b_value)
        if abs(d - direct_regret_difference) > 1e-10:
            raise RuntimeError("paired regret cancellation identity failed")
        records.append({"game_id": state["game_id"], "seed": state["seed"], "ply": state["ply"],
                        "control_action_ids": control_ids, "treatment_action_ids": treatment_ids,
                        "union_action_ids": union_ids, "union_size": len(union_ids),
                        "control_best_action": control_best_id, "treatment_best_action": treatment_best_id,
                        "control_best_mean_utility": b_value, "treatment_best_mean_utility": t_value,
                        "treatment_regret_minus_control_regret": d,
                        "shared_world_ids": world_ids, "world_count": len(worlds),
                        "exact_cancellation_identity_checked": True,
                        "absolute_regret_or_full_action_best_evaluated": False})
        OUTCOMES.write_text(json.dumps({"experiment_id": "M-646", "status": "PARTIAL",
                                       "cohort_sha256": frozen["cohort_sha256"], "records": records,
                                       "elapsed_seconds": time.monotonic() - started}, indent=2) + "\n", encoding="utf-8")
        print(f"state {state_index+1}/{len(cohort['states'])}: {state['game_id']} union={len(union_ids)} elapsed={time.monotonic()-started:.1f}s")
    payload = json.loads(OUTCOMES.read_text(encoding="utf-8"))
    payload["status"] = "COMPLETE"
    OUTCOMES.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


def analyze():
    data = json.loads(OUTCOMES.read_text(encoding="utf-8"))
    if data["status"] != "COMPLETE":
        raise SystemExit("M646 requires complete frozen outcomes")
    diffs = [float(r["treatment_regret_minus_control_regret"]) for r in data["records"]]
    mean = statistics.mean(diffs)
    rng = random.Random(BOOTSTRAP_SEED)
    boot = sorted(statistics.mean(diffs[rng.randrange(len(diffs))] for _ in diffs) for _ in range(20000))
    upper = boot[int(.975 * len(boot))]
    lower = boot[int(.025 * len(boot))]
    treatment_guard = all(d <= 10 for d in diffs)
    result = {"experiment_id": "M-646", "status": "ANALYZED_DIAGNOSTIC_ONLY",
              "states": len(diffs), "games": len({r["game_id"] for r in data["records"]}),
              "mean_treatment_regret_minus_control_regret": mean,
              "game_cluster_bootstrap_95_ci": [lower, upper], "bootstrap_replicates": 20000,
              "bootstrap_seed": BOOTSTRAP_SEED, "max_per_state_treatment_harm": max(diffs),
              "primary_gate_pass": mean <= -1.0 and upper < 0.0,
              "comparative_guardrails_pass": mean <= 0.0 and treatment_guard,
              "absolute_regret_reported": False, "full_action_reference_evaluated": False,
              "strength_claim": False}
    ANALYSIS.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("stage", choices=("collect", "freeze", "oracle", "analyze"))
    stage = parser.parse_args().stage
    {"collect": collect, "freeze": freeze, "oracle": run_oracle, "analyze": analyze}[stage]()


if __name__ == "__main__":
    main()
