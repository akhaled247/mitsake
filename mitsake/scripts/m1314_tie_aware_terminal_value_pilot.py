"""M1314 paired terminal values with zero differences retained."""
from __future__ import annotations

import hashlib
import itertools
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
SEEDS = tuple(range(13114001, 13114009))
SMOKE_SEEDS = tuple(range(13114991, 13114994))
SMOKE2_SEEDS = tuple(range(13114992, 13114994))
WORLDS = 4
POLICIES = ("max_score", "depth1_search")
BOOTSTRAPS = 20_000

sys.path.insert(0, str(ROOT))
from scrabble_engine.evaluate import leave_value, remaining_letters  # noqa: E402
from scrabble_engine.game import Game  # noqa: E402
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon  # noqa: E402
from scrabble_engine.m692_public_data import serialize_view  # noqa: E402
from scrabble_engine.moves import notation  # noqa: E402
from scrabble_engine.native_bridge import native_rank_search_candidates  # noqa: E402
from scrabble_engine.agents import SearchAgent  # noqa: E402
from scripts import m1106_full_game_fixed_action_rollouts as rollout  # noqa: E402
from scripts import m1296_on_policy_counterfactual_pilot as replay_tools  # noqa: E402


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def search_agent(seed: int) -> SearchAgent:
    return SearchAgent(seed=seed, candidates=6, trials=4, rollout_depth=1,
                       candidate_pool="equity", reply_eval="max_score",
                       rollout_utility="legacy", exact_endgame=True,
                       exact_endgame_tile_threshold=6,
                       reject_score_sacrifice_override=True,
                       total_decision_deadline_ms=2000.0,
                       search_cooperative_movegen_deadline=True,
                       search_decision_deadline_reserve_ms=20.0)


def collect_root(lexicon, seed: int) -> dict | None:
    game = Game.new(lexicon, seed=seed, endgame_mode="wespa_double")
    agents = {0: search_agent(seed * 17), 1: search_agent(seed * 17 + 1)}
    for ply in range(120):
        if game.over:
            return None
        view = game.public_view()
        if view.player == 0 and 20 <= view.bag_count <= 45 and view.board.tile_count() >= 10:
            champion = agents[0].choose(view)
            equity = native_rank_search_candidates(view, candidates=6,
                                                   candidate_pool="equity")
            if not equity:
                game.apply(champion)
                continue
            static = equity[0]
            return {
                "seed": seed, "turn_index": ply, "bag_count": int(view.bag_count),
                "board_tiles": view.board.tile_count(),
                "score_margin_actor": int(view.scores[0] - view.scores[1]),
                "same_root_action": champion.placement_key() == static.placement_key(),
                "champion_key": replay_tools.action_key(champion),
                "static_key": replay_tools.action_key(static),
                "champion_notation": notation(view.board, champion),
                "static_notation": notation(view.board, static),
                "champion_score": int(champion.score), "static_score": int(static.score),
                "champion_leave": leave_value(remaining_letters(view.rack, champion.placements),
                                               lexicon_name=lexicon.name),
                "static_leave": leave_value(remaining_letters(view.rack, static.placements),
                                             lexicon_name=lexicon.name),
                "view": {**serialize_view(view), "scores": [int(view.scores[0]), int(view.scores[1])],
                         "player": 0},
            }
        game.apply(agents[view.player].choose(view))
    return None


def actor_wdl(outcome: str) -> float:
    return 1.0 if outcome == "W" else 0.5 if outcome == "D" else 0.0


def bootstrap_ci(root_values: list[float], seed: int) -> list[float]:
    rng = random.Random(seed)
    means = sorted(statistics.fmean(root_values[rng.randrange(len(root_values))]
                                    for _ in root_values) for _ in range(BOOTSTRAPS))
    return [means[499], means[19499]]


