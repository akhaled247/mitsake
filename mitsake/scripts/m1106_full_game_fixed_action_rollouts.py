"""Paired full-game continuations for M1106 fixed public root actions."""
from __future__ import annotations

import argparse
import hashlib
import itertools
import json
import random
import statistics
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
FROZEN = EXP / "M1106_frozen_fullgame_actions.json"
PREREG = EXP / "M1106_full_game_fixed_action_preregistration.md"
PROGRESS = EXP / "M1106_full_game_rollout_progress.jsonl"
RESULTS = EXP / "M1106_full_game_rollout_results.json"
PREFLIGHT = EXP / "M1106_full_game_rollout_preflight_v2.json"
MASTER_SEED = 1106001
WORLD_COUNT = 8
POLICIES = ("max_score", "depth1_search")
ROOTS = ("equity", "max_score")

sys.path.insert(0, str(ROOT))
from scrabble_engine.agents import SearchAgent
from scrabble_engine.endgame import _utility
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.m683_rollout import _tile, physical_assignment
from scrabble_engine.m692_public_data import deserialize_view
from scrabble_engine.moves import Move, generate_exchanges, generate_plays, notation, pass_move
from scrabble_engine.native_bridge import native_best_play
from scrabble_engine.native_bridge import native_rank_search_candidates


def public_view(row: dict, lexicon):
    raw = dict(row["view"])
    if row["source"] == "M1099_SIMMING":
        player = int(raw["player"])
        scores = raw["scores"]
        raw["scores"] = [scores[player], scores[1 - player]]
    data = {
        "board": [[None if cell == "." or cell is None else cell for cell in line]
                  for line in raw["board"]],
        "rack": list(raw["rack"]), "unseen": raw["unseen"],
        "opponent_rack_size": int(raw["opponent_rack_size"]),
        "bag_count": int(raw["bag_count"]),
        "scores": [int(raw["scores"][0]), int(raw["scores"][1])],
        "player": 0, "endgame_mode": "wespa_double",
        "consecutive_zeros": int(raw["consecutive_zeros"]),
    }
    return deserialize_view(data, lexicon)


def root_game(view) -> Game:
    game = Game(view.lexicon, seed=0, endgame_mode=view.endgame_mode)
    game.board = view.board.copy()
    game.turn = 0
    game.scores = [int(view.scores[0]), int(view.scores[1])]
    game.consecutive_zeros = int(view.consecutive_zeros)
    game.over = False
    game.end_reason = None
    game.adjustment = None
    game.history = []
    tokens = [token for token, count in sorted(view.unseen.items()) for _ in range(int(count))]
    if len(tokens) != int(view.bag_count) + int(view.opponent_rack_size):
        raise RuntimeError("public unseen multiset does not match bag and opponent rack sizes")
    game.racks[0] = list(view.rack)
    game.racks[1] = [_tile(token) for token in tokens[:view.opponent_rack_size]]
    game.bag = [_tile(token) for token in reversed(tokens[view.opponent_rack_size:])]
    game.assert_tile_invariant()
    return game


def move_from_key(view, key: list[list]) -> Move:
    target = tuple(sorted((int(r), int(c), str(letter), bool(blank)) for r, c, letter, blank in key))
    legal = generate_plays(view.board, view.rack, view.lexicon)
    for move in legal:
        if move.placement_key() == target:
            return move
    raise RuntimeError("frozen root action is not legal in the public view")


def _search_seed(world_id: str, policy: str, player: int) -> int:
    payload = f"M1106:continuation:{world_id}:{policy}:{player}".encode()
    return int.from_bytes(hashlib.sha256(payload).digest()[:8], "big")


