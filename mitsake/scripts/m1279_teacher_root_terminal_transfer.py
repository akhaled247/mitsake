from __future__ import annotations

import hashlib
import json
import itertools
import random
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))
sys.path.insert(0, str(ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"))

import m1277_macondo_model_root_transfer as teacher
from scrabble_engine.agents import SearchAgent
from scrabble_engine.endgame import _utility
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.native_bridge import _ensure_trie
from scrabble_engine.moves import Move, generate_exchanges, generate_plays, notation, pass_move
from scrabble_engine.native_bridge import native_best_play
from scrabble_engine.tiles import Tile

EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
TEACHER_RESULT = EXP / "M1277_macondo_model_root_transfer.json"
PREREG = EXP / "M1279_teacher_root_terminal_transfer_preregistration.md"
OUTPUT = EXP / "M1279_teacher_root_terminal_transfer.json"
PROGRESS = EXP / "M1279_teacher_root_terminal_transfer_progress.jsonl"
PREFLIGHT = EXP / "M1279_teacher_root_terminal_transfer_preflight.json"
SEED = 127909073
PREFLIGHT_SEED_BASE = 127909041
WORLDS = 32
BOOTSTRAPS = 20_000
POLICIES = ("max_score", "depth1_search")


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def bootstrap(rows: list[dict], policy: str, seed: int) -> dict:
    deltas, spreads = [], []
    for row in rows:
        cells = row["games"][policy]
        by_world = {}
        for game in cells:
            by_world.setdefault(int(game["world_index"]), {})[game["root_candidate"]] = game
        paired = []
        spread = []
        for world in range(WORLDS):
            equity = by_world[world]["equity"]
            model = by_world[world]["model"]
            paired.append(float(model["match_points"]) - float(equity["match_points"]))
            spread.append(int(model["spread_actor_minus_opponent"]) - int(equity["spread_actor_minus_opponent"]))
        deltas.append(paired)
        spreads.append(spread)
    rng = random.Random(seed)
    boot_mp, boot_spread = [], []
    for _ in range(BOOTSTRAPS):
        clusters = [rng.randrange(len(rows)) for _ in rows]
        cluster_means, cluster_spreads = [], []
        for cluster in clusters:
            worlds = [rng.randrange(WORLDS) for _ in range(WORLDS)]
            cluster_means.append(statistics.fmean(deltas[cluster][w] for w in worlds))
            cluster_spreads.append(statistics.fmean(spreads[cluster][w] for w in worlds))
        boot_mp.append(statistics.fmean(cluster_means))
        boot_spread.append(statistics.fmean(cluster_spreads))
    boot_mp.sort()
    boot_spread.sort()
    return {
        "mean_model_minus_equity_match_points": statistics.mean(statistics.mean(x) for x in deltas),
        "hierarchical_cluster_world_bootstrap_95_ci": [boot_mp[int(.025 * (BOOTSTRAPS - 1))], boot_mp[int(.975 * (BOOTSTRAPS - 1))]],
        "mean_model_minus_equity_spread": statistics.mean(statistics.mean(x) for x in spreads),
        "spread_hierarchical_bootstrap_95_ci": [boot_spread[int(.025 * (BOOTSTRAPS - 1))], boot_spread[int(.975 * (BOOTSTRAPS - 1))]],
        "worlds": WORLDS,
    }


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
    game.racks[1] = [tile(token) for token in tokens[:view.opponent_rack_size]]
    game.bag = [tile(token) for token in reversed(tokens[view.opponent_rack_size:])]
    game.assert_tile_invariant()
    return game


def tile(token: str) -> Tile:
    return Tile("?", True) if token == "?" else Tile(token.upper(), token.islower())


def physical_assignment(unseen, rack_size: int, seed: int):
    tokens = [token for token, count in sorted(unseen.items()) for _ in range(int(count))]
    if not 0 <= rack_size <= len(tokens):
        raise ValueError("invalid hidden rack size")
    random.Random(seed).shuffle(tokens)
    return tuple(tokens[:rack_size]), tuple(tokens[rack_size:])


def search_seed(world_id: str, policy: str, player: int) -> int:
    payload = f"M1279:continuation:{world_id}:{policy}:{player}".encode()
    return int.from_bytes(hashlib.sha256(payload).digest()[:8], "big")


def world_assignment_seed(cluster: int, bag_count: int, world_index: int) -> int:
    if not 0 <= cluster < (1 << 16) or not 0 <= bag_count < (1 << 8) or not 0 <= world_index < (1 << 8):
        raise ValueError("M1279 world seed field is out of range")
    return (SEED << 32) | (cluster << 16) | (bag_count << 8) | world_index


def play_full_game(template: Game, hidden_rack: tuple[str, ...], bag_order: tuple[str, ...],
                   root: Move, policy: str, world_id: str) -> dict:
    game = Game.from_dict(template.to_dict(), template.lexicon)
    game.racks[1] = [tile(token) for token in hidden_rack]
    game.bag = [tile(token) for token in reversed(bag_order)]
    game.rng = random.Random(search_seed(world_id, policy, 9))
    game.assert_tile_invariant()
    trace = []
    decision_wall = [0.0, 0.0]
    root_started = time.perf_counter()
    root_notation = notation(game.board, root)
    game.apply(root)
    trace.append({"player": 0, "action": root_notation, "score": int(root.score), "root": True})
    searches = {}
    if policy == "depth1_search":
        for player in (0, 1):
            searches[player] = SearchAgent(
                seed=search_seed(world_id, policy, player), candidates=6, trials=12,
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
        before = game.scores[player]
        action_notation = notation(game.board, move)
        game.apply(move)
        trace.append({"player": player, "action": action_notation,
                      "score": int(game.scores[player] - before), "root": False})
        turn_count += 1
    if not game.over:
        raise RuntimeError("full-game continuation exceeded 120-turn terminal limit")
    game.assert_tile_invariant()
    spread = int(_utility(game, 0))
    outcome = "W" if spread > 0 else "D" if spread == 0 else "L"
    return {
        "policy": policy, "terminal": True, "end_reason": game.end_reason,
        "turns_after_root": turn_count, "spread_actor_minus_opponent": spread,
        "outcome": outcome,
        "match_points": 1.0 if outcome == "W" else 0.5 if outcome == "D" else 0.0,
        "charged_wall_ms_by_seat": decision_wall,
        "simulation_wall_ms": (time.perf_counter() - root_started) * 1000.0,
        "public_action_trace": trace,
    }


def main() -> int:
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--preflight", action="store_true")
    args = parser.parse_args()
    if args.preflight and PREFLIGHT.exists():
        raise SystemExit("M1279 preflight already exists")
    if not args.preflight and (OUTPUT.exists() or PROGRESS.exists()):
        raise SystemExit("M1279 is one-shot; output/progress already exists")
    if not args.preflight and not PREFLIGHT.exists():
        raise SystemExit("M1279 requires the separate completed preflight first")
    if not PREREG.is_file() or not TEACHER_RESULT.is_file():
        raise SystemExit("M1279 preregistration or frozen M1277 result is missing")
    teacher_result = json.loads(TEACHER_RESULT.read_text(encoding="utf-8-sig"))
    if teacher_result.get("status") != "CLOSED_SCREEN" or len(teacher_result.get("rows", [])) != 8:
        raise SystemExit("M1277 frozen result contract mismatch")
    selected, trace_hashes = teacher.select_positions()
    if [int(p["cluster"]) for p in selected] != [int(r["cluster"]) for r in teacher_result["rows"]]:
        raise RuntimeError("M1277 view routing no longer matches frozen result")
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    _ensure_trie(lexicon)
    if args.preflight:
        pos, frozen = selected[0], teacher_result["rows"][0]
        view = teacher.codec.parse_view(pos["view_raw"], lexicon)
        root_keys = [json.loads(key)[1] for key in frozen["candidate_root_ids"]]
        legal = generate_plays(view.board, view.rack, view.lexicon)
        legal_map = {teacher.move_key(move): move for move in legal}
        roots = [legal_map[key] for key in frozen["candidate_root_ids"]]
        template = root_game(view)
        assignment_seed = PREFLIGHT_SEED_BASE ^ 0x7F000001
        hidden_rack, bag_order = physical_assignment(view.unseen, view.opponent_rack_size, assignment_seed)
        world_id = hashlib.sha256(f"M1279:preflight:{assignment_seed}".encode()).hexdigest()[:24]
        cells = {}
        for policy, label, root_index in itertools.product(POLICIES, ("equity", "model"), (0,)):
            if label == "equity":
                root_index = int(frozen["equity_choice_index"])
            else:
                root_index = int(frozen["model_choice_index"])
            cells[f"{policy}:{label}"] = play_full_game(
                template, hidden_rack, bag_order, roots[root_index], policy, world_id)
        replay = play_full_game(
            template, hidden_rack, bag_order, roots[int(frozen["model_choice_index"])],
            "max_score", world_id)
        first = cells["max_score:model"]
        deterministic = (first["outcome"], first["spread_actor_minus_opponent"],
                         first["public_action_trace"]) == (
                             replay["outcome"], replay["spread_actor_minus_opponent"],
                             replay["public_action_trace"])
        if not deterministic or any(not game["terminal"] for game in cells.values()):
            raise RuntimeError(
                "M1279 full-game preflight failed: "
                f"replay_equal={deterministic}; terminal={[g['terminal'] for g in cells.values()]}"
            )
        payload = {
            "experiment": "M1279", "status": "PREFLIGHT_PASS",
            "excluded_from_registered_worlds": True,
            "cluster": int(pos["cluster"]), "world_id": world_id,
            "root_pool_width": len(roots), "same_world_search_replay_equal": deterministic,
            "all_cells_terminal": True,
            "cells": {key: {"outcome": value["outcome"],
                            "spread_actor_minus_opponent": value["spread_actor_minus_opponent"],
                            "simulation_wall_ms": value["simulation_wall_ms"]}
                      for key, value in cells.items()},
        }
        with PREFLIGHT.open("x", encoding="utf-8", newline="\n") as stream:
            json.dump(payload, stream, indent=2)
            stream.write("\n")
        print(json.dumps({"status": payload["status"], "cells": len(cells),
                          "replay_equal": deterministic}, indent=2), flush=True)
        return 0
    rows = []
    result_rows = teacher_result["rows"]
    for index, (pos, frozen) in enumerate(zip(selected, result_rows, strict=True)):
        view = teacher.codec.parse_view(pos["view_raw"], lexicon)
        root_keys = [json.loads(key)[1] for key in frozen["candidate_root_ids"]]
        if len(root_keys) != 6:
            raise RuntimeError("M1279 root pool width changed")
        legal = generate_plays(view.board, view.rack, view.lexicon)
        legal_map = {teacher.move_key(move): move for move in legal}
        roots = [legal_map[key] for key in frozen["candidate_root_ids"]]
        if [teacher.move_key(move) for move in roots] != frozen["candidate_root_ids"]:
            raise RuntimeError("M1279 root identities do not round-trip")
        eq_index = int(frozen["equity_choice_index"])
        model_index = int(frozen["model_choice_index"])
        template = root_game(view)
        local_games = {policy: [] for policy in POLICIES}
        for world_index in range(WORLDS):
            assignment_seed = world_assignment_seed(int(pos["cluster"]), int(pos["bag_count"]), world_index)
            hidden_rack, bag_order = physical_assignment(view.unseen, view.opponent_rack_size, assignment_seed)
            world_id = hashlib.sha256(f"M1279:{assignment_seed}".encode()).hexdigest()[:24]
            for policy in POLICIES:
                root_order = ["equity", "model"]
                random.Random(int.from_bytes(hashlib.sha256(
                    f"M1279-order:{world_id}:{policy}".encode()).digest()[:8], "big")).shuffle(root_order)
                for label in root_order:
                    root_index = eq_index if label == "equity" else model_index
                    started = time.perf_counter()
                    game = play_full_game(template, hidden_rack, bag_order, roots[root_index], policy, world_id)
                    elapsed = (time.perf_counter() - started) * 1000.0
                    model_root_ms = float(frozen["model_decision_compute_ms"]) if label == "model" else 0.0
                    game["charged_wall_ms_by_seat"][0] += model_root_ms
                    game.update({
                        "view_index": index, "cluster": int(pos["cluster"]), "bag_count": int(pos["bag_count"]),
                        "world_index": world_index, "world_id": world_id, "assignment_seed": assignment_seed,
                        "policy": policy, "root_candidate": label, "root_index": root_index,
                        "root_action": notation(view.board, roots[root_index]),
                        "model_root_feature_inference_ms_charged": model_root_ms,
                        "full_simulation_wall_ms": elapsed,
                    })
                    local_games[policy].append(game)
                    with PROGRESS.open("a", encoding="utf-8", newline="\n") as stream:
                        stream.write(json.dumps(game, separators=(",", ":")) + "\n")
                        stream.flush()
                        import os
                        os.fsync(stream.fileno())
                    print(f"view={index+1}/8 world={world_index+1}/32 policy={policy} root={label} "
                          f"outcome={game['outcome']} spread={game['spread_actor_minus_opponent']} "
                          f"wall_ms={elapsed:.1f}", flush=True)
        rows.append({
            "cluster": int(pos["cluster"]), "phase": frozen["phase"], "bag_count": int(pos["bag_count"]),
            "root_indices": {"equity": eq_index, "model": model_index},
            "root_actions": {"equity": notation(view.board, roots[eq_index]), "model": notation(view.board, roots[model_index])},
            "model_root_changed": model_index != eq_index,
            "games": local_games,
        })
    primary = bootstrap(rows, "depth1_search", SEED ^ 0x1111)
    secondary = bootstrap(rows, "max_score", SEED ^ 0x2222)
    all_games = [g for row in rows for policy in POLICIES for g in row["games"][policy]]
    result = {
        "experiment": "M1279", "status": "COMPLETE", "seed_namespace": SEED,
        "worlds_per_cluster": WORLDS, "positions": len(rows), "policies": list(POLICIES),
        "continuation": "M1106 depth1_search (6x12, 200ms/decision) and max_score",
        "public_trace_hashes": trace_hashes,
        "metrics": {
            "primary_depth1_search": primary,
            "secondary_max_score": secondary,
            "model_root_change_rate": statistics.mean(float(r["model_root_changed"]) for r in rows),
            "all_games_terminal": all(g["terminal"] for g in all_games),
            "legal_root_count": 6,
            "mean_model_arm_game_total_thinking_ms": statistics.mean(sum(g["charged_wall_ms_by_seat"]) for g in all_games if g["root_candidate"] == "model"),
            "mean_equity_arm_game_total_thinking_ms": statistics.mean(sum(g["charged_wall_ms_by_seat"]) for g in all_games if g["root_candidate"] == "equity"),
            "model_root_compute_mean_ms": statistics.mean(float(r["model_decision_compute_ms"]) for r in result_rows),
            "registered_primary_gate_pass": primary["mean_model_minus_equity_match_points"] > 0
                and primary["hierarchical_cluster_world_bootstrap_95_ci"][0] > 0
                and all(g["terminal"] for g in all_games),
        },
        "integrity": {"m1126_terminal_outcomes_read": False, "m1253_outcomes_read": False,
                      "preflight_world_excluded": True, "progress_path": str(PROGRESS.relative_to(ROOT)),
                      "runner_sha256": digest(Path(__file__))},
        "limitations": ["Eight source clusters and 32 worlds/cluster; local policy-dependent development evidence only.",
                        "Fixed-root computation is charged using M1277 feature+inference time; common root-pool enumeration is excluded.",
                        "No strength or champion inference."],
        "rows": rows,
    }
    with OUTPUT.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(result, stream, indent=2, allow_nan=False)
        stream.write("\n")
    print(json.dumps({"output": str(OUTPUT), "metrics": result["metrics"]}, indent=2), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
