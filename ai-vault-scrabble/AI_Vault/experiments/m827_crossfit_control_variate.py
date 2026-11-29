"""M827 preregistered synthetic test of cross-fitted rack-feature controls."""
from __future__ import annotations

import argparse
import hashlib
import itertools
import json
import math
import random
import statistics
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
PREREG = HERE / "M-827_crossfit_control_variate_preregistration.md"
FREEZE = HERE / "M-827_crossfit_control_variate_source_freeze.json"
RESULT = HERE / "M-827_crossfit_control_variate_results.json"
PROGRESS = HERE / "M-827_crossfit_control_variate_progress.jsonl"
MANIFEST = HERE / "M-827_crossfit_control_variate_manifest.json"
SEED = 82701
BOOTSTRAP_SEED = 82702
REPLICATES = 5000
SCENARIOS = 64
ACTION_MEANS = (0.50, 0.30, 0.22, 0.16, 0.10, 0.04, 0.00, -0.05, -0.10, -0.15, -0.20, -0.25)
RIDGE = 1.0
BOOTSTRAPS = 2_000
TOTAL_CAP_SECONDS = 300.0


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def write_once(path: Path, value: object) -> None:
    if path.exists():
        raise SystemExit(f"refusing to overwrite M827 artifact: {path}")
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def synthetic_bag() -> tuple[tuple[int, int, int, int], ...]:
    # Per tile: (face points, is vowel, is blank, is high-point consonant).
    return tuple(
        [(1, 1, 0, 0)] * 42
        + [(0, 0, 1, 0)] * 2
        + [(1, 0, 0, 0)] * 20
        + [(2, 0, 0, 0)] * 12
        + [(3, 0, 0, 0)] * 8
        + [(4, 0, 0, 1)] * 4
        + [(5, 0, 0, 1)] * 4
        + [(6, 0, 0, 1)] * 4
        + [(8, 0, 0, 1)] * 2
        + [(10, 0, 0, 1)] * 2
    )


def finite_population_moments(bag: tuple[tuple[int, int, int, int], ...], sample_size: int = 7):
    n = len(bag)
    feature_rows = tuple((float(a), float(b), float(c), float(d)) for a, b, c, d in bag)
    tile_means = tuple(sum(row[j] for row in feature_rows) / n for j in range(4))
    means = tuple(sample_size * value for value in tile_means)
    pop_vars = tuple(sum((row[j] - tile_means[j]) ** 2 for row in feature_rows) / n for j in range(4))
    finite_factor = sample_size * (n - sample_size) / (n - 1)
    variances = tuple(finite_factor * v for v in pop_vars)
    scales = tuple(math.sqrt(v) for v in variances)
    if any(scale <= 0.0 for scale in scales):
        raise ValueError("all synthetic control features must vary")
    return means, scales


def solve_linear(matrix: list[list[float]], vector: list[float]) -> list[float]:
    """Small deterministic Gauss-Jordan solve with partial pivoting."""
    n = len(vector)
    a = [matrix[i][:] + [vector[i]] for i in range(n)]
    for col in range(n):
        pivot = max(range(col, n), key=lambda row: (abs(a[row][col]), -row))
        if abs(a[pivot][col]) < 1e-12:
            raise ArithmeticError("singular ridge system")
        a[col], a[pivot] = a[pivot], a[col]
        scale = a[col][col]
        a[col] = [x / scale for x in a[col]]
        for row in range(n):
            if row == col:
                continue
            factor = a[row][col]
            if factor:
                a[row] = [x - factor * y for x, y in zip(a[row], a[col])]
    return [a[i][-1] for i in range(n)]


def fit_coefficients(x_rows: list[list[float]], y_rows: list[float]) -> list[float]:
    p = len(x_rows[0])
    x_means = [sum(row[j] for row in x_rows) / len(x_rows) for j in range(p)]
    y_mean = sum(y_rows) / len(y_rows)
    centered_x = [[row[j] - x_means[j] for j in range(p)] for row in x_rows]
    centered_y = [value - y_mean for value in y_rows]
    gram = [[sum(row[i] * row[j] for row in centered_x) for j in range(p)] for i in range(p)]
    for i in range(p):
        gram[i][i] += RIDGE
    cross = [sum(row[j] * value for row, value in zip(centered_x, centered_y)) for j in range(p)]
    return solve_linear(gram, cross)


def crossfit_estimates(values: list[list[float]], z_rows: list[list[float]]) -> list[float]:
    mid = len(z_rows) // 2
    folds = (list(range(mid)), list(range(mid, len(z_rows))))
    estimates = []
    for train_idx, test_idx in ((folds[0], folds[1]), (folds[1], folds[0])):
        test_estimates = []
        train_x = [z_rows[i] for i in train_idx]
        for action_values in values:
            beta = fit_coefficients(train_x, [action_values[i] for i in train_idx])
            test_estimates.append(
                sum(action_values[i] - sum(b * x for b, x in zip(beta, z_rows[i])) for i in test_idx)
                / len(test_idx)
            )
        estimates.append(test_estimates)
    return [(a + b) / 2.0 for a, b in zip(estimates[0], estimates[1])]