def play_full_game(template: Game, hidden_rack: tuple[str, ...], bag_order: tuple[str, ...],
                   root: Move, policy: str, world_id: str) -> dict:
    game = Game.from_dict(template.to_dict(), template.lexicon)
    game.racks[1] = [_tile(token) for token in hidden_rack]
    game.bag = [_tile(token) for token in reversed(bag_order)]
    game.rng = random.Random(_search_seed(world_id, policy, 9))
    game.assert_tile_invariant()
    trace = []
    decision_wall = [0.0, 0.0]
    decision_count = [0, 0]
    root_started = time.perf_counter()
    root_notation = notation(game.board, root)
    game.apply(root)
    trace.append({"player": 0, "action": root_notation, "score": int(root.score), "root": True})
    searches = {}
    if policy == "depth1_search":
        for player in (0, 1):
            searches[player] = SearchAgent(
                seed=_search_seed(world_id, policy, player), candidates=6, trials=12,
                rollout_depth=1, exact_endgame=True, exact_endgame_tile_threshold=6,
                total_decision_deadline_ms=200.0, search_decision_deadline_reserve_ms=25.0,
                candidate_pool="equity", reject_score_sacrifice_override=True,
            )
    turn_count = 0
    while not game.over and turn_count < 120:
        player = game.turn
        view = game.public_view(player)
        started = time.perf_counter()
        if policy == "max_score":
            result = native_best_play(game.board, game.racks[player], game.lexicon)
            move = result.best
            if move is None:
                exchanges = generate_exchanges(view.rack, view.bag_count)
                move = exchanges[0] if exchanges else pass_move()
        elif policy == "depth1_search":
            move = searches[player].choose(view)
        else:
            raise ValueError(policy)
        decision_wall[player] += (time.perf_counter() - started) * 1000.0
        decision_count[player] += 1
        before = game.scores[player]
        action_notation = notation(game.board, move)
        game.apply(move)
        trace.append({"player": player, "action": action_notation,
                      "score": int(game.scores[player] - before), "root": False})
        turn_count += 1
    if not game.over:
        raise RuntimeError("full-game continuation exceeded the frozen 120-turn terminal limit")
    game.assert_tile_invariant()
    spread = int(_utility(game, 0))
    outcome = "W" if spread > 0 else "D" if spread == 0 else "L"
    return {
        "policy": policy,
        "terminal": True, "end_reason": game.end_reason, "turns_after_root": turn_count,
        "spread_actor_minus_opponent": spread, "outcome": outcome,
        "match_points": 1.0 if outcome == "W" else 0.5 if outcome == "D" else 0.0,
        "charged_wall_ms_by_seat": decision_wall, "decisions_by_seat": decision_count,
        "simulation_wall_ms": (time.perf_counter() - root_started) * 1000.0,
        "public_action_trace": trace,
    }


def _wdl(outcome: str) -> float:
    return 1.0 if outcome == "W" else 0.5 if outcome == "D" else 0.0


def _paired_summary(games: list[dict]) -> dict:
    rows = {(g["world_index"], g["policy"], g["root_candidate"]): g for g in games}
    result = {}
    rng = random.Random(1106002)
    for policy in POLICIES:
        paired = []
        spread_delta = []
        favorable = 0
        for world in range(WORLD_COUNT):
            equity = rows[(world, policy, "equity")]
            score = rows[(world, policy, "max_score")]
            delta = _wdl(score["outcome"]) - _wdl(equity["outcome"])
            paired.append(delta)
            spread_delta.append(score["spread_actor_minus_opponent"] - equity["spread_actor_minus_opponent"])
            favorable += int(delta > 0)
        boot = []
        for _ in range(10000):
            sample = [paired[rng.randrange(len(paired))] for _ in paired]
            boot.append(statistics.fmean(sample))
        result[policy] = {
            "worlds": len(paired), "score_root_minus_equity_root_wdl_points": statistics.fmean(paired),
            "paired_world_bootstrap_95_ci": [float(x) for x in np.quantile(boot, [0.025, 0.975])],
            "score_root_favorable_worlds": favorable,
            "score_root_minus_equity_root_mean_spread": statistics.fmean(spread_delta),
            "paired_spread_bootstrap_95_ci": [float(x) for x in np.quantile(
                [statistics.fmean([spread_delta[rng.randrange(len(spread_delta))] for _ in spread_delta])
                 for _ in range(10000)], [0.025, 0.975])],
        }
    return result


