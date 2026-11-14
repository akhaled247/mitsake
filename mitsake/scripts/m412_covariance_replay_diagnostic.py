"""Post hoc replay of M-412's fixed holdout worlds for covariance diagnostics."""

from __future__ import annotations

import argparse
import hashlib
import json
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.m377_paired_sequential_move_identification import _draw_world, _value
from scripts.m411_multiphase_paired_racing_interaction import select_roots
from scripts.m412_paired_knowledge_gradient_allocator import _seed
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon

HOLDOUT_WORLDS = 128
ROOT_CAP_SECONDS = 180.0
WHOLE_CAP_SECONDS = 1800.0


def _hash(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _corr_summary(columns: list[list[float]]) -> dict:
    values = []
    undefined = 0
    for i in range(len(columns)):
        for j in range(i + 1, len(columns)):
            try:
                values.append(statistics.correlation(columns[i], columns[j]))
            except statistics.StatisticsError:
                undefined += 1
    return {"mean": statistics.fmean(values) if values else None,
            "defined_pairs": len(values), "undefined_pairs": undefined}


def _analyze(root: dict, frozen: dict) -> dict:
    started = time.perf_counter()
    deadline = started + ROOT_CAP_SECONDS
    seed = _seed("holdout", root)
    rng_seed = seed
    # Match the original runner's deterministic world generation exactly.
    import random
    rng = random.Random(rng_seed)
    values = [[] for _ in root["candidates"]]
    for world_index in range(HOLDOUT_WORLDS):
        world = _draw_world(rng, root["unseen"], root["opponent_size"])
        world_seed = (seed + world_index) & ((1 << 64) - 1)
        for i, move in enumerate(root["candidates"]):
            values[i].append(_value(root["view"], move, world, world_seed, deadline))
    means = [statistics.fmean(column) for column in values]
    if len(means) != len(frozen["holdout_candidate_means"]):
        raise ValueError("holdout candidate count changed")
    if any(abs(a - b) > 1e-8 for a, b in zip(means, frozen["holdout_candidate_means"])):
        raise ValueError("replayed holdout means do not match frozen M-412 values")

    baseline = values[0]
    deltas = [[values[j][w] - baseline[w] for w in range(HOLDOUT_WORLDS)]
              for j in range(1, len(values))]
    delta_corr = _corr_summary(deltas)
    baseline_corr = _corr_summary([baseline, *values[1:]])
    # Keep only the baseline-vs-challenger pairs, rather than all pairs from
    # the combined matrix used above.
    baseline_corr_values = []
    baseline_corr_undefined = 0
    for j in range(1, len(values)):
        try:
            baseline_corr_values.append(statistics.correlation(baseline, values[j]))
        except statistics.StatisticsError:
            baseline_corr_undefined += 1
    baseline_corr = {
        "mean": statistics.fmean(baseline_corr_values) if baseline_corr_values else None,
        "defined_pairs": len(baseline_corr_values),
        "undefined_pairs": baseline_corr_undefined,
    }
    variance_ratios = []
    variance_ratio_undefined = 0
    for j in range(1, len(values)):
        denominator = statistics.variance(values[j]) + statistics.variance(baseline)
        if denominator > 0.0:
            variance_ratios.append(statistics.variance(deltas[j - 1]) / denominator)
        else:
            variance_ratio_undefined += 1
    paired_ratio = {
        "mean": statistics.fmean(variance_ratios) if variance_ratios else None,
        "defined_pairs": len(variance_ratios),
        "undefined_pairs": variance_ratio_undefined,
    }
    elapsed = time.perf_counter() - started
    if elapsed > ROOT_CAP_SECONDS:
        raise TimeoutError("covariance replay root exceeded 180-second cap")
    return {
        "seed": root["seed"], "game_index": root["game_index"],
        "turn_index": root["turn_index"], "phase": root["phase"],
        "bag_count": root["bag_count"], "holdout_seed_sha256": hashlib.sha256(
            str(seed).encode("ascii")).hexdigest(),
        "mean_challenger_delta_correlation": delta_corr["mean"],
        "defined_challenger_delta_correlation_pairs": delta_corr["defined_pairs"],
        "undefined_challenger_delta_correlation_pairs": delta_corr["undefined_pairs"],
        "mean_challenger_baseline_correlation": baseline_corr["mean"],
        "defined_challenger_baseline_correlation_pairs": baseline_corr["defined_pairs"],
        "undefined_challenger_baseline_correlation_pairs": baseline_corr["undefined_pairs"],
        "mean_paired_to_independent_variance_ratio": paired_ratio["mean"],
        "defined_variance_ratio_pairs": paired_ratio["defined_pairs"],
        "undefined_variance_ratio_pairs": paired_ratio["undefined_pairs"],
        "replayed_holdout_candidate_means": means,
        "elapsed_seconds": elapsed,
    }


def run(trace: Path, audit: Path, primary: Path, output: Path) -> dict:
    if output.exists():
        raise FileExistsError(f"refusing to overwrite {output}")
    progress = output.with_suffix(output.suffix + ".progress.jsonl")
    if progress.exists():
        raise FileExistsError(f"refusing to overwrite {progress}")
    frozen_result = json.loads(primary.read_text(encoding="utf-8"))
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    roots = select_roots(trace, audit, lexicon)
    started = time.perf_counter()
    summaries = []
    with progress.open("x", encoding="utf-8") as stream:
        stream.write(json.dumps({
            "kind": "manifest", "experiment_id": "M-412-COVARIANCE-REPLAY",
            "trace_sha256": _hash(trace), "audit_sha256": _hash(audit),
            "primary_result_sha256": _hash(primary), "root_count": len(roots),
            "holdout_worlds_per_root": HOLDOUT_WORLDS,
        }) + "\n")
        stream.flush()
        for index, root in enumerate(roots):
            if time.perf_counter() - started > WHOLE_CAP_SECONDS:
                raise TimeoutError("covariance replay exceeded 1,800-second cap")
            frozen = frozen_result["roots"][index]
            row = _analyze(root, frozen)
            summaries.append(row)
            stream.write(json.dumps({"kind": "root", "root_index": index, **row}) + "\n")
            stream.flush()

    if len(summaries) != 30:
        raise ValueError(f"expected 30 roots; replayed {len(summaries)}")
    def describe(values: list[float]) -> dict:
        return {"mean": statistics.fmean(values) if values else None,
                "median": statistics.median(values) if values else None,
                "range": [min(values), max(values)] if values else None,
                "defined_roots": len(values)}

    phases = {}
    for phase in ("early", "middle", "late"):
        subset = [row for row in summaries if row["phase"] == phase]
        phases[phase] = {
            key: describe([row[key] for row in subset if row[key] is not None])
            for key in ("mean_challenger_delta_correlation",
                        "mean_challenger_baseline_correlation",
                        "mean_paired_to_independent_variance_ratio")
        }
    metrics = ("mean_challenger_delta_correlation",
               "mean_challenger_baseline_correlation",
               "mean_paired_to_independent_variance_ratio")
    result = {
        "experiment_id": "M-412-COVARIANCE-REPLAY", "status": "complete",
        "interpretation_limit": "Post hoc descriptive replay on M-412 holdout worlds; no policy comparison or strength inference.",
        "roots": summaries, "phase_summary": phases,
        "overall_summary": {
            key: describe([row[key] for row in summaries if row[key] is not None])
            for key in metrics
        },
        "all_holdout_means_reproduced_within_1e-8": True,
        "sum_root_seconds": sum(row["elapsed_seconds"] for row in summaries),
    }
    output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    return result


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--trace", type=Path, required=True)
    parser.add_argument("--audit", type=Path, required=True)
    parser.add_argument("--primary", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = run(args.trace, args.audit, args.primary, args.output)
    print(json.dumps({k: v for k, v in result.items() if k != "roots"}, indent=2))


if __name__ == "__main__":
    main()