def sample_worlds(rng: random.Random, bag, moments, count: int):
    means, scales = moments
    rows = []
    raw_points = []
    for _ in range(count):
        rack = rng.sample(bag, 7)
        features = [sum(tile[j] for tile in rack) for j in range(4)]
        rows.append([(features[j] - means[j]) / scales[j] for j in range(4)])
        raw_points.append(features[0])
    return rows, raw_points


def bootstrap_interval(values: list[float], rng: random.Random) -> list[float]:
    n = len(values)
    means = []
    for _ in range(BOOTSTRAPS):
        means.append(sum(values[rng.randrange(n)] for _ in range(n)) / n)
    means.sort()
    return [means[int(0.025 * BOOTSTRAPS)], means[int(0.975 * BOOTSTRAPS)]]


def family_replicate(rng: random.Random, family: str, z_rows: list[list[float]], raw_points: list[int], moments):
    means = list(ACTION_MEANS)
    p = 4
    betas = [[rng.uniform(-4.0, 4.0) for _ in range(p)] for _ in means]
    gamma = [rng.uniform(-2.0, 2.0) for _ in means]
    n_tiles = len(synthetic_bag())
    tile_rows = synthetic_bag()
    pop_v = sum(tile[1] for tile in tile_rows) / n_tiles
    pop_b = sum(tile[2] for tile in tile_rows) / n_tiles
    rack_n = 7
    cov_vb = -rack_n * (n_tiles - rack_n) / (n_tiles - 1) * pop_v * pop_b
    cov_vb /= moments[1][1] * moments[1][2]

    values = [[] for _ in means]
    for world, z in enumerate(z_rows):
        interaction = z[1] * z[2] - cov_vb
        for action in range(len(means)):
            signal = 0.0 if family == "null" else sum(b * x for b, x in zip(betas[action], z))
            if family == "interaction":
                signal += gamma[action] * interaction
            values[action].append(means[action] + signal + rng.gauss(0.0, 2.0))

    raw = [sum(row) / SCENARIOS for row in values]
    fixed = [
        sum(value + point - moments[0][0] for value, point in zip(row, raw_points)) / SCENARIOS
        for row in values
    ]
    treatment = crossfit_estimates(values, z_rows)
    best = max(range(len(means)), key=lambda i: (means[i], -i))
    raw_pick = max(range(len(raw)), key=lambda i: (raw[i], -i))
    treatment_pick = max(range(len(treatment)), key=lambda i: (treatment[i], -i))
    raw_regret = means[best] - means[raw_pick]
    treatment_regret = means[best] - means[treatment_pick]
    raw_gap_error = (raw[0] - raw[1] - (means[0] - means[1])) ** 2
    treatment_gap_error = (treatment[0] - treatment[1] - (means[0] - means[1])) ** 2
    return {
        "raw_regret": raw_regret,
        "treatment_regret": treatment_regret,
        "regret_gain": raw_regret - treatment_regret,
        "raw_gap_squared_error": raw_gap_error,
        "treatment_gap_squared_error": treatment_gap_error,
        "gap_error_reduction": raw_gap_error - treatment_gap_error,
        "raw_selected_optimal": raw_pick == best,
        "treatment_selected_optimal": treatment_pick == best,
        "fixed_pick_matches_raw": max(range(len(fixed)), key=lambda i: (fixed[i], -i)) == raw_pick,
        "treatment_best_bias": treatment[best] - means[best],
    }


def run() -> dict:
    started = time.perf_counter()
    deadline = started + TOTAL_CAP_SECONDS
    rng = random.Random(SEED)
    bag = synthetic_bag()
    moments = finite_population_moments(bag)
    families = {}
    with PROGRESS.open("x", encoding="utf-8"):
        pass
    for family in ("aligned", "null", "interaction"):
        rows = []
        for replicate in range(REPLICATES):
            if time.perf_counter() >= deadline:
                raise TimeoutError("M827 preregistered 300-second execution cap reached")
            z_rows, point_rows = sample_worlds(rng, bag, moments, SCENARIOS)
            row = family_replicate(rng, family, z_rows, point_rows, moments)
            rows.append(row)
            with PROGRESS.open("a", encoding="utf-8") as stream:
                stream.write(json.dumps({"family": family, "replicate": replicate, "metrics": row}, sort_keys=True) + "\n")
        bootstrap_rng = random.Random(BOOTSTRAP_SEED + (0 if family == "aligned" else 1 if family == "null" else 2))
        fields = (
            "raw_regret", "treatment_regret", "regret_gain", "raw_gap_squared_error",
            "treatment_gap_squared_error", "gap_error_reduction", "raw_selected_optimal",
            "treatment_selected_optimal", "fixed_pick_matches_raw", "treatment_best_bias",
        )
        means_out = {
            key: sum(float(row[key]) for row in rows) / REPLICATES
            for key in fields
        }
        intervals = {
            key: bootstrap_interval([float(row[key]) for row in rows], bootstrap_rng)
            for key in ("regret_gain", "gap_error_reduction")
        }
        families[family] = {"replicates": REPLICATES, "means": means_out, "paired_bootstrap_95": intervals}
    return {
        "experiment": "M827",
        "status": "COMPLETE_SYNTHETIC_MECHANISM_DIAGNOSTIC",
        "seed": SEED,
        "bootstrap_seed": BOOTSTRAP_SEED,
        "replicates_per_family": REPLICATES,
        "scenarios_per_replicate": SCENARIOS,
        "actions": len(ACTION_MEANS),
        "ridge_penalty": RIDGE,
        "total_cap_seconds": TOTAL_CAP_SECONDS,
        "synthetic_tile_bag_counts": {"vowels": 42, "blanks": 2, "low_consonants": 40, "high_consonants": 16},
        "control_means": moments[0],
        "control_standard_deviations": moments[1],
        "families": families,
        "elapsed_seconds": time.perf_counter() - started,
        "interpretation_limit": "Synthetic estimator mechanism only; no Scrabble rollout distribution, playing strength, or promotion inference.",
    }


