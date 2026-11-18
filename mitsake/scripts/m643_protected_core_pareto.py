"""M643 protected-core Pareto-fringe root support diagnostic.

Stages are deliberately separate: collect public-only states, freeze implementation,
evaluate against common sampled rack worlds, then analyze the frozen outcomes.
"""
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
from scrabble_engine.evaluate import equity, exposure_penalty, tie_key
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import Move, generate_plays
from scrabble_engine.native_bridge import native_list_plays
from scrabble_engine.rules import Placement
from scrabble_engine.search_sampling import stable_candidate_id
from scrabble_engine.tiles import Tile, make_bag, rack_token

EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
COHORT = EXP / "M-643_public_state_cohort.json"
FREEZE = EXP / "M-643_implementation_freeze.json"
OUTCOMES = EXP / "M-643_one_reply_outcomes.json"
ANALYSIS = EXP / "M-643_one_reply_analysis.json"
SEEDS = list(range(64310001, 64310065))
WORLD_SEED_ROOT = 64320001
BOOTSTRAP_SEED = 64350001
MAX_SECONDS = 1800


def _move_key(move: Move):
    return (move.kind, move.direction, tuple(sorted((p.row, p.col, p.letter, p.is_blank) for p in move.placements)), move.score)


def _action_id(move: Move) -> str:
    raw = json.dumps(_move_key(move), separators=(",", ":"), ensure_ascii=True)
    return hashlib.sha256(raw.encode()).hexdigest()[:20]


def _equity_key(view, move):
    return (equity(view.board, view.rack, move, lexicon_name=view.lexicon.name), move.score, tie_key(move))


def _baseline(plays: list[Move], view) -> list[Move]:
    by_equity = sorted(plays, key=lambda m: _equity_key(view, m), reverse=True)[:4]
    by_score = sorted(plays, key=lambda m: (m.score, tie_key(m)), reverse=True)[:8]
    unique = {_action_id(m): m for m in by_equity + by_score}
    return sorted(unique.values(), key=lambda m: _equity_key(view, m), reverse=True)[:12]


def _dominates(a, b):
    return all(x >= y for x, y in zip(a, b)) and any(x > y for x, y in zip(a, b))


def _pareto_fringe(plays: list[Move], view, control: list[Move]) -> list[Move]:
    """Keep the eight best control actions; fill four slots by NSGA-II fronts."""
    protected = sorted(control, key=lambda m: _equity_key(view, m), reverse=True)[:8]
    protected_ids = {_action_id(m) for m in protected}
    rows = []
    for move in plays:
        aid = _action_id(move)
        if aid in protected_ids:
            continue
        obj = (float(move.score), equity(view.board, view.rack, move, lexicon_name=view.lexicon.name),
               -float(exposure_penalty(view.board, move.placements)))
        rows.append((move, aid, obj))

    remaining = rows
    ordered = []
    while remaining and len(ordered) < 4:
        front = [row for row in remaining if not any(
            other is not row and _dominates(other[2], row[2]) for other in remaining
        )]
        # Crowding distance is computed independently within each Pareto front.
        distances = {row[1]: 0.0 for row in front}
        for axis in range(3):
            ranked = sorted(front, key=lambda r: (r[2][axis], r[1]))
            if len(ranked) <= 2:
                for row in ranked:
                    distances[row[1]] = math.inf
                continue
            low, high = ranked[0][2][axis], ranked[-1][2][axis]
            distances[ranked[0][1]] = distances[ranked[-1][1]] = math.inf
            span = high - low
            if span:
                for i in range(1, len(ranked) - 1):
                    row = ranked[i]
                    if not math.isinf(distances[row[1]]):
                        distances[row[1]] += (ranked[i + 1][2][axis] - ranked[i - 1][2][axis]) / span
        front.sort(key=lambda r: (distances[r[1]], r[2][1], r[2][0], tie_key(r[0])), reverse=True)
        ordered.extend(front)
        selected_ids = {r[1] for r in front}
        remaining = [r for r in remaining if r[1] not in selected_ids]
    fringe = [r[0] for r in ordered[:4]]
    if len(fringe) < 4:
        fringe_ids = {_action_id(m) for m in fringe}
        fringe.extend(m for m in control if _action_id(m) not in protected_ids
                      and _action_id(m) not in fringe_ids and len(fringe) < 4)
    selected = { _action_id(m): m for m in protected + fringe }
    return sorted(selected.values(), key=lambda m: _equity_key(view, m), reverse=True)[:12]


def _tile(token: str) -> Tile:
    return Tile(token.upper() if token.islower() else token, token.islower() or token == "?")


def _view_from_state(state, lex):
    board = Board()
    for r, line in enumerate(state["board"]):
        for c, token in enumerate(line):
            if token is not None:
                board.grid[r][c] = _tile(token)
    board.sync_placed_count()
    rack = tuple(_tile(t) for t in state["rack"])
    unseen = Counter(state["unseen"])
    from scrabble_engine.game import PublicView
    return PublicView(board, rack, unseen, state["opponent_rack_size"], state["bag_count"],
                      tuple(state["scores"]), state["player"], lex,
                      state["endgame_mode"], state["consecutive_zeros"])


