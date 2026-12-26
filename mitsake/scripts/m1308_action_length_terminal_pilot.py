"""M1308: paired terminal outcome comparison of comparable roots with different tile counts."""
from __future__ import annotations

import hashlib
import json
import random
import statistics
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
sys.path.insert(0, str(ROOT))

from scrabble_engine.agents import SearchAgent
from scrabble_engine.evaluate import equity
from scrabble_engine.game import Game
from scrabble_engine.klv2_reader import configured_klv2_path
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.m692_public_data import serialize_view
from scrabble_engine.native_bridge import native_rank_search_candidates
from scripts import m1106_full_game_fixed_action_rollouts as rollout
from scripts import m1296_on_policy_counterfactual_pilot as helper

SEED_START, SEED_END = 13080101, 13080200
ROOTS, WORLD_COUNT = 8, 12
POLICIES = ("max_score", "depth1_search")
BAG_MIN, BAG_MAX = 15, 60
MAX_EQUITY_GAP = 2.0
MIN_TILE_GAP = 2


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def key(move) -> list:
    return [[int(p.row), int(p.col), str(p.letter), bool(p.is_blank)] for p in move.placements]


def canonical_key(move) -> tuple:
    return tuple(sorted(tuple(item) for item in key(move)))


def new_agent(seed: int) -> SearchAgent:
    return SearchAgent(
        seed=seed, candidates=6, trials=4, rollout_depth=1,
        reply_eval="max_score", rollout_utility="legacy", candidate_pool="equity",
        exact_endgame=True, exact_endgame_tile_threshold=6,
        reject_score_sacrifice_override=True,
    )


def select_pair(view, champion, lexicon):
    ranked = native_rank_search_candidates(view, candidates=6, candidate_pool="equity")
    champion_key = canonical_key(champion)
    champion_index = next((i for i, move in enumerate(ranked)
                           if canonical_key(move) == champion_key), None)
    if champion_index is None:
        return None
    base_equity = equity(view.board, view.rack, champion, lexicon_name=lexicon.name)
    base_tiles = len(champion.placements)
    alternatives = []
    for index, move in enumerate(ranked):
        if canonical_key(move) == champion_key:
            continue
        tiles = len(move.placements)
        gap_tiles = abs(tiles - base_tiles)
        gap_equity = abs(equity(view.board, view.rack, move, lexicon_name=lexicon.name) - base_equity)
        if gap_tiles >= MIN_TILE_GAP and gap_equity <= MAX_EQUITY_GAP:
            alternatives.append((gap_equity, -gap_tiles, index, move))
    if not alternatives:
        return None
    _, _, index, candidate = min(alternatives, key=lambda row: row[:3])
    if len(candidate.placements) > len(champion.placements):
        higher, lower = candidate, champion
    else:
        higher, lower = champion, candidate
    return {
        "champion": champion, "candidate": candidate,
        "higher": higher, "lower": lower,
        "champion_rank": champion_index, "candidate_rank": index,
        "champion_equity": base_equity,
        "candidate_equity": equity(view.board, view.rack, candidate, lexicon_name=lexicon.name),
    }


def actor_view(view) -> dict:
    raw = serialize_view(view)
    seat = int(view.player)
    raw["scores"] = [int(view.scores[seat]), int(view.scores[1 - seat])]
    raw["player"] = 0
    return raw


def collect(lexicon) -> tuple[list[dict], float]:
    selected = []
    started = time.perf_counter()
    for seed in range(SEED_START, SEED_END + 1):
        game = Game.new(lexicon, seed=seed, endgame_mode="wespa_double")
        agents = {seat: new_agent(seed * 23 + seat) for seat in (0, 1)}
        for ply in range(140):
            if game.over:
                break
            view = game.public_view()
            move = agents[view.player].choose(view)
            if BAG_MIN <= view.bag_count <= BAG_MAX and move.kind == "play":
                pair = select_pair(view, move, lexicon)
                if pair is not None:
                    selected.append({
                        "seed": seed, "ply": ply, "bag_count": int(view.bag_count),
                        "score_margin_actor": int(view.scores[view.player] - view.scores[1 - view.player]),
                        "view": actor_view(view),
                        "champion_key": key(pair["champion"]),
                        "candidate_key": key(pair["candidate"]),
                        "higher_tiles_key": key(pair["higher"]),
                        "lower_tiles_key": key(pair["lower"]),
                        "champion_rank": pair["champion_rank"],
                        "candidate_rank": pair["candidate_rank"],
                        "champion_equity": pair["champion_equity"],
                        "candidate_equity": pair["candidate_equity"],
                        "champion_tiles": len(pair["champion"].placements),
                        "candidate_tiles": len(pair["candidate"].placements),
                    })
                    break
            game.apply(move)
        if len(selected) >= ROOTS:
            break
    if len(selected) != ROOTS or len({row["seed"] for row in selected}) != ROOTS:
        raise RuntimeError(f"found only {len(selected)}/{ROOTS} distinct eligible roots")
    return selected, time.perf_counter() - started


