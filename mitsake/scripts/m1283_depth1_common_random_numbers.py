from __future__ import annotations

import hashlib
import json
import os
import random
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))
sys.path.insert(0, str(ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"))

import M1127_static_exchange_opportunity_diagnostic as codec
import m1280_external_view_root_error_diagnostic as m1280
import m1282_depth1_sampling_bias_decomposition as m1282
from scrabble_engine.agents import SearchAgent, diagnostic_shared_trial_racks
from scrabble_engine.evaluate import leave_value, remaining_letters
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import generate_plays
from scrabble_engine.native_bridge import _ensure_trie, native_max_play_score_batch
from scrabble_engine.tiles import Tile

EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
SOURCE = EXP / "M1272_panel_raw_turns.jsonl"
PREREG = EXP / "M1283_depth1_common_random_numbers_preregistration.md"
M1282_RESULT = EXP / "M1282_depth1_sampling_bias_decomposition.json"
OUTPUT = EXP / "M1283_depth1_common_random_numbers.json"
SEED = 128309041
BOOT_SEED = 128309042
WORLDS = 32
REPS = 16
BOOTSTRAPS = 20_000


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def selected_rows() -> tuple[list[dict], list[int]]:
    records = [json.loads(line) for line in SOURCE.read_text(encoding="utf-8-sig").splitlines() if line.strip()]
    excluded = set(map(int, m1280.select_rows()[1]))
    prior = json.loads(M1282_RESULT.read_text(encoding="utf-8-sig"))
    excluded.update(map(int, prior["selected_clusters"]))
    eligible = {"early": {}, "middle": {}, "late": {}}
    for row in records:
        if row.get("agent_id") != "search" or row.get("event_type") != "completed_decision" or row.get("move_kind") != "play":
            continue
        bag = int(row["bag_count_before"])
        phase = "early" if bag >= 45 else "middle" if 20 <= bag <= 44 else "late" if 7 <= bag <= 19 else None
        cluster = int(row["seed"])
        if phase and cluster not in excluded:
            eligible[phase].setdefault(cluster, []).append(row)
    target = {"early": 65, "middle": 32, "late": 13}
    chosen, clusters = [], set()
    for phase in ("early", "middle", "late"):
        candidates = sorted(eligible[phase], key=lambda c: hashlib.sha256(f"M1283:{c}".encode()).digest())
        candidates = [c for c in candidates if c not in clusters]
        if len(candidates) < 4:
            raise RuntimeError(f"M1283 lacks four disjoint {phase} clusters")
        for cluster in candidates[:4]:
            clusters.add(cluster)
            chosen.append(min(eligible[phase][cluster], key=lambda row: (
                abs(int(row["bag_count_before"]) - target[phase]),
                int(row["game_index"]), int(row["turn_index"]))))
    return chosen, sorted(clusters)


def d1_world_values(view, moves, racks) -> list[list[float]]:
    matrix = []
    for move in moves:
        board = view.board.copy()
        for placement in move.placements:
            board.place(placement.row, placement.col, Tile(placement.letter, placement.is_blank))
        leave = leave_value(remaining_letters(view.rack, move.placements), lexicon_name=view.lexicon.name)
        replies = native_max_play_score_batch(board, racks, view.lexicon)
        matrix.append([float(move.score) + float(leave) - float(reply.max_score) for reply in replies])
    return matrix


def bootstrap(values: list[float], seed: int) -> list[float]:
    rng = random.Random(seed)
    draws = sorted(statistics.fmean(values[rng.randrange(len(values))] for _ in values)
                   for _ in range(BOOTSTRAPS))
    return [draws[int(.025 * (BOOTSTRAPS - 1))], draws[int(.975 * (BOOTSTRAPS - 1))]]


def analyze_position(raw: dict, lexicon, namespace: int, worlds: int, reps: int,
                     *, run_agents: bool) -> dict:
    view = codec.parse_view(raw["public_view_before"], lexicon)
    roots = m1280._rank_search_candidates(generate_plays(view.board, view.rack, view.lexicon), view,
                                          candidates=6, candidate_pool="equity")
    root_ids = [m1282.root_key(move) for move in roots]
    cluster, bag = int(raw["seed"]), int(raw["bag_count_before"])
    world_seed = (int(namespace) << 32) | (cluster << 16) | (bag << 8)
    racks = diagnostic_shared_trial_racks(dict(view.unseen), view.opponent_rack_size, worlds, world_seed)
    matrix = d1_world_values(view, roots, racks)
    full_means = [statistics.fmean(values) for values in matrix]
    best = max(range(6), key=lambda i: (full_means[i], -i))
    rng = random.Random(world_seed ^ 0x1283)
    independent_regret, paired_regret = [], []
    for _ in range(reps):
        independent_means = [statistics.fmean(matrix[i][j] for j in rng.sample(range(worlds), 4))
                             for i in range(6)]
        common = rng.sample(range(worlds), 4)
        paired_means = [statistics.fmean(matrix[i][j] for j in common) for i in range(6)]
        independent_pick = max(range(6), key=lambda i: (independent_means[i], -i))
        paired_pick = max(range(6), key=lambda i: (paired_means[i], -i))
        independent_regret.append(full_means[best] - full_means[independent_pick])
        paired_regret.append(full_means[best] - full_means[paired_pick])

    actual = {"independent": [], "paired": []}
    elapsed = {"independent": [], "paired": []}
    if run_agents:
        for variant, pair in (("independent", False), ("paired", True)):
            for rep in range(reps):
                agent = SearchAgent(
                    seed=world_seed ^ (rep << 8) ^ 0x1283000,
                    candidates=6, trials=4, rollout_depth=1,
                    exact_endgame=True, exact_endgame_tile_threshold=6,
                    total_decision_deadline_ms=2000.0,
                    search_decision_deadline_reserve_ms=20.0,
                    candidate_pool="equity", reject_score_sacrifice_override=False,
                    pair_trial_samples=pair,
                )
                started = time.perf_counter()
                move = agent.choose(view)
                ms = (time.perf_counter() - started) * 1000.0
                if ms > 2050:
                    raise RuntimeError(f"M1283 SearchAgent call over 2050ms: {ms:.3f}")
                actual[variant].append(m1282.root_key(move))
                elapsed[variant].append(ms)
    else:
        actual = {"independent": [], "paired": []}
        elapsed = {"independent": [], "paired": []}
    root_lookup = {key: i for i, key in enumerate(root_ids)}
    return {
        "cluster": cluster, "phase": "early" if bag >= 45 else "middle" if bag >= 20 else "late",
        "bag_count": bag, "root_ids": root_ids, "d1_values_by_world": matrix,
        "d1_means": full_means, "d1_best_index": best,
        "simulated_independent_regret": statistics.fmean(independent_regret),
        "simulated_paired_regret": statistics.fmean(paired_regret),
        "actual_root_counts": {key: {root: values.count(root) for root in sorted(set(values))}
                                for key, values in actual.items()},
        "actual_mean_d1_regret": {
            key: statistics.fmean(full_means[best] - full_means[root_lookup[root]]
                                  for root in values if root in root_lookup)
            if any(root in root_lookup for root in values) else None
            for key, values in actual.items()},
        "actual_mean_elapsed_ms": {key: statistics.fmean(value) if value else None
                                   for key, value in elapsed.items()},
        "actual_max_elapsed_ms": {key: max(value) if value else None
                                  for key, value in elapsed.items()},
        "paired_action_change_rate": sum(a != b for a, b in zip(actual["independent"], actual["paired"], strict=True)) / reps
        if run_agents else None,
    }


def main() -> int:
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    if not PREREG.is_file() or not SOURCE.is_file() or not M1282_RESULT.is_file():
        raise SystemExit("M1283 preregistration/source/M1282 cluster record missing")
    if OUTPUT.exists() and not args.smoke:
        raise SystemExit("M1283 is one-shot; refusing to overwrite")
    chosen, clusters = selected_rows()
    if len(chosen) != 12 or len(clusters) != 12:
        raise RuntimeError("M1283 cohort width mismatch")
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    _ensure_trie(lexicon)
    if args.smoke:
        row = analyze_position(chosen[0], lexicon, SEED ^ 0x7F000000, worlds=4, reps=1, run_agents=True)
        print(json.dumps({"status": "EXCLUDED_SMOKE", "cluster": row["cluster"],
                          "roots": len(row["root_ids"]), "worlds": 4,
                          "independent_choice": row["actual_root_counts"]["independent"],
                          "paired_choice": row["actual_root_counts"]["paired"]}, indent=2))
        return 0
    rows = []
    for i, raw in enumerate(chosen):
        row = analyze_position(raw, lexicon, SEED, WORLDS, REPS, run_agents=True)
        rows.append(row)
        print(f"view={i+1}/12 cluster={row['cluster']} independent={row['simulated_independent_regret']:.3f} "
              f"paired={row['simulated_paired_regret']:.3f} actual-change={row['paired_action_change_rate']:.3f}", flush=True)
    reductions = [row["simulated_independent_regret"] - row["simulated_paired_regret"] for row in rows]
    actual_reductions = [row["actual_mean_d1_regret"]["independent"] - row["actual_mean_d1_regret"]["paired"] for row in rows]
    output = {
        "experiment": "M1283", "status": "COMPLETE_DEVELOPMENT_SCREEN",
        "source_sha256": sha(SOURCE), "runner_sha256": sha(Path(__file__)),
        "selected_clusters": clusters, "seed_namespace": SEED,
        "worlds_per_view": WORLDS, "actual_repetitions_per_arm": REPS,
        "mean_simulated_independent_regret": statistics.fmean(r["simulated_independent_regret"] for r in rows),
        "mean_simulated_paired_regret": statistics.fmean(r["simulated_paired_regret"] for r in rows),
        "independent_minus_paired_regret_reduction": statistics.fmean(reductions),
        "simulated_reduction_cluster_bootstrap_95_ci": bootstrap(reductions, BOOT_SEED),
        "actual_independent_minus_paired_d1_regret": statistics.fmean(actual_reductions),
        "actual_regret_reduction_cluster_bootstrap_95_ci": bootstrap(actual_reductions, BOOT_SEED ^ 1),
        "mean_paired_action_change_rate": statistics.fmean(r["paired_action_change_rate"] for r in rows),
        "mean_independent_wall_ms": statistics.fmean(r["actual_mean_elapsed_ms"]["independent"] for r in rows),
        "mean_paired_wall_ms": statistics.fmean(r["actual_mean_elapsed_ms"]["paired"] for r in rows),
        "max_call_ms": max(max(r["actual_max_elapsed_ms"].values()) for r in rows),
        "outcomes_read": False,
        "limitations": ["Depth1 utility is the production proxy, not terminal W/D/L.",
                        "Twelve views and 16 replications are a mechanism screen only.",
                        "No production/default or competitive-strength claim."],
        "rows": rows,
    }
    with OUTPUT.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(output, stream, indent=2, allow_nan=False)
        stream.write("\n")
    print(json.dumps({key: output[key] for key in (
        "independent_minus_paired_regret_reduction", "simulated_reduction_cluster_bootstrap_95_ci",
        "actual_independent_minus_paired_d1_regret", "actual_regret_reduction_cluster_bootstrap_95_ci",
        "mean_paired_action_change_rate", "mean_independent_wall_ms", "mean_paired_wall_ms", "max_call_ms")}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