def main(smoke: bool = False, smoke2: bool = False) -> int:
    prefix = "M1314_smoke2" if smoke2 else "M1314_smoke" if smoke else "M1314"
    seeds = SMOKE2_SEEDS if smoke2 else SMOKE_SEEDS if smoke else SEEDS
    world_count = 1 if smoke else WORLDS
    expected_roots = 1 if smoke or smoke2 else len(SEEDS)
    stems = (f"{prefix}_views.json", f"{prefix}_progress.jsonl",
             f"{prefix}_summary.json", f"{prefix}_source_freeze.json")
    if any((EXP / stem).exists() for stem in stems):
        raise SystemExit("M1314 output collision; one-shot pilot")
    started = time.perf_counter()
    import scrabble_native
    lex_path = default_lexicon_path()
    lexicon = get_cached_lexicon(lex_path)
    klv_path = Path(__import__("scrabble_engine.klv2_reader", fromlist=["configured_klv2_path"])
                    .configured_klv2_path())
    binary_candidates = list(Path(scrabble_native.__file__).resolve().parent.glob("*.pyd"))
    if len(binary_candidates) != 1:
        raise RuntimeError("expected exactly one compiled scrabble_native .pyd")
    binary = binary_candidates[0]
    freeze_paths = [Path(__file__).resolve(), Path(replay_tools.__file__).resolve(),
                    Path(rollout.__file__).resolve(), ROOT / "scrabble_engine/agents.py",
                    ROOT / "scrabble_engine/game.py", ROOT / "scrabble_engine/decision_trace.py",
                    REPO / "ai-vault-scrabble/AI_Vault/experiments/M1314_tie_aware_terminal_value_pilot_preregistration.md",
                    REPO / "ai-vault-scrabble/AI_Vault/experiments/M1314_protocol_amendment_01.md",
                    lex_path, klv_path, binary]
    if any(not path.is_file() for path in freeze_paths):
        raise RuntimeError("missing M1314 frozen input")
    pip_freeze = subprocess.run([sys.executable, "-m", "pip", "freeze"], cwd=ROOT,
                                check=True, capture_output=True, text=True).stdout
    freeze = {"experiment": "M1314", "stage": "FROZEN_BEFORE_ROOT_COLLECTION",
              "git_head": subprocess.run(["git", "rev-parse", "HEAD"], cwd=REPO,
                                         check=True, capture_output=True, text=True).stdout.strip(),
              "seeds": list(seeds), "worlds_per_root": world_count, "continuations": list(POLICIES),
              "inputs_sha256": {str(path.relative_to(REPO)).replace("\\", "/"): sha(path)
                                for path in freeze_paths},
              "pip_freeze_sha256": hashlib.sha256(pip_freeze.encode()).hexdigest()}
    with (EXP / f"{prefix}_source_freeze.json").open("x", encoding="utf-8", newline="\n") as f:
        json.dump(freeze, f, indent=2)
        f.write("\n")

    roots = []
    for seed in seeds:
        root = collect_root(lexicon, seed)
        if root is not None:
            roots.append(root)
        if smoke and roots:
            break
    if len(roots) != expected_roots:
        raise RuntimeError(f"collected {len(roots)}/{expected_roots} eligible roots")
    if len({root["seed"] for root in roots}) != expected_roots:
        raise RuntimeError("root seed duplication")
    with (EXP / f"{prefix}_views.json").open("x", encoding="utf-8", newline="\n") as f:
        json.dump({"experiment": "M1314", "stage": "SMOKE" if smoke else "DEVELOPMENT",
                   "selection": "first eligible player-zero root; no outcome filter",
                   "roots": roots}, f, indent=2, allow_nan=False)
        f.write("\n")

    records = []
    with (EXP / f"{prefix}_progress.jsonl").open("x", encoding="utf-8", newline="\n") as stream:
        for view_index, row in enumerate(roots):
            adapted = {"source": "M1314", "seed": row["seed"], "game_index": 0,
                       "own_index": row["turn_index"], "result": "development",
                       "view": row["view"]}
            view = rollout.public_view(adapted, lexicon)
            template = rollout.root_game(view)
            actions = {"champion": rollout.move_from_key(view, row["champion_key"]),
                       "static": rollout.move_from_key(view, row["static_key"])}
            for world_index in range(world_count):
                assignment = int.from_bytes(hashlib.sha256(
                    f"M1314:world:{row['seed']}:{row['turn_index']}:{world_index}".encode()
                ).digest()[:8], "big")
                hidden, bag = rollout.physical_assignment(view.unseen,
                                                          view.opponent_rack_size, assignment)
                world_id = hashlib.sha256(f"M1314:id:{assignment}".encode()).hexdigest()[:20]
                schedule = list(itertools.product(POLICIES, ("champion", "static")))
                random.Random(assignment ^ 0x13114001).shuffle(schedule)
                for policy, root_name in schedule:
                    result = rollout.play_full_game(template, hidden, bag,
                                                    actions[root_name], policy, world_id)
                    replay_tools.replay_check(view, hidden, bag, policy, world_id, result)
                    record = {"view_index": view_index, "seed": row["seed"],
                              "turn_index": row["turn_index"], "world_index": world_index,
                              "world_id": world_id, "policy": policy, "root": root_name,
                              "outcome": result["outcome"],
                              "wdl_points": actor_wdl(result["outcome"]),
                              "spread": int(result["spread_actor_minus_opponent"]),
                              "terminal": bool(result["terminal"]),
                              "simulation_wall_ms": float(result["simulation_wall_ms"]),
                              "charged_wall_ms_by_seat": result["charged_wall_ms_by_seat"],
                              "trace": result["public_action_trace"]}
                    records.append(record)
                    stream.write(json.dumps(record, separators=(",", ":"), allow_nan=False) + "\n")
                    stream.flush()

    if len(records) != len(roots) * world_count * len(POLICIES) * 2 or not all(r["terminal"] for r in records):
        raise RuntimeError("incomplete/nonterminal M1314 paired world matrix")
    grouped = []
    paired_deltas = []
    for view_index, row in enumerate(roots):
        by_policy = {}
        all_root = []
        for policy in POLICIES:
            cells = [record for record in records if record["view_index"] == view_index
                     and record["policy"] == policy]
            by_world = {i: {r["root"]: r for r in cells if r["world_index"] == i}
                        for i in range(world_count)}
            deltas = [by_world[i]["static"]["wdl_points"] - by_world[i]["champion"]["wdl_points"]
                      for i in range(world_count)]
            spread = [by_world[i]["static"]["spread"] - by_world[i]["champion"]["spread"]
                      for i in range(world_count)]
            by_policy[policy] = {"world_match_point_deltas": deltas,
                                 "mean_match_point_delta": statistics.fmean(deltas),
                                 "world_spread_deltas": spread,
                                 "mean_spread_delta": statistics.fmean(spread)}
            all_root.extend(deltas)
        grouped.append({"seed": row["seed"], "same_root_action": row["same_root_action"],
                        "by_policy": by_policy, "mean_delta_over_all_world_policy_pairs": statistics.fmean(all_root)})
        paired_deltas.extend(all_root)
        row["mean_spread_delta_over_all_world_policy_pairs"] = statistics.fmean(
            by_policy[policy]["mean_spread_delta"] for policy in POLICIES
        )
    counts = {"negative": sum(value < 0 for value in paired_deltas),
              "zero": sum(value == 0 for value in paired_deltas),
              "positive": sum(value > 0 for value in paired_deltas)}
    root_means = [r["mean_delta_over_all_world_policy_pairs"] for r in grouped]
    nonzero_roots = sum(value != 0.0 for value in root_means)
    nonzero_fraction = 1.0 - counts["zero"] / len(paired_deltas)
    stage = ("SMOKE_INTEGRITY_PASS" if smoke or smoke2 else
             "ADVANCE_TO_NEW_DATA_MODEL_FEASIBILITY" if nonzero_fraction >= 0.10
             and nonzero_roots >= 3 else "STOP_LOW_TERMINAL_INFORMATION")
    summary = {"experiment": "M1314", "stage": stage,
               "roots": len(roots), "worlds_per_root": world_count,
               "continuations": list(POLICIES), "paired_world_policy_differences": len(paired_deltas),
               "match_point_delta_counts_static_minus_champion": counts,
               "nonzero_fraction_including_all_roots": nonzero_fraction,
               "roots_with_nonzero_unconditional_mean": nonzero_roots,
               "mean_static_minus_champion_match_points": statistics.fmean(paired_deltas),
               "paired_root_cluster_ci95": bootstrap_ci(root_means, 13114999),
               "root_cluster_means": root_means,
               "mean_spread_delta": statistics.fmean(
                   row["mean_spread_delta_over_all_world_policy_pairs"] for row in roots),
               "spread_root_cluster_ci95": (bootstrap_ci(
                   [row["mean_spread_delta_over_all_world_policy_pairs"] for row in roots], 13114998
               ) if not smoke else None),
               "same_action_roots": sum(row["same_root_action"] for row in roots),
               "terminal_records": len(records), "all_replayed_terminal": True,
               "elapsed_seconds": time.perf_counter() - started,
               "strength_inference": False, "root_details": grouped}
    with (EXP / f"{prefix}_summary.json").open("x", encoding="utf-8", newline="\n") as f:
        json.dump(summary, f, indent=2, allow_nan=False)
        f.write("\n")
    print(json.dumps({key: value for key, value in summary.items() if key != "root_details"}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main("--smoke" in sys.argv[1:] or "--smoke2" in sys.argv[1:],
                          "--smoke2" in sys.argv[1:]))