def run(preflight: bool = False) -> dict:
    frozen_bytes = FROZEN.read_bytes()
    frozen = json.loads(frozen_bytes)
    lexicon = get_cached_lexicon(default_lexicon_path())
    rows = frozen["selected"]
    if len(rows) != 4:
        raise RuntimeError("M1106 must contain exactly four frozen views")
    games = []
    target_worlds = 1 if preflight else WORLD_COUNT
    out_path = PREFLIGHT if preflight else RESULTS
    progress_path = None if preflight else PROGRESS
    if out_path.exists() or (progress_path is not None and progress_path.exists()):
        raise RuntimeError("M1106 is one-shot; output already exists")

    def run_one(row, view_index, world_index, policy, root_candidate):
        view = public_view(row, lexicon)
        template = root_game(view)
        legal = generate_plays(view.board, view.rack, view.lexicon)
        if not legal:
            raise RuntimeError("selected competitive view has no legal plays")
        action_key = row["equity_key"] if root_candidate == "equity" else row["score_key"]
        root = move_from_key(view, action_key)
        assignment_seed = int.from_bytes(hashlib.sha256(
            f"M1106:world:{row['source']}:{row['seed']}:{row['game_index']}:{row['own_index']}:{world_index}:{MASTER_SEED}".encode()
        ).digest()[:8], "big")
        hidden_rack, bag_order = physical_assignment(view.unseen, view.opponent_rack_size, assignment_seed)
        world_id = hashlib.sha256(f"{assignment_seed}:M1106".encode()).hexdigest()[:20]
        result = play_full_game(template, hidden_rack, bag_order, root, policy, world_id)
        result.update({
            "view_index": view_index, "source": row["source"], "source_outcome_stratum": row["result"],
            "source_cluster": row["seed"], "source_game_index": row["game_index"],
            "own_decision_index": row["own_index"], "world_index": world_index,
            "world_pair_id": world_id, "root_candidate": root_candidate,
            "root_action": notation(view.board, root), "root_score": int(root.score),
            "root_legal": True,
        })
        return result

    if preflight:
        row = rows[0]
        # Exercise both candidate actions and both continuations on one paired
        # public world, then repeat a full search-policy game for determinism.
        cells = []
        for policy, candidate in itertools.product(POLICIES, ROOTS):
            cells.append(run_one(row, 0, 0, policy, candidate))
        replay = run_one(row, 0, 0, "depth1_search", "max_score")
        first = next(g for g in cells if g["policy"] == "depth1_search" and g["root_candidate"] == "max_score")
        deterministic = (first["outcome"], first["spread_actor_minus_opponent"], first["public_action_trace"]) == (
            replay["outcome"], replay["spread_actor_minus_opponent"], replay["public_action_trace"]
        )
        if not deterministic:
            raise RuntimeError("full-game public-world replay was not deterministic")
        payload = {
            "experiment": "M1106", "status": "PREFLIGHT_PASS", "frozen_sha256": hashlib.sha256(frozen_bytes).hexdigest(),
            "same_world_policy_replay_equal": deterministic, "world_id": first["world_pair_id"],
            "cells": cells, "replay_wall_ms": replay["simulation_wall_ms"],
        }
        out_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
        print(json.dumps({"status": payload["status"], "cells": len(cells),
                          "wall_ms": round(sum(g["simulation_wall_ms"] for g in cells) + replay["simulation_wall_ms"], 1),
                          "deterministic_search_replay": deterministic}), flush=True)
        return payload

    with progress_path.open("x", encoding="utf-8") as stream:
        for view_index, row in enumerate(rows):
            for world_index in range(WORLD_COUNT):
                order = list(itertools.product(POLICIES, ROOTS))
                random.Random(assignment_hash(row, world_index)).shuffle(order)
                world_records = []
                for policy, candidate in order:
                    item = run_one(row, view_index, world_index, policy, candidate)
                    games.append(item)
                    world_records.append(item)
                    stream.write(json.dumps(item, separators=(",", ":")) + "\n")
                    stream.flush()
                    import os
                    os.fsync(stream.fileno())
                    print(json.dumps({"view": view_index + 1, "of": len(rows), "world": world_index + 1,
                                      "policy": policy, "root": candidate, "outcome": item["outcome"],
                                      "spread": item["spread_actor_minus_opponent"],
                                      "wall_ms": round(item["simulation_wall_ms"], 1)}), flush=True)
        # Per-view and per-policy paired estimates; world index is the resampling unit.
        by_view = []
        for view_index, row in enumerate(rows):
            sample = [g for g in games if g["view_index"] == view_index]
            summary = {policy: _paired_summary(sample)[policy] for policy in POLICIES}
            by_view.append({"view_index": view_index, "source": row["source"],
                            "outcome_stratum": row["result"], "seed_cluster": row["seed"],
                            "candidate_actions": {"equity": row["equity_action"], "max_score": row["score_action"]},
                            "paired_policy_results": summary})
    summary = {
        "experiment": "M1106", "status": "COMPLETE_PAIRED_FULL_GAME_DIAGNOSTIC",
        "frozen_sha256": hashlib.sha256(frozen_bytes).hexdigest(),
        "preregistration_sha256": hashlib.sha256(PREREG.read_bytes()).hexdigest(),
        "worlds_per_view": WORLD_COUNT, "positions": by_view,
        "full_game_records": len(games), "no_game_seeds": True,
        "interpretation_limit": "Outcome-stratified archived positions and eight hidden worlds per view are exploratory; bootstrap intervals are discrete and do not establish strength against Quackle or SIMMING.",
    }
    out_path.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print("WROTE", out_path, flush=True)
    return summary


def assignment_hash(row: dict, world_index: int) -> str:
    value = f"M1106:world:{row['source']}:{row['seed']}:{row['game_index']}:{row['own_index']}:{world_index}:{MASTER_SEED}"
    return hashlib.sha256(value.encode()).hexdigest()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--preflight-only", action="store_true")
    args = parser.parse_args()
    run(preflight=args.preflight_only)
