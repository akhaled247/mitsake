"""Source-matched power/compute-savings calibration of move_stability."""
from __future__ import annotations

import hashlib
import json
import platform
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
VAULT = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
PREREG = VAULT / "M-624_move_stability_power_preregistration.md"
SOURCE_AUDIT = VAULT / "M-624_source_audit.md"
RUST_SOURCE = ROOT / "mitsake" / "scrabble_native" / "src" / "search.rs"
SCRIPT = Path(__file__).resolve()
FREEZE = VAULT / "M-624_power_implementation_freeze.json"
RESULTS = VAULT / "M-624_move_stability_power_results.json"
REPS = 100_000
ARMS = 12
ROUNDS = 16
PER_ROUND = 4
MAX_PER_ARM = ROUNDS * PER_ROUND
Z = 1.96
BASE_SEED = 62414001
GAPS = (0.25, 0.50, 1.00)
BATCH = 2000
CI_Z = 1.959963984540054


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_json(path: Path, payload: dict) -> None:
    temp = path.with_suffix(path.suffix + ".tmp")
    temp.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    temp.replace(path)


def leaders_last_tie(means: np.ndarray) -> np.ndarray:
    return ARMS - 1 - np.argmax(means[:, ::-1], axis=1)


def source_rule_one(samples: np.ndarray) -> int | None:
    """Mirror move_stability_clear_leader and return its first clear round."""
    if samples.shape != (ARMS, MAX_PER_ARM):
        raise ValueError(f"bad sample shape {samples.shape}")
    leaders: list[int] = []
    for round_index in range(ROUNDS):
        n = (round_index + 1) * PER_ROUND
        values = samples[:, :n]
        means = values.mean(axis=1)
        leader = ARMS - 1 - int(np.argmax(means[::-1]))
        leaders.append(leader)
        if round_index < 3:
            continue
        if leaders[-3:] != [leader, leader, leader]:
            continue
        runner_means = means.copy()
        runner_means[leader] = -np.inf
        runner = ARMS - 1 - int(np.argmax(runner_means[::-1]))
        se = np.sqrt(values[leader].var(ddof=1) / n + values[runner].var(ddof=1) / n)
        if means[leader] - means[runner] > Z * se:
            return round_index + 1
    return None


def verify_rule() -> None:
    if (ARMS, ROUNDS, PER_ROUND, MAX_PER_ARM) != (12, 16, 4, 64):
        raise AssertionError("frozen source schedule drift")
    tied = np.zeros((ARMS, MAX_PER_ARM), dtype=np.float64)
    if source_rule_one(tied) is not None:
        raise AssertionError("equal zero-variance arms must not clear")
    if leaders_last_tie(np.zeros((1, ARMS), dtype=np.float64))[0] != ARMS - 1:
        raise AssertionError("Rust last-on-tie behavior mismatch")
    separated = np.zeros((ARMS, MAX_PER_ARM), dtype=np.float64)
    separated[0] = 1.0
    if source_rule_one(separated) != 4:
        raise AssertionError("source rule should clear at first eligible round")
    sample = np.random.default_rng(991).normal(size=(ARMS, MAX_PER_ARM))
    if source_rule_one(sample) != source_rule_one(sample.copy()):
        raise AssertionError("source rule deterministic replay failed")


def wilson(successes: int, trials: int) -> list[float]:
    if trials <= 0:
        return [0.0, 1.0]
    p = successes / trials
    z2 = CI_Z * CI_Z
    denominator = 1.0 + z2 / trials
    center = (p + z2 / (2.0 * trials)) / denominator
    radius = CI_Z * np.sqrt(p * (1.0 - p) / trials + z2 / (4.0 * trials * trials)) / denominator
    return [max(0.0, float(center - radius)), min(1.0, float(center + radius))]


