from __future__ import annotations

import hashlib
import json
import math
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
import scrabble_native
from scrabble_engine.agents import diagnostic_shared_trial_racks
from scrabble_engine.evaluate import equity, leave_value, remaining_letters, tie_key
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import generate_plays
from scrabble_engine.native_bridge import (
    _ensure_trie,
    native_diagnostic_depth2_trial_value,
    native_max_play_score_batch,
)
from scrabble_engine.tiles import Tile

EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
SOURCE = EXP / "M1272_panel_raw_turns.jsonl"
OUTPUT = EXP / "M1285_multifidelity_gap_feasibility.json"
SEED = 128509041
WORLDS = 32
DEEP_N = 4
REPS = 64
BOOTSTRAPS = 20_000


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def percentile_interval(values: list[float], seed: int) -> list[float]:
    rng = random.Random(seed)
    ordered = sorted(values)
    boot = sorted(
        statistics.fmean(ordered[rng.randrange(len(ordered))] for _ in ordered)
        for _ in range(BOOTSTRAPS)
    )
    return [boot[int(.025 * (BOOTSTRAPS - 1))], boot[int(.975 * (BOOTSTRAPS - 1))]]


def selected_rows() -> tuple[list[dict], list[int]]:
    records = [json.loads(line) for line in SOURCE.read_text(encoding="utf-8-sig").splitlines() if line.strip()]
    excluded = set(m1280.select_rows()[1]) | set(m1282.select_rows()[1])
    phases: dict[str, dict[int, list[dict]]] = {"early": {}, "middle": {}, "late": {}}
    for row in records:
        if row.get("agent_id") != "search" or row.get("event_type") != "completed_decision" or row.get("move_kind") != "play":
            continue
        bag = int(row["bag_count_before"])
        phase = "early" if bag >= 45 else "middle" if 20 <= bag <= 44 else "late" if 7 <= bag <= 19 else None
        cluster = int(row["seed"])
        if phase and cluster not in excluded:
            phases[phase].setdefault(cluster, []).append(row)
    targets = {"early": 65, "middle": 32, "late": 13}
    chosen: list[dict] = []
    clusters: list[int] = []
    used: set[int] = set()
    for phase in ("early", "middle", "late"):
        ordered = [c for c in sorted(
            phases[phase], key=lambda c: hashlib.sha256(f"M1285:{c}".encode()).digest()
        ) if c not in used]
        if len(ordered) < 4:
            raise RuntimeError(f"M1285 requires four disjoint {phase} clusters; found {len(ordered)}")
        for cluster in ordered[:4]:
            used.add(cluster)
            clusters.append(cluster)
            chosen.append(min(phases[phase][cluster], key=lambda r: (
                abs(int(r["bag_count_before"]) - targets[phase]),
                int(r["game_index"]), int(r["turn_index"]),
            )))
    return chosen, clusters


def smoke_row(excluded_clusters: set[int]) -> dict:
    records = [json.loads(line) for line in SOURCE.read_text(encoding="utf-8-sig").splitlines() if line.strip()]
    excluded = excluded_clusters | set(m1280.select_rows()[1]) | set(m1282.select_rows()[1])
    by_cluster: dict[int, list[dict]] = {}
    for row in records:
        if (row.get("agent_id") == "search" and row.get("event_type") == "completed_decision"
                and row.get("move_kind") == "play"):
            cluster = int(row["seed"])
            if cluster not in excluded:
                by_cluster.setdefault(cluster, []).append(row)
    if not by_cluster:
        raise RuntimeError("M1285 requires an unused public cluster for the excluded smoke")
    cluster = min(by_cluster, key=lambda c: hashlib.sha256(f"M1285-smoke:{c}".encode()).digest())
    return min(by_cluster[cluster], key=lambda r: (
        abs(int(r["bag_count_before"]) - 65), int(r["game_index"]), int(r["turn_index"])
    ))