def _public_state(game: Game, seed: int, ply: int, legal: list[Move]) -> dict:
    view = game.public_view()
    return {
        "game_id": f"local-{seed}", "seed": seed, "ply": ply,
        "board": [[None if t is None else t.token() for t in row] for row in view.board.grid],
        "rack": [t.token() for t in view.rack],
        "unseen": dict(sorted(view.unseen.items())),
        "opponent_rack_size": view.opponent_rack_size, "bag_count": view.bag_count,
        "scores": list(view.scores), "player": view.player,
        "endgame_mode": view.endgame_mode, "consecutive_zeros": view.consecutive_zeros,
        "legal_action_ids": sorted(_action_id(m) for m in legal),
        "legal_count": len(legal),
    }


def collect():
    lex = get_cached_lexicon(str(default_lexicon_path()))
    states = []
    for seed in SEEDS:
        game = Game.new(lex, seed=seed)
        rng = random.Random(seed ^ 0x643A11)
        for ply in range(120):
            if game.over:
                break
            view = game.public_view()
            plays = native_list_plays(view.board, view.rack, lex)
            if (ply >= 8 and len(game.bag) >= 10 and len(view.rack) == 7 and len(plays) >= 40):
                states.append(_public_state(game, seed, ply, plays))
                break
            if plays:
                ranked = sorted(plays, key=lambda m: _equity_key(view, m), reverse=True)
                game.apply(ranked[rng.randrange(min(8, len(ranked)))])
            else:
                # Frozen no-play rule: exchange every rack tile when possible, otherwise pass.
                from scrabble_engine.moves import generate_exchanges, pass_move
                exchanges = generate_exchanges(view.rack, view.bag_count)
                if exchanges:
                    game.apply(exchanges[0])
                else:
                    game.apply(pass_move())
        if len(states) >= 24 and len(states) == sum(1 for s in states if s["seed"] in SEEDS):
            pass
    data = {"experiment_id": "M-643", "stage": "PUBLIC_ONLY_COHORT", "lexicon": {"name": lex.name, "path": lex.path},
            "generator": "uniform among top 8 by static equity; first eligible at/after ply 8",
            "seeds": SEEDS, "states": states, "selected_games": len(states),
            "selected_game_ids": [s["game_id"] for s in states],
            "hidden_information_excluded": True, "oracle_values_generated": False}
    COHORT.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"states": len(states), "games": len({s['game_id'] for s in states}), "path": str(COHORT)}))
    if len(states) < 24:
        print("STOP: preregistered minimum cohort not reached; no oracle values generated.")


def freeze():
    if not COHORT.exists():
        raise SystemExit("collect public cohort first")
    cohort = json.loads(COHORT.read_text(encoding="utf-8"))
    if len(cohort["states"]) < 24 or len(set(s["game_id"] for s in cohort["states"])) < 24:
        raise SystemExit("cohort infeasible under frozen minimum; refusing to freeze oracle")
    files = [Path(__file__), ROOT / "mitsake/scrabble_engine/agents.py", ROOT / "mitsake/scrabble_engine/evaluate.py",
             ROOT / "mitsake/scrabble_engine/native_bridge.py", ROOT / "mitsake/scrabble_engine/moves.py",
             ROOT / "mitsake/scrabble_engine/rules.py", ROOT / "mitsake/scrabble_engine/board.py"]
    hashes = {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in files}
    result = {"experiment_id": "M-643", "status": "FROZEN_PRE_ORACLE", "cohort_sha256": hashlib.sha256(COHORT.read_bytes()).hexdigest(),
              "source_sha256": hashes, "world_seed_root": WORLD_SEED_ROOT, "worlds_per_state": 8,
              "bootstrap_seed": BOOTSTRAP_SEED, "hard_runtime_seconds": MAX_SECONDS,
              "oracle": "root score - maximum static equity of complete opponent legal reply set",
              "labels_oracle_values_opened": False}
    FREEZE.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": result["status"], "path": str(FREEZE)}))


def _sample_rack(unseen: Counter, n: int, rng: random.Random) -> list[Tile]:
    tokens = [token for token, count in sorted(unseen.items()) for _ in range(count)]
    if len(tokens) < n:
        raise ValueError("unseen multiset too small for opponent rack")
    chosen = rng.sample(tokens, n)
    return [_tile(t) for t in chosen]


def _apply_action(board: Board, action: Move) -> Board:
    result = board.copy()
    for p in action.placements:
        result.place(p.row, p.col, Tile(p.letter, p.is_blank))
    return result


