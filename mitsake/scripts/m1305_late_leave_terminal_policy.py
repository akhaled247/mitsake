"""M1305: evaluate a late-only fixed KLV2 leave bonus on terminal outcomes."""
from __future__ import annotations

import argparse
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
from scrabble_engine.evaluate import remaining_letters
from scrabble_engine.game import Game
from scrabble_engine.klv2_reader import configured_klv2_path, klv2_leave
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.m692_public_data import serialize_view
from scrabble_engine.native_bridge import native_topk_static_equity
from scripts import m1106_full_game_fixed_action_rollouts as rollout
from scripts import m1296_on_policy_counterfactual_pilot as helper

POLICIES = ("max_score", "depth1_search")
WORLDS = 8
BONUS = 0.5
BAG_MIN, BAG_MAX = 8, 14


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def canonical(value) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def move_key(move) -> list:
    return [[int(p.row), int(p.col), str(p.letter), bool(p.is_blank)] for p in move.placements]


def search_agent(seed: int) -> SearchAgent:
    return SearchAgent(
        seed=seed, candidates=6, trials=4, rollout_depth=1,
        candidate_pool="equity", reply_eval="max_score", rollout_utility="legacy",
        exact_endgame=True, exact_endgame_tile_threshold=6,
        reject_score_sacrifice_override=True,
        total_decision_deadline_ms=2000.0,
        search_cooperative_movegen_deadline=True,
        search_decision_deadline_reserve_ms=20.0,
    )


def treatment_move(view, lexicon):
    ranked = native_topk_static_equity(view.board, view.rack, lexicon, k=6)
    if not ranked:
        return None
    scored = []
    for static_value, move in ranked:
        leave = remaining_letters(view.rack, move.placements)
        klv = klv2_leave(leave, lexicon_name=lexicon.name)
        if klv is None:
            raise RuntimeError("NWL23 KLV2 asset unavailable")
        scored.append((float(static_value) + BONUS * float(klv), move))
    return max(scored, key=lambda row: row[0])[1]


def actor_view(view) -> dict:
    raw = serialize_view(view)
    player = int(view.player)
    raw["scores"] = [int(view.scores[player]), int(view.scores[1 - player])]
    raw["player"] = 0
    return raw


def collect(seed_start: int, seed_end: int, count: int, lexicon) -> tuple[list[dict], float]:
    selected = []
    started = time.perf_counter()
    for seed in range(seed_start, seed_end + 1):
        game = Game.new(lexicon, seed=seed, endgame_mode="wespa_double")
        agents = {seat: search_agent(seed * 17 + seat) for seat in (0, 1)}
        for ply in range(120):
            if game.over:
                break
            view = game.public_view()
            decision_start = time.perf_counter()
            move = agents[view.player].choose(view)
            champion_elapsed_ms = (time.perf_counter() - decision_start) * 1000.0
            if BAG_MIN <= view.bag_count <= BAG_MAX and move.kind == "play":
                selector_start = time.perf_counter()
                candidate = treatment_move(view, lexicon)
                treatment_elapsed_ms = (time.perf_counter() - selector_start) * 1000.0
                if candidate is None:
                    raise RuntimeError("no legal static root in eligible state")
                selected.append({
                    "seed": seed, "ply": ply, "bag_count": int(view.bag_count),
                    "view": actor_view(view), "champion_key": move_key(move),
                    "treatment_key": move_key(candidate),
                    "move_kind": move.kind, "champion_elapsed_ms": champion_elapsed_ms,
                    "treatment_selector_elapsed_ms": treatment_elapsed_ms,
                })
                break
            game.apply(move)
        if len(selected) >= count:
            break
    return selected, time.perf_counter() - started


def freeze(prefix: str, views_path: Path, script_path: Path) -> Path:
    native_dir = ROOT / ".venv" / "Lib" / "site-packages" / "scrabble_native"
    native = list(native_dir.glob("scrabble_native*.pyd"))
    if len(native) != 1:
        raise RuntimeError(f"expected one installed native extension, found {len(native)}")
    lex = default_lexicon_path()
    klv = configured_klv2_path()
    if not klv.is_file():
        raise RuntimeError(f"KLV2 is missing: {klv}")
    pip = subprocess.run([sys.executable, "-m", "pip", "freeze"], cwd=ROOT,
                         check=True, capture_output=True, text=True).stdout
    data = {
        "experiment": "M1305", "stage": "pre_terminal_evaluation",
        "inputs_sha256": {
            "views": sha(views_path), "runner": sha(script_path),
            "rollout": sha(Path(rollout.__file__)), "policy_helper": sha(Path(helper.__file__)),
            "agents": sha(ROOT / "scrabble_engine" / "agents.py"),
            "evaluation": sha(ROOT / "scrabble_engine" / "evaluate.py"),
            "native_extension": sha(native[0]), "lexicon": sha(lex), "klv2": sha(klv),
            "pip_freeze": hashlib.sha256(pip.encode()).hexdigest(),
        },
        "policy": {"late_bag_min": BAG_MIN, "late_bag_max": BAG_MAX,
                   "bonus": BONUS, "root_pool": 6, "worlds_per_view": WORLDS,
                   "continuations": list(POLICIES)},
    }
    path = EXP / f"{prefix}_source_freeze.json"
    with path.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(data, stream, indent=2, allow_nan=False)
        stream.write("\n")
    return path