def position(raw: dict, lexicon, namespace: int, reps: int) -> dict:
    view = codec.parse_view(raw["public_view_before"], lexicon)
    legal = generate_plays(view.board, view.rack, view.lexicon)
    roots = m1280._rank_search_candidates(legal, view, candidates=6, candidate_pool="equity")
    root_ids = [m1282.root_key(move) for move in roots]
    if len(roots) != 6 or len(set(root_ids)) != 6:
        raise RuntimeError("M1285 expected six unique legal equity roots")
    cluster, bag = int(raw["seed"]), int(raw["bag_count_before"])
    base_seed = (int(namespace) << 32) | (cluster << 16) | (bag << 8)
    racks = diagnostic_shared_trial_racks(dict(view.unseen), view.opponent_rack_size, WORLDS, base_seed)

    d1 = [[] for _ in roots]
    d2 = [[] for _ in roots]
    root_order = list(range(len(roots)))
    random.Random(base_seed ^ 0x1285A).shuffle(root_order)
    d1_start = time.perf_counter()
    for i in root_order:
        move = roots[i]
        after = view.board.copy()
        for placement in move.placements:
            after.place(placement.row, placement.col, Tile(placement.letter, placement.is_blank))
        leave = leave_value(remaining_letters(view.rack, move.placements), lexicon_name=view.lexicon.name)
        replies = native_max_play_score_batch(after, racks, view.lexicon)
        d1[i] = [float(move.score) + float(leave) - float(reply.max_score) for reply in replies]
    d1_elapsed = (time.perf_counter() - d1_start) * 1000.0

    schedule = [(i, j) for i in range(len(roots)) for j in range(WORLDS)]
    random.Random(base_seed ^ 0x1285B).shuffle(schedule)
    d2_start = time.perf_counter()
    for i, j in schedule:
        d2[i].append((j, float(native_diagnostic_depth2_trial_value(
            view, roots[i], racks[j], seed=base_seed ^ 0x5A5A0000 ^ j, transition="legacy"
        ))))
    d2_elapsed = (time.perf_counter() - d2_start) * 1000.0
    for values in d2:
        values.sort(key=lambda pair: pair[0])
    d2 = [[value for _, value in values] for values in d2]
    d1_cost = d1_elapsed / (len(roots) * WORLDS)
    d2_cost = d2_elapsed / (len(roots) * WORLDS)
    budget_per_root_ms = WORLDS * d1_cost + DEEP_N * d2_cost
    affordable_deep = max(DEEP_N, min(WORLDS, math.floor(budget_per_root_ms / d2_cost)))
    d1_means = [statistics.fmean(v) for v in d1]
    d2_means = [statistics.fmean(v) for v in d2]
    d2_best = max(range(len(roots)), key=lambda i: (d2_means[i], -i))
    pair_gaps_d1 = [d1_means[a] - d1_means[b] for a in range(6) for b in range(a + 1, 6)]
    pair_gaps_d2 = [d2_means[a] - d2_means[b] for a in range(6) for b in range(a + 1, 6)]
    gap_corr = statistics.correlation(pair_gaps_d1, pair_gaps_d2)

    rng = random.Random(base_seed ^ 0x1285C)
    regrets = {name: [] for name in ("depth1_32", "depth2_equal_cost", "depth2_4", "multifidelity")}
    gap_error_variances = {"depth2_equal_cost": [], "multifidelity": []}
    schedules = []
    for rep in range(reps):
        deep_idx = rng.sample(range(WORLDS), DEEP_N)
        equal_deep_idx = rng.sample(range(WORLDS), affordable_deep)
        mf_values, equal_values, four_values = [], [], []
        for i in range(6):
            shallow_all = statistics.fmean(d1[i])
            shallow_nested = statistics.fmean(d1[i][j] for j in deep_idx)
            deep_nested = statistics.fmean(d2[i][j] for j in deep_idx)
            mf_values.append(deep_nested + shallow_all - shallow_nested)
            equal_values.append(statistics.fmean(d2[i][j] for j in equal_deep_idx))
            four_values.append(deep_nested)
        selectors = {
            "depth1_32": max(range(6), key=lambda i: (d1_means[i], -i)),
            "depth2_equal_cost": max(range(6), key=lambda i: (equal_values[i], -i)),
            "depth2_4": max(range(6), key=lambda i: (four_values[i], -i)),
            "multifidelity": max(range(6), key=lambda i: (mf_values[i], -i)),
        }
        for name, selected in selectors.items():
            regrets[name].append(d2_means[d2_best] - d2_means[selected])
        for name, estimate in (("depth2_equal_cost", equal_values), ("multifidelity", mf_values)):
            errors = []
            for a in range(6):
                for b in range(a + 1, 6):
                    estimated_gap = estimate[a] - estimate[b]
                    true_gap = d2_means[a] - d2_means[b]
                    errors.append(estimated_gap - true_gap)
            gap_error_variances[name].append(statistics.pvariance(errors))
        schedules.append({"four_world_indices": deep_idx, "equal_cost_depth2_indices": equal_deep_idx})

    return {
        "cluster": cluster,
        "phase": "early" if bag >= 45 else "middle" if bag >= 20 else "late",
        "bag_count": bag,
        "root_ids": root_ids,
        "world_seed": base_seed,
        "depth1_values_by_world": d1,
        "depth2_values_by_world": d2,
        "depth1_api_elapsed_ms": d1_elapsed,
        "depth2_api_elapsed_ms": d2_elapsed,
        "depth1_ms_per_root_world": d1_cost,
        "depth2_ms_per_root_world": d2_cost,
        "equal_cost_budget_ms_per_root": budget_per_root_ms,
        "affordable_depth2_worlds": affordable_deep,
        "depth1_depth2_gap_correlation": gap_corr,
        "regret_by_estimator": {k: statistics.fmean(v) for k, v in regrets.items()},
        "gap_error_variance_by_estimator": {k: statistics.fmean(v) for k, v in gap_error_variances.items()},
        "action_change_rate_vs_depth2_equal_cost": sum(
            max(range(6), key=lambda i: (d2_means[i], -i)) != max(
                range(6), key=lambda i: (statistics.fmean(d2[i][j] for j in schedule["equal_cost_depth2_indices"]), -i)
            ) for schedule in schedules
        ) / reps,
        "schedules": schedules,
    }