def run_oracle():
    freeze = json.loads(FREEZE.read_text(encoding="utf-8"))
    if freeze["status"] != "FROZEN_PRE_ORACLE" or hashlib.sha256(COHORT.read_bytes()).hexdigest() != freeze["cohort_sha256"]:
        raise SystemExit("freeze/cohort mismatch")
    cohort = json.loads(COHORT.read_text(encoding="utf-8"))
    lex = get_cached_lexicon(cohort["lexicon"]["path"])
    start = time.monotonic()
    records = []
    for idx, state in enumerate(cohort["states"]):
        if time.monotonic() - start > MAX_SECONDS:
            raise TimeoutError("M643 hard 1800 second cap reached; preserving partial outcomes")
        view = _view_from_state(state, lex)
        plays = native_list_plays(view.board, view.rack, lex)
        legal = {_action_id(m): m for m in plays}
        if sorted(legal) != state["legal_action_ids"]:
            raise RuntimeError(f"legal action identity mismatch {state['game_id']}")
        control = _baseline(plays, view)
        treatment = _pareto_fringe(plays, view, control)
        if len(treatment) > 12 or len({_action_id(m) for m in treatment}) != len(treatment):
            raise RuntimeError("treatment size/uniqueness invariant")
        core = sorted(control, key=lambda m: _equity_key(view, m), reverse=True)[:8]
        if not {_action_id(m) for m in core}.issubset({_action_id(m) for m in treatment}):
            raise RuntimeError("protected core absent")
        worlds_rng = random.Random(WORLD_SEED_ROOT + int(state["seed"]) * 131 + int(state["ply"]))
        worlds = [_sample_rack(view.unseen, view.opponent_rack_size, worlds_rng) for _ in range(8)]
        world_ids = [hashlib.sha256("".join(sorted(t.token() for t in rack)).encode()).hexdigest()[:16] for rack in worlds]
        action_values = {}
        for aid, action in legal.items():
            after = _apply_action(view.board, action)
            utilities = []
            for rack in worlds:
                replies = native_list_plays(after, rack, lex)
                max_reply = max((equity(after, rack, reply, lexicon_name=lex.name) for reply in replies), default=0.0)
                utilities.append(float(action.score) - max_reply)
            action_values[aid] = sum(utilities) / len(utilities)
        best_id = max(action_values, key=lambda aid: (action_values[aid], aid))
        def chosen(arm):
            aid = max((_action_id(m) for m in arm), key=lambda x: (action_values[x], x))
            return aid, action_values[aid], action_values[best_id] - action_values[aid]
        c_id, c_val, c_regret = chosen(control)
        t_id, t_val, t_regret = chosen(treatment)
        records.append({"game_id": state["game_id"], "seed": state["seed"], "ply": state["ply"],
                        "action_values": action_values, "reference_action_id": best_id,
                        "control_action_ids": [_action_id(m) for m in control],
                        "treatment_action_ids": [_action_id(m) for m in treatment],
                        "control_choice": c_id, "control_value": c_val, "control_regret": c_regret,
                        "treatment_choice": t_id, "treatment_value": t_val, "treatment_regret": t_regret,
                        "treatment_minus_control_regret": t_regret - c_regret,
                        "common_world_ids": world_ids, "legal_action_count": len(plays)})
        OUTCOMES.write_text(json.dumps({"experiment_id": "M-643", "status": "PARTIAL_OR_COMPLETE",
                                        "cohort_sha256": freeze["cohort_sha256"], "records": records,
                                        "elapsed_seconds": time.monotonic() - start}, indent=2) + "\n", encoding="utf-8")
        print(f"state {idx+1}/{len(cohort['states'])}: {state['game_id']} legal={len(plays)} elapsed={time.monotonic()-start:.1f}s")
    data = json.loads(OUTCOMES.read_text(encoding="utf-8"))
    data["status"] = "COMPLETE"
    OUTCOMES.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def analyze():
    data = json.loads(OUTCOMES.read_text(encoding="utf-8"))
    if data["status"] != "COMPLETE":
        raise SystemExit("only complete frozen outcomes can be analyzed")
    diffs = [float(r["treatment_minus_control_regret"]) for r in data["records"]]
    mean = sum(diffs) / len(diffs)
    rng = random.Random(BOOTSTRAP_SEED)
    boots = []
    for _ in range(20000):
        boots.append(sum(diffs[rng.randrange(len(diffs))] for _ in diffs) / len(diffs))
    boots.sort()
    result = {"experiment_id": "M-643", "status": "ANALYZED_DIAGNOSTIC_ONLY", "states": len(diffs),
              "mean_treatment_minus_control_regret": mean,
              "bootstrap_95_ci": [boots[int(.025 * len(boots))], boots[min(len(boots)-1, int(.975 * len(boots)))]],
              "bootstrap_replicates": len(boots), "bootstrap_seed": BOOTSTRAP_SEED,
              "max_treatment_regret_disadvantage": max(diffs),
              "mean_control_regret": sum(r["control_regret"] for r in data["records"]) / len(diffs),
              "mean_treatment_regret": sum(r["treatment_regret"] for r in data["records"]) / len(diffs),
              "mechanism_pass": mean <= -1 and boots[min(len(boots)-1, int(.975 * len(boots)))] < 0,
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
