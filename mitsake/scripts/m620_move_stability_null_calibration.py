"""M620 source-matched null calibration for Rust move-stability stopping."""
from __future__ import annotations

import hashlib
import json
import math
import platform
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
VAULT = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
FREEZE = VAULT / "M-620_corrected_implementation_freeze.json"
RESULTS = VAULT / "M-620_null_calibration_corrected_results.json"
SCRIPT = Path(__file__).resolve()
RUST_SOURCE = ROOT / "mitsake" / "scrabble_native" / "src" / "search.rs"
REPS = 100_000
ARMS = 12
ROUNDS = 16
PER_ROUND = 4
Z = 1.96
SEED = 62014001
CI_Z = 1.959963984540054


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_json(path: Path, payload: dict) -> None:
    temp = path.with_suffix(path.suffix + ".tmp")
    temp.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    temp.replace(path)


def clear_leader(completed_leaders: list[int], values: np.ndarray) -> int | None:
    """Mirror move_stability_clear_leader in search.rs, for one replicate."""
    if len(completed_leaders) < 4 or values.shape[0] < 2:
        return None
    n = values.shape[1]
    if n < 2:
        return None
    means = values.mean(axis=1)
    # Rust Iterator::max_by keeps the last item on equal values.
    leader = len(means) - 1 - int(np.argmax(means[::-1]))
    if completed_leaders[-3:] != [leader, leader, leader]:
        return None
    remaining = means.copy()
    remaining[leader] = -np.inf
    runner = int(np.argmax(remaining))
    leader_var = float(values[leader].var(ddof=1))
    runner_var = float(values[runner].var(ddof=1))
    se = math.sqrt(leader_var / n + runner_var / n)
    return leader if means[leader] - means[runner] > Z * se else None


def source_rule_one(samples: np.ndarray) -> int | None:
    """Return the first clear leader index for shape (arms, 64)."""
    if samples.shape != (ARMS, ROUNDS * PER_ROUND):
        raise ValueError(f"bad sample shape {samples.shape}")
    leaders: list[int] = []
    for round_index in range(ROUNDS):
        n = (round_index + 1) * PER_ROUND
        current = samples[:, :n]
        means = current.mean(axis=1)
        leader = ARMS - 1 - int(np.argmax(means[::-1]))
        leaders.append(leader)
        if clear_leader(leaders, current) is not None:
            return round_index + 1
    return None


def verify_rule() -> None:
    if ARMS != 12 or ROUNDS * PER_ROUND != 64 or ROUNDS != 16:
        raise AssertionError("court schedule drift")
    tied = np.zeros((ARMS, 64), dtype=float)
    if source_rule_one(tied) is not None:
        raise AssertionError("zero-variance tie must not clear")
    separated = np.zeros((ARMS, 64), dtype=float)
    separated[0] = 10.0
    if source_rule_one(separated) != 4:
        raise AssertionError("source-like clear fixture mismatch")
    first = source_rule_one(np.random.default_rng(991).normal(size=(ARMS, 64)))
    second = source_rule_one(np.random.default_rng(991).normal(size=(ARMS, 64)))
    if first != second:
        raise AssertionError("deterministic fixture repeatability failed")


def wilson(successes: int, trials: int) -> tuple[float, float]:
    p = successes / trials
    z2 = CI_Z * CI_Z
    denominator = 1.0 + z2 / trials
    center = (p + z2 / (2.0 * trials)) / denominator
    radius = CI_Z * math.sqrt(p * (1.0 - p) / trials + z2 / (4.0 * trials * trials)) / denominator
    return max(0.0, center - radius), min(1.0, center + radius)


