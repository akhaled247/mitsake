"""M1378: lock static/depth1 actions, then test fresh paired terminal worlds."""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import random
import statistics
import sys
import time
from collections import Counter
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))
from scrabble_engine.agents import SearchAgent  # noqa: E402
from scrabble_engine.game import Game  # noqa: E402
from scrabble_engine.lexicon import Lexicon, default_lexicon_path  # noqa: E402
from scrabble_engine.m692_public_data import deserialize_view, serialize_view  # noqa: E402
from scrabble_engine.moves import generate_exchanges, pass_move  # noqa: E402
from scrabble_engine.native_bridge import native_rank_search_candidates  # noqa: E402
from scrabble_engine.tiles import Tile  # noqa: E402

EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
SOURCE = EXP / "M1350_main_control_turns.jsonl"
PREREG = EXP / "M1378_depth1_marginal_terminal_preregistration.md"
ACTION_FILE = EXP / "M1378_actions_locked.json"
RESULT_FILE = EXP / "M1378_terminal_results.json"
PROGRESS = EXP / "M1378_terminal_progress.jsonl"
CAP = 78.0
BOOTSTRAP_SEED = 137881001
LEXICON: Lexicon | None = None


def sha(data: object) -> str:
    return hashlib.sha256(json.dumps(data, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def move_key(move) -> str:
    return hashlib.sha256(repr(move.placement_key()).encode()).hexdigest()[:16]


def token_tile(token: str) -> Tile:
    return Tile("?", True) if token == "?" else Tile(token.upper(), token.islower())


def eligible_roots(path: Path) -> list[dict]:
    chosen: dict[int, dict] = {}
    with path.open(encoding="utf-8") as f:
        for line in f:
            row = json.loads(line)
            view = row.get("public_view_before")
            if row.get("event_type") != "completed_decision" or not view or view.get("player") != 0:
                continue
            source_seed = int(row["seed"])
            bag = int(view["bag_count"])
            lo, hi = (15, 30) if source_seed % 2 == 0 else (31, 60)
            if not lo <= bag <= hi or source_seed in chosen:
                continue
            chosen[source_seed] = {"source_seed": source_seed, "source_game_index": int(row["game_index"]),
                                   "bag_count": bag, "public_view": serialize_view(deserialize_view(view, LEXICON))}
    return [chosen[k] for k in sorted(chosen)]


def choose_actions(roots: list[dict]) -> list[dict]:
    out = []
    for index, root in enumerate(roots):
        view = deserialize_view(root["public_view"], LEXICON)
        support = native_rank_search_candidates(view, candidates=6, candidate_pool="equity")
        if not support:
            stat = generate_exchanges(view.rack, view.bag_count)
            static_move = stat[0] if stat else pass_move()
            support = [static_move]
        else:
            static_move = support[0]
        agent = SearchAgent(seed=int(root["source_seed"]) ^ 0x4D31333738, candidates=6, trials=4,
                            rollout_depth=1, exact_endgame=False, candidate_pool="equity", decision_trace=False)
        start = time.perf_counter_ns()
        rollout_move = agent.choose(view)
        elapsed = (time.perf_counter_ns() - start) / 1_000_000.0
        if not any(rollout_move == move for move in support):
            raise RuntimeError("depth1 choice escaped frozen top-6 static support")
        out.append({"index": index, "source_seed": root["source_seed"], "source_game_index": root["source_game_index"],
                    "bag_count": root["bag_count"], "public_view": root["public_view"],
                    "public_view_sha256": sha(root["public_view"]),
                    "support": [move_key(m) for m in support], "static_action": move_key(static_move),
                    "depth1_action": move_key(rollout_move), "action_changed": static_move != rollout_move,
                    "decision_ms": elapsed, "depth1_trials": int(agent.last_stats.simulations),
                    "move_objects": (static_move, rollout_move)})
    return out


def make_world(view, seed: int) -> Game:
    pool = [token for token, count in view.unseen.items() for _ in range(int(count))]
    rng = random.Random(seed)
    rng.shuffle(pool)
    cut = int(view.opponent_rack_size)
    game = Game(view.lexicon, seed=seed, endgame_mode=view.endgame_mode)
    game.board = view.board.copy()
    game.racks[view.player] = list(view.rack)
    game.racks[1 - view.player] = [token_tile(t) for t in pool[:cut]]
    game.bag = [token_tile(t) for t in pool[cut:]]
    game.scores = list(view.scores)
    game.turn = int(view.player)
    game.consecutive_zeros = int(view.consecutive_zeros)
    game.assert_tile_invariant()
    return game


def static_pick(game: Game) -> object:
    view = game.public_view()
    ranked = native_topk_static_equity(view.board, view.rack, view.lexicon, k=1)
    if ranked:
        return ranked[0][1]
    exchanges = generate_exchanges(view.rack, view.bag_count)
    return exchanges[0] if exchanges else pass_move()


def finish(game: Game, rng: random.Random) -> list[int]:
    ply = len(game.history)
    while not game.over and ply < 180:
        game.apply(static_pick(game))
        ply += 1
    if not game.over:
        raise RuntimeError("terminal continuation exceeded 180 plies")
    return [int(v) for v in game.scores]


def points(diff: int) -> float:
    return 1.0 if diff > 0 else (0.5 if diff == 0 else 0.0)


def boot_ci(values: list[float]) -> list[float] | None:
    if not values:
        return None
    rng = np.random.default_rng(BOOTSTRAP_SEED)
    n = len(values)
    draws = rng.choice(np.asarray(values, dtype=np.float64), size=(20000, n), replace=True).mean(axis=1)
    return [float(x) for x in np.percentile(draws, [2.5, 97.5])]


def run() -> None:
    global LEXICON
    if PREREG.exists() is False:
        raise FileNotFoundError(PREREG)
    if any(p.exists() for p in (ACTION_FILE, RESULT_FILE, PROGRESS)):
        raise FileExistsError("M1378 durable output already exists")
    lex_path = default_lexicon_path()
    LEXICON = Lexicon(lex_path.read_text(encoding="utf-8").splitlines(), name="NWL23", path=lex_path)
    roots = eligible_roots(SOURCE)
    if len(roots) < 2:
        raise RuntimeError(f"outcome-blind eligible source cohort too small: {len(roots)}")
    actions = choose_actions(roots)
    changed = sum(r["action_changed"] for r in actions)
    mean_ms = statistics.mean(r["decision_ms"] for r in actions)
    projected_total_s = 0.934 + 12.3 * mean_ms / 1000.0
    locked = {"experiment": "M1378", "stage": "actions_locked", "source_sha256": hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
              "prereg_sha256": hashlib.sha256(PREREG.read_bytes()).hexdigest(), "world_seed_start": 137880000,
              "worlds_per_root": 4, "roots": [{k: v for k, v in r.items() if k != "move_objects"} for r in actions],
              "activation": {"changed": changed, "roots": len(actions), "mean_depth1_decision_ms": mean_ms,
                             "projected_game_total_s": projected_total_s}}
    ACTION_FILE.write_text(json.dumps(locked, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    if changed < 7 or mean_ms > CAP or projected_total_s > 1.9:
        locked["stage"] = "stopped_before_terminal_worlds"
        ACTION_FILE.write_text(json.dumps(locked, indent=2, allow_nan=False) + "\n", encoding="utf-8")
        print(json.dumps(locked["activation"], indent=2))
        return

    by_seed = {int(r["source_seed"]): r for r in actions}
    move_objs = {int(r["source_seed"]): (r["move_objects"][0], r["move_objects"][1]) for r in actions}
    deltas: dict[int, list[float]] = {s: [] for s in by_seed}
    spread: dict[int, list[float]] = {s: [] for s in by_seed}
    with PROGRESS.open("x", encoding="utf-8", newline="\n") as progress:
        for root_i, root in enumerate(roots):
            seed = int(root["source_seed"])
            view = deserialize_view(root["public_view"], LEXICON)
            static_move, rollout_move = move_objs[seed]
            for world_i in range(4):
                world_seed = 137880000 + root_i * 4 + world_i
                branch_scores = []
                # Outcomes are evaluated only after every root action has been locked.
                for arm_i, move in enumerate((static_move, rollout_move)):
                    game = make_world(view, world_seed)
                    game.apply(move)
                    continuation_rng = random.Random(world_seed ^ 0x4D31333738)
                    branch_scores.append(finish(game, continuation_rng))
                actor = int(view.player)
                ds = [s[actor] - s[1 - actor] for s in branch_scores]
                dmp = points(ds[1]) - points(ds[0])
                dd = ds[1] - ds[0]
                deltas[seed].append(dmp)
                spread[seed].append(float(dd))
                progress.write(json.dumps({"root_index": root_i, "world_index": world_i, "world_id": world_seed,
                                           "source_seed": seed, "action_changed": static_move != rollout_move,
                                           "paired_mp_delta": dmp, "paired_spread_delta": dd}, allow_nan=False) + "\n")
                progress.flush()
    root_mp = [statistics.mean(v) for v in deltas.values()]
    root_spread = [statistics.mean(v) for v in spread.values()]
    result = {"experiment": "M1378", "stage": "terminal_complete", "roots": len(root_mp),
              "worlds": sum(map(len, deltas.values())), "changed_roots": changed,
              "mean_mp_delta_per_root": statistics.mean(root_mp), "mp_cluster_ci95": boot_ci(root_mp),
              "mean_spread_delta_per_root": statistics.mean(root_spread), "spread_cluster_ci95": boot_ci(root_spread),
              "mean_depth1_decision_ms": mean_ms, "projected_game_total_s": projected_total_s,
              "source_sha256": locked["source_sha256"], "prereg_sha256": locked["prereg_sha256"]}
    result["advance"] = bool(changed >= 7 and result["mean_mp_delta_per_root"] >= .02 and
                              result["mp_cluster_ci95"][0] > 0 and result["worlds"] == len(root_mp) * 4)
    RESULT_FILE.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == "__main__":
    run()
