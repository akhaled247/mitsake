"""M1309: fresh paired terminal reference for root instability/guard diagnostics."""
from __future__ import annotations

import hashlib
import json
import random
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
sys.path.insert(0, str(ROOT))

from scrabble_engine.agents import SearchAgent
from scrabble_engine.game import Game
from scrabble_engine.klv2_reader import configured_klv2_path
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.m692_public_data import serialize_view
from scrabble_engine.native_bridge import native_rank_search_candidates
from scripts import m1106_full_game_fixed_action_rollouts as rollout
from scripts import m1296_on_policy_counterfactual_pilot as helper

SEED_START, SEED_END = 13090001, 13090100
ROOTS, SEARCH_REPLICATES, WORLD_COUNT = 8, 8, 8
POLICIES = ("max_score", "depth1_search")
BAG_MIN, BAG_MAX = 15, 60


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def key(move) -> list:
    return [[int(p.row), int(p.col), str(p.letter), bool(p.is_blank)] for p in move.placements]


def ckey(move) -> tuple:
    return tuple(sorted(tuple(item) for item in key(move)))


def agent(seed: int, guard: bool) -> SearchAgent:
    return SearchAgent(
        seed=seed, candidates=6, trials=4, rollout_depth=1,
        reply_eval="max_score", rollout_utility="legacy", candidate_pool="equity",
        exact_endgame=True, exact_endgame_tile_threshold=6,
        reject_score_sacrifice_override=guard,
    )


def actor_view(view) -> dict:
    raw = serialize_view(view)
    seat = int(view.player)
    raw["scores"] = [int(view.scores[seat]), int(view.scores[1 - seat])]
    raw["player"] = 0
    return raw


def collect(lexicon):
    selected, started = [], time.perf_counter()
    for seed in range(SEED_START, SEED_END + 1):
        game = Game.new(lexicon, seed=seed, endgame_mode="wespa_double")
        base_agents = {seat: agent(seed * 23 + seat, True) for seat in (0, 1)}
        for ply in range(140):
            if game.over:
                break
            view = game.public_view()
            champion = base_agents[view.player].choose(view)
            if BAG_MIN <= view.bag_count <= BAG_MAX and champion.kind == "play":
                equity = native_rank_search_candidates(view, candidates=6, candidate_pool="equity")
                union = native_rank_search_candidates(view, candidates=6, candidate_pool="equity_score_union")
                runs = []
                for rep in range(SEARCH_REPLICATES):
                    search_seed = seed * 100003 + ply * 97 + rep
                    raw_move = agent(search_seed, False).choose(view)
                    guarded_move = agent(search_seed, True).choose(view)
                    runs.append({"replicate": rep, "raw_key": key(raw_move),
                                 "guarded_key": key(guarded_move),
                                 "override": ckey(raw_move) != ckey(guarded_move)})
                candidates = {}
                for move in [champion, *equity, *union,
                             *(rollout.move_from_key(view, row["raw_key"]) for row in runs),
                             *(rollout.move_from_key(view, row["guarded_key"]) for row in runs)]:
                    candidates.setdefault(ckey(move), {"key": key(move), "equity_rank": None,
                        "union_rank": None, "champion": False})
                for rank, move in enumerate(equity):
                    candidates[ckey(move)]["equity_rank"] = rank
                for rank, move in enumerate(union):
                    candidates[ckey(move)]["union_rank"] = rank
                candidates[ckey(champion)]["champion"] = True
                selected.append({
                    "seed": seed, "ply": ply, "bag_count": int(view.bag_count),
                    "view": actor_view(view), "champion_key": key(champion),
                    "runs": runs, "candidates": list(candidates.values()),
                })
                break
            game.apply(champion)
        if len(selected) >= ROOTS:
            break
    if len(selected) != ROOTS or len({row["seed"] for row in selected}) != ROOTS:
        raise RuntimeError("insufficient distinct eligible roots")
    return selected, time.perf_counter() - started


def bootstrap(values: list[float], seed: int) -> list[float]:
    rng = random.Random(seed)
    draws = sorted(statistics.fmean(values[rng.randrange(len(values))] for _ in values)
                   for _ in range(20_000))
    return [draws[499], draws[19_499]]


