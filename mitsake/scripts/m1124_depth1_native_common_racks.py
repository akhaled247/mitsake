"""M1124: direct native depth-one common-rack action freeze and holdout."""
from __future__ import annotations

import hashlib
import json
import math
import random
import statistics
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
PREREG = EXP / "M1124_depth1_native_common_racks_preregistration.md"
FROZEN = EXP / "M1124_frozen_actions.json"
PROGRESS = EXP / "M1124_fullgame_progress.jsonl"
RESULTS = EXP / "M1124_fullgame_results.json"
M1115_TURNS = EXP / "M1115_formal_turns.jsonl"
MASTER_SEED = 11240001
SEARCH_TRIALS = 4
WORLD_COUNT = 64
CLUSTER_BOOTSTRAPS = 20_000

sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
from scrabble_engine.agents import SearchAgent
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.native_bridge import native_rank_search_candidates
from scrabble_engine.moves import generate_plays, notation
import m1106_full_game_fixed_action_rollouts as fullgame


COHORT_SEEDS = tuple(range(20301847, 20301855))


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _key(move):
    return [[r, c, letter, blank] for r, c, letter, blank in move.placement_key()]


def _public_view(row: dict, lexicon):
    from scrabble_engine.m692_public_data import deserialize_view

    raw = row["view"]
    player = int(raw["player"])
    scores = raw["scores"]
    data = {
        "board": [[None if cell == "." or cell is None else cell for cell in line]
                  for line in raw["board"]],
        "rack": list(raw["rack"]),
        "unseen": raw["unseen"],
        "opponent_rack_size": int(raw["opponent_rack_size"]),
        "bag_count": int(raw["bag_count"]),
        "scores": [int(scores[player]), int(scores[1 - player])],
        "player": 0,
        "endgame_mode": str(raw.get("endgame_mode", "wespa_double")),
        "consecutive_zeros": int(raw["consecutive_zeros"]),
    }
    return deserialize_view(data, lexicon)


def _seeded_agent(seed: int, paired: bool) -> SearchAgent:
    return SearchAgent(
        seed=seed,
        candidates=6,
        trials=SEARCH_TRIALS,
        rollout_depth=1,
        rollout_depth_ms_cap=1200.0,
        exact_endgame=True,
        exact_endgame_tile_threshold=6,
        total_decision_deadline_ms=1200.0,
        search_decision_deadline_reserve_ms=0.0,
        candidate_pool="equity",
        pair_trial_samples=paired,
        reject_score_sacrifice_override=True,
    )