def bootstrap(values: list[float], seed: int) -> list[float]:
    rng = random.Random(seed)
    draws = sorted(statistics.fmean(values[rng.randrange(len(values))] for _ in values)
                   for _ in range(20_000))
    return [draws[499], draws[19_499]]


def run(smoke: bool = False) -> dict:
    prefix = "M1305_smoke03" if smoke else "M1305"
    outputs = [EXP / f"{prefix}_{suffix}" for suffix in
               ("views.json", "source_freeze.json", "progress.jsonl", "summary.json")]
    if any(path.exists() for path in outputs):
        raise FileExistsError(f"refusing to overwrite {prefix} outputs")
    if smoke:
        start, end, expected = 13050971, 13050972, 2
    else:
        start, end, expected = 13050001, 13050024, 8
    lex = get_cached_lexicon(default_lexicon_path())
    views, collection_seconds = collect(start, end, expected, lex)
    if len(views) != expected or len({row["seed"] for row in views}) != expected:
        raise RuntimeError(f"only {len(views)}/{expected} distinct eligible states found")
    if any(not BAG_MIN <= row["bag_count"] <= BAG_MAX for row in views):
        raise RuntimeError("phase routing violation")
    views_path = EXP / f"{prefix}_views.json"
    with views_path.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump({"experiment": "M1305", "views": views}, stream,
                  separators=(",", ":"), allow_nan=False)
        stream.write("\n")
    freeze_path = freeze(prefix, views_path, Path(__file__).resolve())
    activations = sum(row["champion_key"] != row["treatment_key"] for row in views)
    if not smoke and activations < 4:
        progress_path = EXP / f"{prefix}_progress.jsonl"
        with progress_path.open("x", encoding="utf-8", newline="\n"):
            pass
        summary = {
            "experiment": "M1305", "status": "STOPPED_ACTIVATION_GATE",
            "smoke": False, "views": len(views), "worlds_per_view": 0,
            "continuations": list(POLICIES), "activation_count": activations,
            "activation_required": 4, "terminal_evaluation": "NOT_RUN",
            "collection_seconds": collection_seconds, "rollout_seconds": 0.0,
            "integrity": "PASS", "strength_claim": False,
            "source_freeze_sha256": sha(freeze_path), "views_sha256": sha(views_path),
            "progress_sha256": sha(progress_path),
        }
        summary_path = EXP / f"{prefix}_summary.json"
        with summary_path.open("x", encoding="utf-8", newline="\n") as stream:
            json.dump(summary, stream, indent=2, allow_nan=False)
            stream.write("\n")
        print(json.dumps(summary, indent=2), flush=True)
        return summary
    results = []
    rollout_started = time.perf_counter()
    progress_path = EXP / f"{prefix}_progress.jsonl"
    with progress_path.open("x", encoding="utf-8", newline="\n") as stream:
        for view_index, row in enumerate(views):
            public_record = {
                "source": "M1305", "seed": row["seed"],
                "game_index": view_index, "own_index": row["ply"],
                "result": "development", "view": row["view"],
            }
            view = rollout.public_view(public_record, lex)
            control = rollout.move_from_key(view, row["champion_key"])
            treatment = rollout.move_from_key(view, row["treatment_key"])
            for label, root in (("champion", control), ("treatment", treatment)):
                check_game = rollout.root_game(view)
                check_game.apply(root)
                check_game.assert_tile_invariant()
            cluster = {"view_index": view_index, "seed": row["seed"],
                       "bag_count": row["bag_count"], "worlds": []}
            for world_index in range(WORLDS):
                assignment_seed = int.from_bytes(hashlib.sha256(
                    f"M1305:assignment:{row['seed']}:{row['ply']}:{world_index}".encode()
                ).digest()[:8], "big")
                hidden, bag = rollout.physical_assignment(
                    view.unseen, view.opponent_rack_size, assignment_seed)
                world_id = hashlib.sha256(f"M1305:world:{assignment_seed}".encode()).hexdigest()[:20]
                world_result = {"world_index": world_index, "world_id": world_id,
                                "policies": {}}
                for policy in POLICIES:
                    pair = {}
                    for name, root in (("champion", control), ("treatment", treatment)):
                        outcome = rollout.play_full_game(
                            rollout.root_game(view), hidden, bag, root, policy, world_id)
                        helper.replay_check(view, hidden, bag, policy, world_id, outcome)
                        pair[name] = {
                            "wdl": helper.wdl_value(outcome["outcome"]),
                            "spread": int(outcome["spread_actor_minus_opponent"]),
                            "outcome": outcome["outcome"],
                            "terminal": bool(outcome["terminal"]),
                            "trace": outcome["public_action_trace"],
                        }
                    pair["delta_wdl"] = pair["treatment"]["wdl"] - pair["champion"]["wdl"]
                    pair["delta_spread"] = pair["treatment"]["spread"] - pair["champion"]["spread"]
                    world_result["policies"][policy] = pair
                    record = {"view_index": view_index, "seed": row["seed"],
                              "bag_count": row["bag_count"], **world_result,
                              "policy": policy, **pair}
                    stream.write(json.dumps(record, separators=(",", ":"), allow_nan=False) + "\n")
                    stream.flush()
                cluster["worlds"].append(world_result)
            results.append(cluster)
    rollout_seconds = time.perf_counter() - rollout_started

    # Deterministic repeat of the first champion root/world/continuation.
    first_row, first_cluster = views[0], results[0]
    first_view = rollout.public_view({
        "source": "M1305", "seed": first_row["seed"], "game_index": 0,
        "own_index": first_row["ply"], "result": "development", "view": first_row["view"],
    }, lex)
    world = first_cluster["worlds"][0]
    policy = POLICIES[0]
    assignment_seed = int.from_bytes(hashlib.sha256(
        f"M1305:assignment:{first_row['seed']}:{first_row['ply']}:0".encode()
    ).digest()[:8], "big")
    hidden, bag = rollout.physical_assignment(first_view.unseen, first_view.opponent_rack_size,
                                               assignment_seed)
    repeat = rollout.play_full_game(rollout.root_game(first_view), hidden, bag,
        rollout.move_from_key(first_view, first_row["champion_key"]), policy, world["world_id"])
    helper.replay_check(first_view, hidden, bag, policy, world["world_id"], repeat)
    baseline = world["policies"][policy]["champion"]
    if (repeat["outcome"] != baseline["outcome"] or
            int(repeat["spread_actor_minus_opponent"]) != baseline["spread"] or
            repeat["public_action_trace"] != baseline["trace"]):
        raise RuntimeError("same-world deterministic repeat mismatch")

    metrics = {}
    for policy in POLICIES:
        cluster_deltas = [statistics.fmean(
            world["policies"][policy]["delta_wdl"] for world in cluster["worlds"]
        ) for cluster in results]
        spread = [statistics.fmean(
            world["policies"][policy]["delta_spread"] for world in cluster["worlds"]
        ) for cluster in results]
        metrics[policy] = {
            "mean_delta_wdl": statistics.fmean(cluster_deltas),
            "delta_wdl_ci95": bootstrap(cluster_deltas, 13050101),
            "positive_clusters": sum(value > 0 for value in cluster_deltas),
            "negative_clusters": sum(value < 0 for value in cluster_deltas),
            "zero_clusters": sum(value == 0 for value in cluster_deltas),
            "mean_delta_spread": statistics.fmean(spread),
            "delta_spread_ci95": bootstrap(spread, 13050102),
            "cluster_deltas_wdl": cluster_deltas,
        }
    sign_agreement = sum(
        (a > 0 and b > 0) or (a < 0 and b < 0) or (a == b == 0)
        for a, b in zip(metrics[POLICIES[0]]["cluster_deltas_wdl"],
                        metrics[POLICIES[1]]["cluster_deltas_wdl"])
    )
    advance = (
        activations >= 4 and all(metrics[p]["mean_delta_wdl"] > 0 for p in POLICIES)
        and all(metrics[p]["positive_clusters"] >= 5 for p in POLICIES)
        and sign_agreement >= 6
    )
    summary = {
        "experiment": "M1305", "status": "SMOKE_PASS" if smoke else "COMPLETE_DEVELOPMENT_PILOT",
        "smoke": smoke, "views": len(views), "worlds_per_view": WORLDS,
        "continuations": list(POLICIES), "activation_count": activations,
        "continuation_sign_agreement_clusters": sign_agreement,
        "advance_screen_passed": bool(advance) if not smoke else None,
        "by_policy": metrics, "collection_seconds": collection_seconds,
        "rollout_seconds": rollout_seconds, "integrity": "PASS",
        "replay_checks": len(views) * WORLDS * len(POLICIES) * 2,
        "deterministic_repeat": "PASS", "strength_claim": False,
        "source_freeze_sha256": sha(freeze_path), "views_sha256": sha(views_path),
        "progress_sha256": sha(progress_path),
    }
    summary_path = EXP / f"{prefix}_summary.json"
    with summary_path.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(summary, stream, indent=2, allow_nan=False)
        stream.write("\n")
    print(json.dumps({**summary, "by_policy": {
        name: {key: value for key, value in stats.items() if key != "cluster_deltas_wdl"}
        for name, stats in metrics.items()}}, indent=2), flush=True)
    return summary


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    run(args.smoke)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
