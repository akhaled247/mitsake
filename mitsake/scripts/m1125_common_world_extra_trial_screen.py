"""M1125: direct native common-world extra-trial screen under a fixed clock."""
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
PREREG = EXP / "M1125_common_world_extra_trial_screen_preregistration.md"
FROZEN = EXP / "M1125_frozen_actions.json"
PROGRESS = EXP / "M1125_fullgame_progress.jsonl"
RESULTS = EXP / "M1125_fullgame_results.json"
PREHOLDOUT = EXP / "M1125_preholdout_gate.json"
M1099_TURNS = EXP / "M1099_turn_progress.jsonl"
M1115_TURNS = EXP / "M1115_formal_turns.jsonl"
MASTER_SEED = 11250001
CONTROL_TRIALS = 4
TREATMENT_TRIALS = 5
WORLD_COUNT = 64
CLUSTER_BOOTSTRAPS = 20_000
EXPERIMENT_ID = "M1125"
MIN_ACTION_CHANGES = 4
BOOTSTRAP_SEED = 11_230_003
TURN_FILES = {"M1099_SIMMING": M1099_TURNS, "M1115_SIMMING": M1115_TURNS}
REQUIRED_TURN_ARM: str | None = "champion"
PAIR_TRIAL_EXTRA_ROOTS = 0
ROOT_DECISION_MS = 1200.0

sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
from scrabble_engine.agents import SearchAgent
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.native_bridge import native_rank_search_candidates
from scrabble_engine.moves import generate_plays, notation
import m1106_full_game_fixed_action_rollouts as fullgame
from scrabble_engine.game import Game
from scrabble_engine.m683_rollout import _tile


COHORT = tuple(("M1099_SIMMING", seed) for seed in (20301837, 20301844, 20301845, 20301846)) + tuple(
    ("M1115_SIMMING", seed) for seed in range(20301855, 20301859)
)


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


def _eligible_turn(row: dict, wanted: set[int]) -> bool:
    return (
        int(row.get("seed", -1)) in wanted
        and (REQUIRED_TURN_ARM is None or row.get("arm") == REQUIRED_TURN_ARM)
        and row.get("agent_id") == "search"
        and row.get("event_type") == "completed_decision"
        and 0 <= int(row.get("turn_index", -1)) <= 3
        and isinstance(row.get("public_view_before"), dict)
    )


def _seeded_agent(seed: int, paired: bool, trials: int) -> SearchAgent:
    return SearchAgent(
        seed=seed,
        candidates=6,
        trials=trials,
        rollout_depth=1,
        rollout_depth_ms_cap=ROOT_DECISION_MS,
        exact_endgame=True,
        exact_endgame_tile_threshold=6,
        total_decision_deadline_ms=ROOT_DECISION_MS,
        search_decision_deadline_reserve_ms=0.0,
        candidate_pool="equity",
        pair_trial_samples=paired,
        pair_trial_extra_roots=PAIR_TRIAL_EXTRA_ROOTS if paired else 0,
        reject_score_sacrifice_override=True,
    )