def bootstrap(values: list[float], seed: int) -> list[float]:
    rng = random.Random(seed)
    draws = sorted(statistics.fmean(values[rng.randrange(len(values))] for _ in values)
                   for _ in range(20_000))
    return [draws[499], draws[19_499]]


def main() -> int:
    outputs = [EXP / f"M1308_{name}" for name in
               ("views.json", "source_freeze.json", "progress.jsonl", "summary.json")]
    if any(path.exists() for path in outputs):
        raise FileExistsError("M1308 output collision")
    lex_path = default_lexicon_path()
    lex = get_cached_lexicon(lex_path)
    views, collection_seconds = collect(lex)
    views_path = EXP / "M1308_views.json"
    with views_path.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump({"experiment": "M1308", "views": views}, stream,
                  separators=(",", ":"), allow_nan=False)
        stream.write("\n")

    native_dir = ROOT / ".venv" / "Lib" / "site-packages" / "scrabble_native"
    native_files = list(native_dir.glob("scrabble_native*.pyd"))
    if len(native_files) != 1:
        raise RuntimeError(f"expected one native extension, found {len(native_files)}")
    klv_path = configured_klv2_path()
    freeze = {
        "experiment": "M1308", "stage": "pre_counterfactual_rollouts",
        "inputs_sha256": {
            "views": sha(views_path), "runner": sha(Path(__file__).resolve()),
            "rollout": sha(Path(rollout.__file__)), "helper": sha(Path(helper.__file__)),
            "agents": sha(ROOT / "scrabble_engine" / "agents.py"),
            "native_extension": sha(native_files[0]), "lexicon": sha(lex_path),
            "klv2": sha(klv_path),
        },
        "policy": {"roots": ROOTS, "worlds_per_root": WORLD_COUNT,
                   "continuations": list(POLICIES), "bag_range": [BAG_MIN, BAG_MAX],
                   "equity_gap_max": MAX_EQUITY_GAP, "minimum_tile_gap": MIN_TILE_GAP},
    }
    freeze_path = EXP / "M1308_source_freeze.json"
    with freeze_path.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(freeze, stream, indent=2)
        stream.write("\n")

    results = []
    started = time.perf_counter()
    progress_path = EXP / "M1308_progress.jsonl"
    with progress_path.open("x", encoding="utf-8", newline="\n") as stream:
        for root_index, row in enumerate(views):
            public = {"source": "M1308", "seed": row["seed"], "game_index": root_index,
                      "own_index": row["ply"], "result": "development", "view": row["view"]}
            view = rollout.public_view(public, lex)
            higher_tiles = rollout.move_from_key(view, row["higher_tiles_key"])
            lower_tiles = rollout.move_from_key(view, row["lower_tiles_key"])
            cluster = {"root_index": root_index, "seed": row["seed"], "worlds": []}
            for world_index in range(WORLD_COUNT):
                assignment_seed = int.from_bytes(hashlib.sha256(
                    f"M1308:assignment:{row['seed']}:{row['ply']}:{world_index}".encode()
                ).digest()[:8], "big")
                hidden, bag = rollout.physical_assignment(
                    view.unseen, view.opponent_rack_size, assignment_seed)
                world_id = hashlib.sha256(f"M1308:world:{assignment_seed}".encode()).hexdigest()[:20]
                world_row = {"world_index": world_index, "world_id": world_id, "policies": {}}
                for policy in POLICIES:
                    pair = {}
                    for arm, root in (("higher_tiles", higher_tiles), ("lower_tiles", lower_tiles)):
                        outcome = rollout.play_full_game(
                            rollout.root_game(view), hidden, bag, root, policy, world_id)
                        helper.replay_check(view, hidden, bag, policy, world_id, outcome)
                        pair[arm] = {
                            "wdl": helper.wdl_value(outcome["outcome"]),
                            "spread": int(outcome["spread_actor_minus_opponent"]),
                            "outcome": outcome["outcome"], "trace": outcome["public_action_trace"],
                        }
                    pair["delta_wdl"] = pair["higher_tiles"]["wdl"] - pair["lower_tiles"]["wdl"]
                    pair["delta_spread"] = pair["higher_tiles"]["spread"] - pair["lower_tiles"]["spread"]
                    world_row["policies"][policy] = pair
                    stream.write(json.dumps({"root_index": root_index, "seed": row["seed"],
                        "bag_count": row["bag_count"], "world_index": world_index,
                        "world_id": world_id, "policy": policy, **pair},
                        separators=(",", ":"), allow_nan=False) + "\n")
                    stream.flush()
                cluster["worlds"].append(world_row)
            results.append(cluster)
    rollout_seconds = time.perf_counter() - started

    first = results[0]["worlds"][0]
    first_row = views[0]
    first_view = rollout.public_view({"source": "M1308", "seed": first_row["seed"],
        "game_index": 0, "own_index": first_row["ply"], "result": "development",
        "view": first_row["view"]}, lex)
    assignment_seed = int.from_bytes(hashlib.sha256(
        f"M1308:assignment:{first_row['seed']}:{first_row['ply']}:0".encode()
    ).digest()[:8], "big")
    hidden, bag = rollout.physical_assignment(first_view.unseen, first_view.opponent_rack_size,
                                               assignment_seed)
    repeat = rollout.play_full_game(rollout.root_game(first_view), hidden, bag,
        rollout.move_from_key(first_view, first_row["higher_tiles_key"]), POLICIES[0], first["world_id"])
    helper.replay_check(first_view, hidden, bag, POLICIES[0], first["world_id"], repeat)
    expected = first["policies"][POLICIES[0]]["higher_tiles"]
    if (repeat["outcome"] != expected["outcome"] or
            int(repeat["spread_actor_minus_opponent"]) != expected["spread"] or
            repeat["public_action_trace"] != expected["trace"]):
        raise RuntimeError("M1308 deterministic repeat mismatch")

    metrics = {}
    for policy in POLICIES:
        cluster_delta = [statistics.fmean(
            world["policies"][policy]["delta_wdl"] for world in result["worlds"]
        ) for result in results]
        cluster_spread = [statistics.fmean(
            world["policies"][policy]["delta_spread"] for world in result["worlds"]
        ) for result in results]
        metrics[policy] = {
            "mean_delta_wdl": statistics.fmean(cluster_delta),
            "delta_wdl_ci95": bootstrap(cluster_delta, 13080101),
            "positive_clusters": sum(value > 0 for value in cluster_delta),
            "negative_clusters": sum(value < 0 for value in cluster_delta),
            "zero_clusters": sum(value == 0 for value in cluster_delta),
            "mean_absolute_cluster_effect": statistics.fmean(abs(value) for value in cluster_delta),
            "mean_delta_spread": statistics.fmean(cluster_spread),
            "delta_spread_ci95": bootstrap(cluster_spread, 13080102),
            "cluster_delta_wdl": cluster_delta,
        }
    stable = sum(
        (a > 0 and b > 0) or (a < 0 and b < 0)
        for a, b in zip(metrics[POLICIES[0]]["cluster_delta_wdl"],
                        metrics[POLICIES[1]]["cluster_delta_wdl"])
    )
    advance = (
        stable >= 6 and all(metrics[p]["mean_absolute_cluster_effect"] >= 0.08 for p in POLICIES)
    )
    summary = {
        "experiment": "M1308", "status": "COMPLETE_TERMINAL_ACTION_LENGTH_PILOT",
        "roots": len(views), "worlds_per_root": WORLD_COUNT,
        "root_pairs": len(views) * WORLD_COUNT * len(POLICIES),
        "continuations": list(POLICIES), "stable_nonzero_sign_clusters": stable,
        "advance_screen_passed": advance, "by_policy": metrics,
        "collection_seconds": collection_seconds, "rollout_seconds": rollout_seconds,
        "integrity": "PASS", "replay_checks": len(views) * WORLD_COUNT * len(POLICIES) * 2,
        "deterministic_repeat": "PASS", "strength_claim": False,
        "views_sha256": sha(views_path), "progress_sha256": sha(progress_path),
        "source_freeze_sha256": sha(freeze_path),
    }
    summary_path = EXP / "M1308_summary.json"
    with summary_path.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(summary, stream, indent=2, allow_nan=False)
        stream.write("\n")
    print(json.dumps({**summary, "by_policy": {
        name: {key: val for key, val in stats.items() if key != "cluster_delta_wdl"}
        for name, stats in metrics.items()}}, indent=2), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