def freeze_actions() -> dict:
    if FROZEN.exists():
        raise RuntimeError(f"frozen action file already exists: {FROZEN}")
    eligible: dict[int, dict] = {}
    with M1115_TURNS.open(encoding="utf-8") as stream:
        for line in stream:
            row = json.loads(line)
            seed = int(row.get("seed", -1))
            if (seed not in COHORT_SEEDS or row.get("arm") != "champion"
                    or row.get("agent_id") != "search" or row.get("event_type") != "completed_decision"
                    or not 0 <= int(row.get("turn_index", -1)) <= 3):
                continue
            eligible.setdefault(seed, row)
    missing = sorted(set(COHORT_SEEDS) - set(eligible))
    if missing:
        raise RuntimeError(f"preregistered M1115 views unavailable by turn_index=3: {missing}")

    lexicon = get_cached_lexicon(default_lexicon_path())
    rows = []
    for ordinal, seed in enumerate(COHORT_SEEDS):
        row = eligible[seed]
        raw = row["public_view_before"]
        frozen_row = {
            "source": "M1115_SIMMING",
            "seed": seed,
            "game_index": int(row["game_index"]),
            "own_index": int(row["turn_index"]),
            "result": "M1115_CHAMPION",
            "spread": int(row["spread_search_before"]),
            "lead": int(raw["scores"][int(raw["player"])] - raw["scores"][1 - int(raw["player"])]),
            "bag_count": int(raw["bag_count"]),
            "cluster_ordinal": ordinal,
            "view": raw,
            "source_trace": "M1115_formal_turns.jsonl",
            "source_trace_line_identity": {
                "seed": seed,
                "game_index": int(row["game_index"]),
                "turn_index": int(row["turn_index"]),
                "agent_id": "search",
            },
        }
        view = _public_view(frozen_row, lexicon)
        legal = generate_plays(view.board, view.rack, view.lexicon)
        if not legal:
            raise RuntimeError(f"selected view has no legal plays: {seed}")
        ranked = native_rank_search_candidates(view, candidates=6, candidate_pool="equity")
        if len(ranked) != 6:
            raise RuntimeError(f"native ranker returned {len(ranked)} roots, expected six ({seed})")
        candidate_keys = [_key(move) for move in ranked]
        arm_actions = {}
        arm_wall_ms = {}
        arm_simulations = {}
        for arm, paired in (("independent", False), ("common_world", True)):
            agent = _seeded_agent(MASTER_SEED + ordinal, paired)
            started = time.perf_counter()
            action = agent.choose(view)
            wall_ms = (time.perf_counter() - started) * 1000.0
            if action is None or action.placement_key() not in {m.placement_key() for m in ranked}:
                raise RuntimeError(f"{arm} returned an action outside the frozen roots ({seed})")
            if agent.last_stats is None or agent.last_stats.simulations != 24:
                raise RuntimeError(f"{arm} did not complete 24 root trials ({seed})")
            arm_actions[arm] = {
                "key": _key(action),
                "notation": notation(view.board, action),
                "score": int(action.score),
            }
            arm_wall_ms[arm] = wall_ms
            arm_simulations[arm] = int(agent.last_stats.simulations)
        rows.append({
            **frozen_row,
            "candidate_roots": [
                {"key": _key(move), "notation": notation(view.board, move), "score": int(move.score)}
                for move in ranked
            ],
            "actions": arm_actions,
            "search_wall_ms": arm_wall_ms,
            "simulations": arm_simulations,
        })

    native_package = Path(__import__("scrabble_native").__file__).parent
    native_extensions = list(native_package.glob("scrabble_native*.pyd"))
    if len(native_extensions) != 1:
        raise RuntimeError(f"expected one installed scrabble_native extension, found {native_extensions}")
    tracked = [
        ROOT / "scrabble_engine" / "agents.py",
        ROOT / "scrabble_engine" / "native_bridge.py",
        ROOT / "scrabble_native" / "src" / "search.rs",
        ROOT / "scrabble_native" / "src" / "lib.rs",
        Path(__import__("scrabble_native").__file__),
        native_extensions[0],
        default_lexicon_path(),
        M1115_TURNS,
    ]
    payload = {
        "experiment": "M1124",
        "status": "ACTIONS_FROZEN_BEFORE_HOLDOUT",
        "preregistration_sha256": sha256(PREREG),
        "source_hashes": {str(path.relative_to(REPO)) if path.is_relative_to(REPO) else str(path): sha256(path)
                          for path in tracked},
        "search_trials_per_root": SEARCH_TRIALS,
        "candidate_root_count": 6,
        "selected": rows,
        "holdout_worlds_per_view": WORLD_COUNT,
        "holdout_world_generation_started": False,
    }
    FROZEN.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": payload["status"], "views": len(rows),
                      "actions_changed": sum(r["actions"]["independent"]["key"] != r["actions"]["common_world"]["key"] for r in rows),
                      "freeze_sha256": sha256(FROZEN)}), flush=True)
    return payload