def freeze_actions() -> dict:
    if FROZEN.exists():
        raise RuntimeError(f"frozen action file already exists: {FROZEN}")
    eligible: dict[tuple[str, int], dict] = {}
    for source, turn_path in TURN_FILES.items():
        wanted = {seed for cohort_source, seed in COHORT if cohort_source == source}
        with turn_path.open(encoding="utf-8") as stream:
            for line in stream:
                row = json.loads(line)
                seed = int(row.get("seed", -1))
                if not _eligible_turn(row, wanted):
                    continue
                eligible.setdefault((source, seed), row)
    missing = [(source, seed) for source, seed in COHORT if (source, seed) not in eligible]
    if missing:
        raise RuntimeError(f"preregistered views unavailable by turn_index=3: {missing}")

    lexicon = get_cached_lexicon(default_lexicon_path())
    rows = []
    for ordinal, (source, seed) in enumerate(COHORT):
        row = eligible[(source, seed)]
        raw = row["public_view_before"]
        frozen_row = {
            "source": source,
            "seed": seed,
            "game_index": int(row["game_index"]),
            "own_index": int(row["turn_index"]),
            "result": f"{source}_CHAMPION",
            "spread": int(row["spread_search_before"]),
            "lead": int(raw["scores"][int(raw["player"])] - raw["scores"][1 - int(raw["player"])]),
            "bag_count": int(raw["bag_count"]),
            "cluster_ordinal": ordinal,
            "view": raw,
            "source_trace": TURN_FILES[source].name,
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
        for arm, paired, trials in (("independent", False, CONTROL_TRIALS),
                                    ("common_world", True, TREATMENT_TRIALS)):
            agent = _seeded_agent(MASTER_SEED + ordinal, paired, trials)
            started = time.perf_counter()
            action = agent.choose(view)
            wall_ms = (time.perf_counter() - started) * 1000.0
            if action is None or action.placement_key() not in {m.placement_key() for m in ranked}:
                raise RuntimeError(f"{arm} returned an action outside the frozen roots ({seed})")
            expected_simulations = 6 * trials + (PAIR_TRIAL_EXTRA_ROOTS if paired else 0)
            if agent.last_stats is None or agent.last_stats.simulations != expected_simulations:
                raise RuntimeError(f"{arm} did not complete {expected_simulations} root trials ({seed})")
            stats = agent.last_stats
            if (stats.movegen_deadline_interrupted or stats.depth2_trials_fallback_depth1
                    or stats.exact_endgame_fallback or stats.decision_deadline_overrun_ms > 0.0):
                raise RuntimeError(f"{arm} used fallback or exceeded its decision deadline ({seed})")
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
        *TURN_FILES.values(),
    ]
    payload = {
        "experiment": EXPERIMENT_ID,
        "status": "ACTIONS_FROZEN_BEFORE_HOLDOUT",
        "preregistration_sha256": sha256(PREREG),
        "source_hashes": {str(path.relative_to(REPO)) if path.is_relative_to(REPO) else str(path): sha256(path)
                          for path in tracked},
        "search_trials_per_root": {"independent": CONTROL_TRIALS, "common_world": TREATMENT_TRIALS},
        "pair_trial_extra_roots": PAIR_TRIAL_EXTRA_ROOTS,
        "candidate_root_count": 6,
        "selected": rows,
        "holdout_worlds_per_view": WORLD_COUNT,
        "holdout_world_generation_started": False,
    }
    FROZEN.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    changed = sum(r["actions"]["independent"]["key"] != r["actions"]["common_world"]["key"] for r in rows)
    ratios = [r["search_wall_ms"]["common_world"] / r["search_wall_ms"]["independent"] for r in rows]
    wall_geo = math.exp(statistics.fmean(math.log(x) for x in ratios))
    print(json.dumps({"status": payload["status"], "views": len(rows),
                      "actions_changed": changed, "search_wall_geomean_ratio": wall_geo,
                      "freeze_sha256": sha256(FROZEN)}), flush=True)
    return payload