def simulate(name: str, seed: int) -> dict:
    started = time.perf_counter()
    rng = np.random.default_rng(seed)
    false_clears = 0
    stop_rounds = np.zeros(ROUNDS + 1, dtype=np.int64)
    batch_size = 2000
    completed = 0
    while completed < REPS:
        batch = min(batch_size, REPS - completed)
        if name == "rademacher":
            uniforms = rng.integers(0, 2, size=(batch, ARMS, ROUNDS * PER_ROUND), dtype=np.int8)
            x = uniforms.astype(np.float32) * 2.0 - 1.0
        elif name == "skew_two_point":
            uniforms = rng.random((batch, ARMS, ROUNDS * PER_ROUND), dtype=np.float32)
            x = np.where(uniforms < 0.1, 3.0, -1.0 / 3.0).astype(np.float32)
        else:
            raise ValueError(name)

        means_by_round: list[np.ndarray] = []
        vars_by_round: list[np.ndarray] = []
        leaders_by_round: list[np.ndarray] = []
        for round_index in range(ROUNDS):
            n = (round_index + 1) * PER_ROUND
            values = x[:, :, :n]
            means = values.mean(axis=2)
            variances = values.var(axis=2, ddof=1)
            leaders = ARMS - 1 - np.argmax(means[:, ::-1], axis=1)
            means_by_round.append(means)
            vars_by_round.append(variances)
            leaders_by_round.append(leaders)

        stopped = np.zeros(batch, dtype=bool)
        for round_index in range(3, ROUNDS):
            leader = leaders_by_round[round_index]
            if round_index >= 2:
                stable = (
                    (leaders_by_round[round_index] == leaders_by_round[round_index - 1])
                    & (leaders_by_round[round_index - 1] == leaders_by_round[round_index - 2])
                )
            else:
                stable = np.zeros(batch, dtype=bool)
            means = means_by_round[round_index]
            vars_ = vars_by_round[round_index]
            rows = np.arange(batch)
            leader_mean = means[rows, leader]
            leader_var = vars_[rows, leader]
            second_means = means.copy()
            second_means[rows, leader] = -np.inf
            runner = ARMS - 1 - np.argmax(second_means[:, ::-1], axis=1)
            runner_mean = means[rows, runner]
            runner_var = vars_[rows, runner]
            n = (round_index + 1) * PER_ROUND
            se = np.sqrt(leader_var / n + runner_var / n)
            clear = stable & ((leader_mean - runner_mean) > Z * se) & ~stopped
            newly_stopped = int(clear.sum())
            if newly_stopped:
                stop_rounds[round_index + 1] += newly_stopped
                stopped |= clear
        false_clears += int(stopped.sum())
        completed += batch

    low, high = wilson(false_clears, REPS)
    return {
        "distribution": name,
        "seed": seed,
        "replicates": REPS,
        "false_superiority_declarations": false_clears,
        "false_declaration_rate": false_clears / REPS,
        "wilson_95": [low, high],
        "stops_by_round": {str(i): int(stop_rounds[i]) for i in range(1, ROUNDS + 1) if stop_rounds[i]},
        "elapsed_seconds": round(time.perf_counter() - started, 3),
    }


def main() -> None:
    verify_rule()
    freeze = {
        "experiment_id": "M-620",
        "status": "FROZEN_BEFORE_SIMULATION",
        "correction_of": "M-620_implementation_freeze.json",
        "original_results_invalidated": "M-620_null_calibration_results.json",
        "script_sha256": digest(SCRIPT),
        "rust_source_sha256": digest(RUST_SOURCE),
        "preregistration_sha256": digest(VAULT / "M-620_move_stability_null_calibration_preregistration.md"),
        "external_audit_sha256": digest(VAULT / "M-620_external_research_audit.md"),
        "python": platform.python_version(),
        "numpy": np.__version__,
        "replicates_per_distribution": REPS,
        "arms": ARMS,
        "rounds": ROUNDS,
        "trials_per_arm_per_round": PER_ROUND,
        "primary_seed": SEED,
        "rule_fixture_checks": "PASS",
    }
    write_json(FREEZE, freeze)
    start = time.perf_counter()
    results = [simulate("rademacher", SEED), simulate("skew_two_point", SEED + 1)]
    failures = [r for r in results if r["wilson_95"][0] > 0.05]
    no_failures = all(r["wilson_95"][1] <= 0.05 for r in results)
    status = "CALIBRATION_FAILURE_SUPPORTED" if failures else "NO_MATERIAL_FAILURE_IN_TESTED_LAWS" if no_failures else "INCONCLUSIVE"
    payload = {
        "experiment_id": "M-620",
        "status": status,
        "freeze_sha256": digest(FREEZE),
        "rule": "source-matched 12-arm, 16-round, 4-observations/arm/round; three matching leaders; nominal 1.96 independent-arm SE gap",
        "results": results,
        "total_elapsed_seconds": round(time.perf_counter() - start, 3),
        "scope": "synthetic null calibration only; no Scrabble move-quality or strength inference",
    }
    write_json(RESULTS, payload)
    print(json.dumps({"status": status, "results": results, "output": str(RESULTS)}, indent=2))


if __name__ == "__main__":
    main()