def evaluate_holdout() -> dict:
    if RESULTS.exists() or PROGRESS.exists():
        raise RuntimeError("M1124 holdout is one-shot; result or progress already exists")
    frozen_bytes = FROZEN.read_bytes()
    frozen = json.loads(frozen_bytes)
    if frozen.get("status") != "ACTIONS_FROZEN_BEFORE_HOLDOUT" or frozen.get("holdout_world_generation_started"):
        raise RuntimeError("action freeze is invalid or holdout has already started")
    lexicon = get_cached_lexicon(default_lexicon_path())
    records = []
    cluster_rows = []
    rng = np.random.default_rng(11_230_003)
    with PROGRESS.open("x", encoding="utf-8") as stream:
        for view_index, row in enumerate(frozen["selected"]):
            view = _public_view(row, lexicon)
            template = fullgame.root_game(view)
            actions = {
                arm: fullgame.move_from_key(view, row["actions"][arm]["key"])
                for arm in ("independent", "common_world")
            }
            paired_points = []
            paired_spread = []
            for world_index in range(WORLD_COUNT):
                assignment_seed = int.from_bytes(hashlib.sha256(
                    f"M1124:holdout:{row['seed']}:{world_index}:{MASTER_SEED}".encode()
                ).digest()[:8], "big")
                hidden_rack, bag_order = fullgame.physical_assignment(
                    view.unseen, view.opponent_rack_size, assignment_seed
                )
                world_id = hashlib.sha256(f"{assignment_seed}:M1124".encode()).hexdigest()[:20]
                by_arm = {}
                for arm in ("independent", "common_world"):
                    result = fullgame.play_full_game(
                        template, hidden_rack, bag_order, actions[arm], "depth1_search", world_id
                    )
                    root_selection_wall_ms = float(row["search_wall_ms"][arm])
                    result["charged_wall_ms_by_seat"][0] += root_selection_wall_ms
                    result["root_selection_wall_ms"] = root_selection_wall_ms
                    result["game_total_charged_wall_ms"] = sum(result["charged_wall_ms_by_seat"])
                    result["public_action_trace_sha256"] = hashlib.sha256(
                        json.dumps(result.pop("public_action_trace"), separators=(",", ":")).encode()
                    ).hexdigest()
                    if not result["terminal"]:
                        raise RuntimeError("holdout continuation did not terminate")
                    result.update({"arm": arm, "view_index": view_index, "seed_cluster": row["seed"],
                                   "world_index": world_index, "world_id": world_id,
                                   "root_action": row["actions"][arm]["notation"]})
                    by_arm[arm] = result
                    records.append(result)
                delta = by_arm["common_world"]["match_points"] - by_arm["independent"]["match_points"]
                spread_delta = (by_arm["common_world"]["spread_actor_minus_opponent"]
                                - by_arm["independent"]["spread_actor_minus_opponent"])
                paired_points.append(float(delta))
                paired_spread.append(int(spread_delta))
                stream.write(json.dumps({
                    "view_index": view_index,
                    "seed_cluster": row["seed"],
                    "world_index": world_index,
                    "world_id": world_id,
                    "independent": by_arm["independent"],
                    "common_world": by_arm["common_world"],
                    "paired_match_point_delta": float(delta),
                    "paired_spread_delta": int(spread_delta),
                }, separators=(",", ":")) + "\n")
                stream.flush()
                import os
                os.fsync(stream.fileno())
                print(json.dumps({"view": view_index + 1, "of": len(frozen["selected"]),
                                  "world": world_index + 1, "delta": delta,
                                  "spread_delta": spread_delta}, separators=(",", ":")), flush=True)
            cluster_rows.append({
                "seed_cluster": row["seed"],
                "historical_panel": "M1115 champion arm",
                "search_action_changed": row["actions"]["independent"]["key"] != row["actions"]["common_world"]["key"],
                "independent_action": row["actions"]["independent"]["notation"],
                "common_world_action": row["actions"]["common_world"]["notation"],
                "match_point_delta": statistics.fmean(paired_points),
                "spread_delta": statistics.fmean(paired_spread),
            })
    cluster_deltas = [row["match_point_delta"] for row in cluster_rows]
    spread_deltas = [row["spread_delta"] for row in cluster_rows]
    boots_wdl = [statistics.fmean(rng.choice(cluster_deltas, size=len(cluster_deltas), replace=True))
                 for _ in range(CLUSTER_BOOTSTRAPS)]
    boots_spread = [statistics.fmean(rng.choice(spread_deltas, size=len(spread_deltas), replace=True))
                    for _ in range(CLUSTER_BOOTSTRAPS)]
    ratios = [row["search_wall_ms"]["common_world"] / row["search_wall_ms"]["independent"]
              for row in frozen["selected"]]
    summary = {
        "experiment": "M1124",
        "status": "COMPLETE_SEEDLESS_FULLGAME_DIAGNOSTIC",
        "preregistration_sha256": sha256(PREREG),
        "frozen_actions_sha256": hashlib.sha256(frozen_bytes).hexdigest(),
        "independent_clusters": len(cluster_rows),
        "paired_worlds_per_cluster": WORLD_COUNT,
        "games": len(records),
        "cluster_match_point_delta_mean": statistics.fmean(cluster_deltas),
        "cluster_match_point_delta_bootstrap_95_ci": [float(x) for x in np.quantile(boots_wdl, [0.025, 0.975])],
        "cluster_spread_delta_mean": statistics.fmean(spread_deltas),
        "cluster_spread_delta_bootstrap_95_ci": [float(x) for x in np.quantile(boots_spread, [0.025, 0.975])],
        "search_wall_geomean_ratio": math.exp(statistics.fmean(math.log(x) for x in ratios)),
        "search_wall_ratios_by_view": ratios,
        "search_wall_ms_by_view": [row["search_wall_ms"] for row in frozen["selected"]],
        "positions": cluster_rows,
        "no_match_seeds": True,
        "no_strength_or_adoption_claim": True,
        "interpretation_limit": "Eight outcome-stratified archived public views and local champion continuations are a development diagnostic, not independent external-strength evidence.",
    }
    RESULTS.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: summary[k] for k in (
        "status", "games", "cluster_match_point_delta_mean",
        "cluster_match_point_delta_bootstrap_95_ci", "cluster_spread_delta_mean",
        "search_wall_geomean_ratio")}), flush=True)
    return summary


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--freeze-actions", action="store_true")
    parser.add_argument("--evaluate-holdout", action="store_true")
    args = parser.parse_args()
    if args.freeze_actions == args.evaluate_holdout:
        parser.error("choose exactly one of --freeze-actions or --evaluate-holdout")
    if args.freeze_actions:
        freeze_actions()
    else:
        evaluate_holdout()