def main() -> int:
    names = ("views.json", "source_freeze.json", "progress.jsonl", "summary.json")
    paths = [EXP / ("M1309_" + name) for name in names]
    if any(path.exists() for path in paths):
        raise FileExistsError("M1309 output collision")
    lex_path = default_lexicon_path()
    lex = get_cached_lexicon(lex_path)
    views, collection_seconds = collect(lex)
    views_path = EXP / "M1309_views.json"
    with views_path.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump({"experiment": "M1309", "views": views}, stream,
                  separators=(",", ":"), allow_nan=False)
        stream.write("\n")

    native_dir = ROOT / ".venv" / "Lib" / "site-packages" / "scrabble_native"
    native_files = list(native_dir.glob("scrabble_native*.pyd"))
    if len(native_files) != 1:
        raise RuntimeError("expected exactly one compiled native extension")
    freeze = {
        "experiment": "M1309", "stage": "pre_terminal_worlds",
        "inputs_sha256": {"views": sha(views_path), "runner": sha(Path(__file__).resolve()),
            "agents": sha(ROOT / "scrabble_engine" / "agents.py"),
            "native_extension": sha(native_files[0]), "lexicon": sha(lex_path),
            "klv2": sha(configured_klv2_path()), "rollout": sha(Path(rollout.__file__)),
            "helper": sha(Path(helper.__file__))},
        "protocol": {"roots": ROOTS, "search_replicates": SEARCH_REPLICATES,
            "worlds": WORLD_COUNT, "discovery_worlds": [0, 1, 2, 3],
            "heldout_worlds": [4, 5, 6, 7], "continuations": list(POLICIES),
            "bag_range": [BAG_MIN, BAG_MAX]},
    }
    freeze_path = EXP / "M1309_source_freeze.json"
    with freeze_path.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(freeze, stream, indent=2)
        stream.write("\n")

    results = []
    repeat_expected = None
    progress_path = EXP / "M1309_progress.jsonl"
    started = time.perf_counter()
    with progress_path.open("x", encoding="utf-8", newline="\n") as stream:
        for root_index, row in enumerate(views):
            public = {"source": "M1309", "seed": row["seed"], "game_index": root_index,
                "own_index": row["ply"], "result": "development", "view": row["view"]}
            view = rollout.public_view(public, lex)
            champion_key = ckey(rollout.move_from_key(view, row["champion_key"]))
            modal_guarded = max(
                row["runs"], key=lambda r: (sum(ckey(rollout.move_from_key(view, x["guarded_key"])) ==
                                                   ckey(rollout.move_from_key(view, r["guarded_key"]))
                                                   for x in row["runs"]), -r["replicate"]))
            production_key = ckey(rollout.move_from_key(view, modal_guarded["guarded_key"]))
            candidate_map = {ckey(rollout.move_from_key(view, item["key"])): item
                             for item in row["candidates"]}
            production_item = candidate_map[production_key]
            candidate_keys = list(candidate_map)
            evaluations = {k: {p: [] for p in POLICIES} for k in candidate_keys}
            for world_index in range(WORLD_COUNT):
                assignment_seed = int.from_bytes(hashlib.sha256(
                    "M1309:assignment:{}:{}:{}".format(row["seed"], row["ply"], world_index).encode()
                ).digest()[:8], "big")
                hidden, bag = rollout.physical_assignment(view.unseen, view.opponent_rack_size,
                                                            assignment_seed)
                world_id = hashlib.sha256("M1309:world:{}".format(assignment_seed).encode()).hexdigest()[:20]
                for policy in POLICIES:
                    world_values = {}
                    for candidate_key in candidate_keys:
                        root_move = rollout.move_from_key(view, candidate_map[candidate_key]["key"])
                        outcome = rollout.play_full_game(rollout.root_game(view), hidden, bag,
                                                         root_move, policy, world_id)
                        helper.replay_check(view, hidden, bag, policy, world_id, outcome)
                        val = {"wdl": helper.wdl_value(outcome["outcome"]),
                               "spread": int(outcome["spread_actor_minus_opponent"]),
                               "outcome": outcome["outcome"], "trace": outcome["public_action_trace"]}
                        evaluations[candidate_key][policy].append(val)
                        world_values[candidate_key] = val
                    record = {"root_index": root_index, "seed": row["seed"],
                        "world_index": world_index, "world_id": world_id, "policy": policy,
                        "production_key": list(production_key),
                        "values": [{"key": list(k), **world_values[k]} for k in candidate_keys]}
                    stream.write(json.dumps(record, separators=(",", ":"), allow_nan=False) + "\n")
                    stream.flush()

            discovery = range(0, 4)
            heldout = range(4, 8)
            discovery_mean = {k: statistics.fmean(
                evaluations[k][p][i]["wdl"] for p in POLICIES for i in discovery)
                for k in candidate_keys}
            discovery_winner = max(candidate_keys, key=lambda k: (
                discovery_mean[k],
                statistics.fmean(evaluations[k][p][i]["spread"] for p in POLICIES for i in discovery),
                -(candidate_map[k]["equity_rank"] if candidate_map[k]["equity_rank"] is not None else 99)))
            if root_index == 0:
                repeat_expected = evaluations[discovery_winner][POLICIES[0]][4]
            per_policy = {}
            for policy in POLICIES:
                delta_wdl = [evaluations[discovery_winner][policy][i]["wdl"] -
                             evaluations[production_key][policy][i]["wdl"] for i in heldout]
                delta_spread = [evaluations[discovery_winner][policy][i]["spread"] -
                                evaluations[production_key][policy][i]["spread"] for i in heldout]
                per_policy[policy] = {"mean_delta_wdl": statistics.fmean(delta_wdl),
                    "mean_delta_spread": statistics.fmean(delta_spread),
                    "heldout_world_delta_wdl": delta_wdl}
            raw_keys = [ckey(rollout.move_from_key(view, r["raw_key"])) for r in row["runs"]]
            guarded_keys = [ckey(rollout.move_from_key(view, r["guarded_key"])) for r in row["runs"]]
            entry = {"root_index": root_index, "seed": row["seed"],
                "modal_guarded_key": list(production_key),
                "champion_key": list(champion_key),
                "discovery_winner_key": list(discovery_winner),
                "winner_outside_equity6": candidate_map[discovery_winner]["equity_rank"] is None,
                "winner_in_union": candidate_map[discovery_winner]["union_rank"] is not None,
                "search_modal_share_raw": max(raw_keys.count(k) for k in set(raw_keys)) / SEARCH_REPLICATES,
                "search_modal_share_guarded": max(guarded_keys.count(k) for k in set(guarded_keys)) / SEARCH_REPLICATES,
                "guard_override_rate": statistics.fmean(float(r["override"]) for r in row["runs"]),
                "winner_ever_selected_raw": discovery_winner in raw_keys,
                "winner_ever_selected_guarded": discovery_winner in guarded_keys,
                "candidate_count": len(candidate_keys), "by_policy": per_policy}
            results.append(entry)
    rollout_seconds = time.perf_counter() - started

    metrics = {}
    for policy in POLICIES:
        cluster = [r["by_policy"][policy]["mean_delta_wdl"] for r in results]
        spread = [r["by_policy"][policy]["mean_delta_spread"] for r in results]
        metrics[policy] = {"mean_delta_wdl": statistics.fmean(cluster),
            "delta_wdl_ci95": bootstrap(cluster, 13090101),
            "positive_clusters": sum(x > 0 for x in cluster),
            "mean_delta_spread": statistics.fmean(spread),
            "delta_spread_ci95": bootstrap(spread, 13090102), "cluster_delta_wdl": cluster}
    advance = all(metrics[p]["mean_delta_wdl"] >= 0.08 and
                  metrics[p]["positive_clusters"] >= 6 for p in POLICIES)
    first = results[0]
    repeat_row = views[0]
    repeat_view = rollout.public_view({"source": "M1309", "seed": repeat_row["seed"],
        "game_index": 0, "own_index": repeat_row["ply"], "result": "development",
        "view": repeat_row["view"]}, lex)
    assignment_seed = int.from_bytes(hashlib.sha256(
        "M1309:assignment:{}:{}:4".format(repeat_row["seed"], repeat_row["ply"]).encode()
    ).digest()[:8], "big")
    hidden, bag = rollout.physical_assignment(repeat_view.unseen, repeat_view.opponent_rack_size,
                                                assignment_seed)
    winner_move = rollout.move_from_key(repeat_view, first["discovery_winner_key"])
    repeat = rollout.play_full_game(rollout.root_game(repeat_view), hidden, bag, winner_move,
                                    POLICIES[0], hashlib.sha256(
                                        "M1309:world:{}".format(assignment_seed).encode()).hexdigest()[:20])
    helper.replay_check(repeat_view, hidden, bag, POLICIES[0], hashlib.sha256(
        "M1309:world:{}".format(assignment_seed).encode()).hexdigest()[:20], repeat)
    if (repeat["outcome"] != repeat_expected["outcome"] or
            int(repeat["spread_actor_minus_opponent"]) != repeat_expected["spread"] or
            repeat["public_action_trace"] != repeat_expected["trace"]):
        raise RuntimeError("M1309 deterministic repeat mismatch")

    summary = {"experiment": "M1309", "status": "COMPLETE_TERMINAL_ROOT_ERROR_DECOMPOSITION",
        "roots": len(views), "search_replicates_per_root": SEARCH_REPLICATES,
        "worlds_per_root": WORLD_COUNT, "continuations": list(POLICIES),
        "advance_screen_passed": advance, "by_policy": metrics, "root_diagnostics": results,
        "collection_seconds": collection_seconds, "rollout_seconds": rollout_seconds,
        "integrity": "PASS", "replay_checks": sum(len(r["candidates"]) for r in views) * WORLD_COUNT * len(POLICIES),
        "deterministic_repeat_replay": "PASS", "strength_claim": False,
        "views_sha256": sha(views_path), "progress_sha256": sha(progress_path),
        "source_freeze_sha256": sha(freeze_path)}
    summary_path = EXP / "M1309_summary.json"
    with summary_path.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(summary, stream, indent=2, allow_nan=False)
        stream.write("\n")
    print(json.dumps({"advance": advance, "by_policy": {
        p: {k: v for k, v in metric.items() if k != "cluster_delta_wdl"}
        for p, metric in metrics.items()}, "rollout_seconds": rollout_seconds}, indent=2), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