def preflight() -> None:
    bag = synthetic_bag()
    moments = finite_population_moments(bag)
    assert len(bag) == 100
    assert all(math.isfinite(x) and x > 0.0 for x in moments[1])
    tiny = ((1, 1, 0, 0), (0, 0, 1, 0), (2, 0, 0, 1), (3, 1, 0, 0), (1, 0, 0, 1))
    tiny_means, tiny_scales = finite_population_moments(tiny, sample_size=2)
    enumerated = [tuple(sum(tile[j] for tile in sample) for j in range(4)) for sample in itertools.combinations(tiny, 2)]
    for j in range(4):
        exact_mean = sum(row[j] for row in enumerated) / len(enumerated)
        exact_var = sum((row[j] - exact_mean) ** 2 for row in enumerated) / len(enumerated)
        assert abs(tiny_means[j] - exact_mean) < 1e-12
        assert abs(tiny_scales[j] ** 2 - exact_var) < 1e-12
    assert solve_linear([[2.0, 0.0], [0.0, 4.0]], [6.0, 8.0]) == [3.0, 2.0]
    z = [[-1.0, 0.0, 1.0, 0.5] for _ in range(SCENARIOS)]
    y = [[float(i) + 2.0 * row[0] for row in z] for i in range(12)]
    estimates = crossfit_estimates(y, z)
    assert len(estimates) == 12 and all(math.isfinite(x) for x in estimates)
    print(json.dumps({"experiment": "M827", "preflight": "PASS", "bag_tiles": len(bag), "arms": 12, "scenarios": SCENARIOS}, sort_keys=True))


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--preflight", action="store_true")
    args = parser.parse_args()
    if not PREREG.is_file():
        raise SystemExit("M827 preregistration missing")
    if args.preflight:
        preflight()
        return 0
    if any(path.exists() for path in (FREEZE, RESULT, PROGRESS, MANIFEST)):
        raise SystemExit("refusing to overwrite M827 artifacts")
    freeze = {
        "experiment": "M827",
        "frozen_before_evaluation": True,
        "preregistration_sha256": sha256(PREREG),
        "script_sha256": sha256(Path(__file__).resolve()),
        "seed": SEED,
        "bootstrap_seed": BOOTSTRAP_SEED,
        "replicates_per_family": REPLICATES,
        "scenarios_per_replicate": SCENARIOS,
        "actions": len(ACTION_MEANS),
        "ridge_penalty": RIDGE,
        "total_cap_seconds": TOTAL_CAP_SECONDS,
        "families": ["aligned", "null", "interaction"],
    }
    write_once(FREEZE, freeze)
    try:
        summary = run()
    except TimeoutError as exc:
        counts = {}
        with PROGRESS.open("r", encoding="utf-8") as stream:
            for line in stream:
                row = json.loads(line)
                counts[row["family"]] = counts.get(row["family"], 0) + 1
        summary = {
            "experiment": "M827",
            "status": "RESOURCE_STOP",
            "error": str(exc),
            "replicates_completed_by_family": counts,
            "evaluation_interpretable": False,
            "interpretation_limit": "Partial synthetic run only; no mechanism gate or algorithm conclusion.",
        }
        write_once(RESULT, summary)
        write_once(MANIFEST, artifact_manifest())
        return 2
    write_once(RESULT, summary)
    write_once(MANIFEST, artifact_manifest())
    print(json.dumps({"experiment": "M827", "status": "COMPLETE_SYNTHETIC_MECHANISM_DIAGNOSTIC", "result": str(RESULT.relative_to(ROOT))}, sort_keys=True))
    return 0


def artifact_manifest() -> dict:
    paths = (PREREG, Path(__file__).resolve(), FREEZE, PROGRESS, RESULT)
    files = []
    for path in paths:
        if path.is_file():
            files.append({"path": str(path.relative_to(ROOT)), "bytes": path.stat().st_size, "sha256": sha256(path)})
    return {"experiment": "M827", "generated_after_run": True, "files": files}


if __name__ == "__main__":
    raise SystemExit(main())