def play_champion_continuation(template: Game, hidden_rack: tuple[str, ...],
                               bag_order: tuple[str, ...], root, world_id: str) -> dict:
    """Play the frozen root followed by the M1099 six-root/four-trial champion."""
    game = Game.from_dict(template.to_dict(), template.lexicon)
    game.racks[1] = [_tile(token) for token in hidden_rack]
    game.bag = [_tile(token) for token in reversed(bag_order)]
    game.rng = random.Random(fullgame._search_seed(world_id, f"{EXPERIMENT_ID}_champion", 9))
    game.assert_tile_invariant()

    decision_wall = [0.0, 0.0]
    decision_counts = [0, 0]
    continuation_searches = []
    root_notation = notation(game.board, root)
    game.apply(root)
    trace = [{"player": 0, "action": root_notation, "score": int(root.score), "root": True}]
    agents = {
        player: SearchAgent(
            seed=fullgame._search_seed(world_id, f"{EXPERIMENT_ID}_champion", player),
            candidates=6,
            trials=4,
            rollout_depth=1,
            exact_endgame=True,
            exact_endgame_tile_threshold=6,
            candidate_pool="equity",
            reject_score_sacrifice_override=True,
        )
        for player in (0, 1)
    }
    turns = 0
    while not game.over and turns < 120:
        player = game.turn
        started = time.perf_counter()
        move = agents[player].choose(game.public_view(player))
        elapsed_ms = (time.perf_counter() - started) * 1000.0
        decision_wall[player] += elapsed_ms
        decision_counts[player] += 1
        stats = agents[player].last_stats
        continuation_searches.append({
            "player": player,
            "wall_ms": elapsed_ms,
            "simulations": int(stats.simulations) if stats is not None else None,
            "exact_solves": int(stats.exact_solves) if stats is not None else None,
            "deadline_overrun_ms": float(stats.decision_deadline_overrun_ms) if stats is not None else None,
        })
        if move is None:
            raise RuntimeError("champion continuation returned no legal action")
        before = game.scores[player]
        action_notation = notation(game.board, move)
        game.apply(move)
        trace.append({"player": player, "action": action_notation,
                      "score": int(game.scores[player] - before), "root": False})
        turns += 1
    if not game.over:
        raise RuntimeError("champion continuation exceeded the 120-turn terminal limit")
    game.assert_tile_invariant()
    spread = int(game.scores[0] - game.scores[1])
    outcome = "W" if spread > 0 else "D" if spread == 0 else "L"
    return {
        "terminal": True,
        "end_reason": game.end_reason,
        "turns_after_root": turns,
        "spread_actor_minus_opponent": spread,
        "outcome": outcome,
        "match_points": 1.0 if outcome == "W" else 0.5 if outcome == "D" else 0.0,
        "charged_wall_ms_by_seat": decision_wall,
        "decisions_by_seat": decision_counts,
        "continuation_searches": continuation_searches,
        "public_action_trace": trace,
    }


def evaluate_holdout() -> dict:
    if RESULTS.exists() or PROGRESS.exists():
        raise RuntimeError("M1125 holdout is one-shot; result or progress already exists")
    frozen_bytes = FROZEN.read_bytes()
    frozen = json.loads(frozen_bytes)
    if frozen.get("status") != "ACTIONS_FROZEN_BEFORE_HOLDOUT" or frozen.get("holdout_world_generation_started"):
        raise RuntimeError("action freeze is invalid or holdout has already started")
    action_changes = sum(
        row["actions"]["independent"]["key"] != row["actions"]["common_world"]["key"]
        for row in frozen["selected"]
    )
    search_ratios = [row["search_wall_ms"]["common_world"] / row["search_wall_ms"]["independent"]
                     for row in frozen["selected"]]
    search_wall_geomean = math.exp(statistics.fmean(math.log(value) for value in search_ratios))
    if action_changes < MIN_ACTION_CHANGES or search_wall_geomean > 1.05:
        gate = {
            "experiment": EXPERIMENT_ID,
            "status": "STOP_BEFORE_HOLDOUT",
            "actions_changed": action_changes,
            "minimum_action_changes": MIN_ACTION_CHANGES,
            "search_wall_geomean_ratio": search_wall_geomean,
            "maximum_search_wall_ratio": 1.05,
            "holdout_world_generation_started": False,
        }
        PREHOLDOUT.write_text(json.dumps(gate, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(gate), flush=True)
        return gate
    lexicon = get_cached_lexicon(default_lexicon_path())
    records = []
    cluster_rows = []
    rng = np.random.default_rng(BOOTSTRAP_SEED)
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
                    f"{EXPERIMENT_ID}:holdout:{row['source']}:{row['seed']}:{world_index}:{MASTER_SEED}".encode()
                ).digest()[:8], "big")
                hidden_rack, bag_order = fullgame.physical_assignment(
                    view.unseen, view.opponent_rack_size, assignment_seed
                )
                world_id = hashlib.sha256(f"{assignment_seed}:{EXPERIMENT_ID}".encode()).hexdigest()[:20]
                by_arm = {}
                for arm in ("independent", "common_world"):
                    result = play_champion_continuation(
                        template, hidden_rack, bag_order, actions[arm], world_id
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
                "historical_panel": row["source"],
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
        "experiment": EXPERIMENT_ID,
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