def simulate_gap(gap: float, seed: int) -> dict:
    started = time.perf_counter()
    rng = np.random.default_rng(seed)
    early_stops = 0
    early_wrong = 0
    wrong_final = 0
    wrong_fixed = 0
    total_samples_per_arm = 0.0
    stops_by_round = np.zeros(ROUNDS + 1, dtype=np.int64)
    completed = 0
    means_true = np.zeros(ARMS, dtype=np.float64)
    means_true[0] = gap
    plus_probability = (1.0 + means_true) / 2.0

    while completed < REPS:
        batch = min(BATCH, REPS - completed)
        uniforms = rng.random((batch, ARMS, MAX_PER_ARM), dtype=np.float32)
        samples = np.where(uniforms < plus_probability[None, :, None], 1.0, -1.0).astype(np.float32)
        round_means: list[np.ndarray] = []
        round_vars: list[np.ndarray] = []
        round_leaders: list[np.ndarray] = []
        for round_index in range(ROUNDS):
            n = (round_index + 1) * PER_ROUND
            current = samples[:, :, :n]
            means = current.mean(axis=2)
            variances = current.var(axis=2, ddof=1)
            round_means.append(means)
            round_vars.append(variances)
            round_leaders.append(ARMS - 1 - np.argmax(means[:, ::-1], axis=1))

        stopped = np.zeros(batch, dtype=bool)
        stop_round = np.zeros(batch, dtype=np.int8)
        stop_leader = np.full(batch, -1, dtype=np.int8)
        for round_index in range(3, ROUNDS):
            leaders = round_leaders[round_index]
            stable = (
                (leaders == round_leaders[round_index - 1])
                & (round_leaders[round_index - 1] == round_leaders[round_index - 2])
            )
            means = round_means[round_index]
            variances = round_vars[round_index]
            rows = np.arange(batch)
            leader_mean = means[rows, leaders]
            runner_means = means.copy()
            runner_means[rows, leaders] = -np.inf
            runners = ARMS - 1 - np.argmax(runner_means[:, ::-1], axis=1)
            gap_values = leader_mean - means[rows, runners]
            n = (round_index + 1) * PER_ROUND
            se = np.sqrt(variances[rows, leaders] / n + variances[rows, runners] / n)
            clear = stable & (gap_values > Z * se) & ~stopped
            stop_round[clear] = round_index + 1
            stop_leader[clear] = leaders[clear]
            stopped |= clear
            stops_by_round[round_index + 1] += int(clear.sum())

        final_leaders = round_leaders[-1]
        final_choice = np.where(stopped, stop_leader, final_leaders)
        early_stops += int(stopped.sum())
        early_wrong += int((stopped & (stop_leader != 0)).sum())
        wrong_final += int((final_choice != 0).sum())
        wrong_fixed += int((final_leaders != 0).sum())
        total_samples_per_arm += float(np.where(stopped, stop_round * PER_ROUND, MAX_PER_ARM).sum())
        completed += batch

    conditional_ci = wilson(early_wrong, early_stops)
    early_rate = early_stops / REPS
    mean_samples = total_samples_per_arm / REPS
    useful = early_rate >= 0.25 and mean_samples <= 48.0 and conditional_ci[1] <= 0.05
    return {
        "gap": gap,
        "seed": seed,
        "replicates": REPS,
        "early_stops": early_stops,
        "early_stop_rate": early_rate,
        "mean_samples_per_arm": mean_samples,
        "mean_compute_fraction": mean_samples / MAX_PER_ARM,
        "early_wrong_leader_count": early_wrong,
        "conditional_early_wrong_rate": early_wrong / early_stops if early_stops else None,
        "conditional_early_wrong_wilson95": conditional_ci,
        "unconditional_wrong_early_stop_rate": early_wrong / REPS,
        "overall_wrong_final_count": wrong_final,
        "overall_wrong_final_rate": wrong_final / REPS,
        "overall_wrong_final_wilson95": wilson(wrong_final, REPS),
        "fixed_budget_wrong_count": wrong_fixed,
        "fixed_budget_wrong_rate": wrong_fixed / REPS,
        "fixed_budget_wrong_wilson95": wilson(wrong_fixed, REPS),
        "stops_by_round": {str(i): int(stops_by_round[i]) for i in range(1, ROUNDS + 1) if stops_by_round[i]},
        "meets_usefulness_conditions": useful,
        "elapsed_seconds": round(time.perf_counter() - started, 3),
    }


def build_freeze() -> dict:
    return {
        "experiment_id": "M-624",
        "status": "FROZEN_BEFORE_SIMULATION",
        "preregistration_sha256": digest(PREREG),
        "source_audit_sha256": digest(SOURCE_AUDIT),
        "simulator_sha256": digest(SCRIPT),
        "rust_search_source_sha256": digest(RUST_SOURCE),
        "python": sys.version,
        "platform": platform.platform(),
        "numpy": np.__version__,
        "replicates_per_gap": REPS,
        "gaps": list(GAPS),
        "seeds": [BASE_SEED + i for i in range(len(GAPS))],
        "batch_size": BATCH,
        "source_schedule": {"arms": ARMS, "rounds": ROUNDS, "samples_per_arm_per_round": PER_ROUND,
                            "max_samples_per_arm": MAX_PER_ARM, "min_check_round": 4,
                            "leader_streak": 3, "z": Z, "tie_break": "last"},
        "preflight": "PASS",
    }


def main() -> None:
    if len(sys.argv) != 2 or sys.argv[1] not in {"freeze", "run"}:
        raise SystemExit("usage: m624_move_stability_power.py freeze|run")
    verify_rule()
    manifest = build_freeze()
    if sys.argv[1] == "freeze":
        if FREEZE.exists():
            raise SystemExit("refusing to overwrite M624 freeze")
        write_json(FREEZE, manifest)
        print(json.dumps({"status": manifest["status"], "freeze": str(FREEZE), "preflight": "PASS"}))
        return
    frozen = json.loads(FREEZE.read_text(encoding="utf-8"))
    if manifest != frozen:
        raise SystemExit("M624 source/runtime freeze mismatch; no simulation run")
    if RESULTS.exists():
        raise SystemExit("refusing to overwrite M624 results")
    started = time.perf_counter()
    results = [simulate_gap(gap, BASE_SEED + i) for i, gap in enumerate(GAPS)]
    useful = sum(row["meets_usefulness_conditions"] for row in results)
    status = "USEFULNESS_GATE_PASSED" if useful >= 2 else "USEFULNESS_GATE_FAILED"
    payload = {
        "experiment_id": "M-624",
        "status": status,
        "freeze_sha256": digest(FREEZE),
        "useful_gap_regimes": useful,
        "required_useful_gap_regimes": 2,
        "any_gap_conditional_error_upper_over_5pct": any(row["conditional_early_wrong_wilson95"][1] > 0.05 for row in results),
        "results": results,
        "total_elapsed_seconds": round(time.perf_counter() - started, 3),
        "scope": "synthetic bounded IID power and compute-savings diagnostic only",
    }
    write_json(RESULTS, payload)
    print(json.dumps({"status": status, "useful_gap_regimes": useful,
                      "total_elapsed_seconds": payload["total_elapsed_seconds"],
                      "output": str(RESULTS)}, indent=2))


if __name__ == "__main__":
    main()