def main() -> int:
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    if not SOURCE.is_file():
        raise SystemExit(f"missing source: {SOURCE}")
    if OUTPUT.exists() and not args.smoke:
        raise SystemExit(f"refusing to overwrite {OUTPUT}")
    chosen, clusters = selected_rows()
    if args.smoke:
        chosen = [smoke_row(set(clusters))]
    os.environ["MITSAKE_SEARCH_PARALLEL_WORKERS"] = "4"
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    _ensure_trie(lexicon)
    rows = []
    for i, raw in enumerate(chosen):
        row = position(raw, lexicon, SEED ^ (0x7F000000 if args.smoke else 0), reps=2 if args.smoke else REPS)
        rows.append(row)
        print(f"view={i+1}/{len(chosen)} cluster={row['cluster']} corr={row['depth1_depth2_gap_correlation']:.3f} "
              f"d2n={row['affordable_depth2_worlds']} regret-mf={row['regret_by_estimator']['multifidelity']:.3f} "
              f"regret-d2={row['regret_by_estimator']['depth2_equal_cost']:.3f}", flush=True)
    if args.smoke:
        print(json.dumps({"status": "EXCLUDED_SMOKE", "cluster": rows[0]["cluster"]}))
        return 0
    output = {
        "experiment": "M1285",
        "status": "COMPLETE_OUTCOME_BLIND_FEASIBILITY_SCREEN",
        "source_sha256": sha(SOURCE),
        "runner_sha256": sha(Path(__file__)),
        "native_binary_path": str(Path(scrabble_native.__file__).resolve()),
        "native_binary_sha256": sha(Path(scrabble_native.__file__).resolve()),
        "selected_clusters": clusters,
        "seed_namespace": SEED,
        "workers": 4,
        "worlds_per_root": WORLDS,
        "deep_nested_worlds": DEEP_N,
        "repetitions_per_view": REPS,
        "mean_gap_correlation": statistics.fmean(r["depth1_depth2_gap_correlation"] for r in rows),
        "mean_affordable_depth2_worlds": statistics.fmean(r["affordable_depth2_worlds"] for r in rows),
        "mean_regret_by_estimator": {
            k: statistics.fmean(r["regret_by_estimator"][k] for r in rows)
            for k in rows[0]["regret_by_estimator"]
        },
        "paired_minus_equal_cost_depth2_regret_ci": percentile_interval([
            r["regret_by_estimator"]["depth2_equal_cost"] - r["regret_by_estimator"]["multifidelity"]
            for r in rows
        ], SEED ^ 0x1285D),
        "mean_gap_error_variance_by_estimator": {
            k: statistics.fmean(r["gap_error_variance_by_estimator"][k] for r in rows)
            for k in rows[0]["gap_error_variance_by_estimator"]
        },
        "mean_action_change_rate_vs_depth2_equal_cost": statistics.fmean(
            r["action_change_rate_vs_depth2_equal_cost"] for r in rows
        ),
        "limitations": [
            "Depth-two legacy is a policy-dependent reference, not terminal truth.",
            "The API timing includes Python/native call overhead and is not a production Rust implementation cost estimate.",
            "The same 32 worlds define both estimates and the reference; this is feasibility evidence only.",
            "This outcome-blind position screen cannot establish competitive strength.",
        ],
        "rows": rows,
    }
    with OUTPUT.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(output, stream, indent=2, allow_nan=False)
        stream.write("\n")
    print(json.dumps({k: output[k] for k in (
        "mean_gap_correlation", "mean_affordable_depth2_worlds", "mean_regret_by_estimator",
        "paired_minus_equal_cost_depth2_regret_ci", "mean_gap_error_variance_by_estimator",
        "mean_action_change_rate_vs_depth2_equal_cost",
    )}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
