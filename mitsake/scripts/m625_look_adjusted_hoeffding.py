"""M625 finite-horizon simultaneous Hoeffding leader certificate simulation."""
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
PREREG = VAULT / "M-625_look_adjusted_hoeffding_preregistration.md"
SOURCE_AUDIT = VAULT / "M-625_source_audit.md"
RUST_SOURCE = ROOT / "mitsake" / "scrabble_native" / "src" / "search.rs"
M624_SCRIPT = ROOT / "mitsake" / "scripts" / "m624_move_stability_power.py"
SCRIPT = Path(__file__).resolve()
FREEZE = VAULT / "M-625_power_implementation_freeze.json"
RESULTS = VAULT / "M-625_look_adjusted_hoeffding_results.json"
REPS = 100_000
ARMS = 12
ROUNDS = 16
PER_ROUND = 4
MAX_PER_ARM = 64
LOOKS = 13
ALPHA = 0.025
BASE_SEED = 62514001
GAPS = (0.25, 0.50, 1.00)
BATCH = 2000
CI_Z = 1.959963984540054


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_json(path: Path, payload: dict) -> None:
    temp = path.with_suffix(path.suffix + ".tmp")
    temp.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    temp.replace(path)


def last_tie_leader(means: np.ndarray) -> np.ndarray:
    return ARMS - 1 - np.argmax(means[:, ::-1], axis=1)


def radius(n: int) -> float:
    return float(np.sqrt(2.0 * np.log(2.0 * ARMS * LOOKS / ALPHA) / n))


def hoeffding_stop(samples: np.ndarray) -> int | None:
    if samples.shape != (ARMS, MAX_PER_ARM):
        raise ValueError(f"bad sample shape {samples.shape}")
    for round_index in range(3, ROUNDS):
        n = (round_index + 1) * PER_ROUND
        means = samples[:, :n].mean(axis=1)
        leader = ARMS - 1 - int(np.argmax(means[::-1]))
        runner_upper = means.copy() + radius(n)
        runner_upper[leader] = -np.inf
        if means[leader] - radius(n) > runner_upper.max():
            return round_index + 1
    return None


def verify_candidate() -> None:
    if (ARMS, ROUNDS, PER_ROUND, LOOKS, MAX_PER_ARM) != (12, 16, 4, 13, 64):
        raise AssertionError("registered schedule mismatch")
    if abs(radius(16) - np.sqrt(2.0 * np.log(2 * 12 * 13 / 0.025) / 16)) > 1e-15:
        raise AssertionError("look-adjusted Hoeffding radius mismatch")
    tied = np.zeros((ARMS, MAX_PER_ARM), dtype=np.float64)
    if hoeffding_stop(tied) is not None:
        raise AssertionError("equal arms must not certify")
    separated = np.tile(np.asarray([-1.0] * ARMS)[:, None], (1, MAX_PER_ARM))
    separated[0] = 1.0
    stopped = hoeffding_stop(separated)
    if stopped is None or stopped < 4:
        raise AssertionError("strictly separated fixture failed to certify at an eligible look")
    if last_tie_leader(np.zeros((1, ARMS)))[0] != ARMS - 1:
        raise AssertionError("last-on-tie behavior mismatch")
    sample = np.random.default_rng(992).normal(size=(ARMS, MAX_PER_ARM))
    if hoeffding_stop(sample) != hoeffding_stop(sample.copy()):
        raise AssertionError("deterministic candidate replay mismatch")


def wilson(successes: int, trials: int) -> list[float]:
    if trials <= 0:
        return [0.0, 1.0]
    p = successes / trials
    z2 = CI_Z * CI_Z
    denominator = 1.0 + z2 / trials
    center = (p + z2 / (2.0 * trials)) / denominator
    half = CI_Z * np.sqrt(p * (1.0 - p) / trials + z2 / (4.0 * trials * trials)) / denominator
    return [max(0.0, float(center - half)), min(1.0, float(center + half))]


def simulate_gap(gap: float, seed: int) -> dict:
    started = time.perf_counter()
    rng = np.random.default_rng(seed)
    means_true = np.zeros(ARMS, dtype=np.float64)
    means_true[0] = gap
    plus_probability = (1.0 + means_true) / 2.0
    stop_counts = {"hoeffding": 0, "move_stability": 0}
    wrong_stop = {"hoeffding": 0, "move_stability": 0}
    wrong_final = {"hoeffding": 0, "move_stability": 0, "fixed": 0}
    sample_totals = {"hoeffding": 0, "move_stability": 0}
    round_counts = {name: np.zeros(ROUNDS + 1, dtype=np.int64) for name in stop_counts}
    completed = 0

    while completed < REPS:
        batch = min(BATCH, REPS - completed)
        uniforms = rng.random((batch, ARMS, MAX_PER_ARM), dtype=np.float32)
        values = np.where(uniforms < plus_probability[None, :, None], 1.0, -1.0).astype(np.float32)
        leader_by_round: list[np.ndarray] = []
        means_by_round: list[np.ndarray] = []
        variances_by_round: list[np.ndarray] = []
        for round_index in range(ROUNDS):
            n = (round_index + 1) * PER_ROUND
            prefix = values[:, :, :n]
            round_means = prefix.mean(axis=2)
            means_by_round.append(round_means)
            variances_by_round.append(prefix.var(axis=2, ddof=1))
            leader_by_round.append(ARMS - 1 - np.argmax(round_means[:, ::-1], axis=1))

        stop_rounds = {name: np.zeros(batch, dtype=np.int8) for name in stop_counts}
        selected = {name: np.full(batch, -1, dtype=np.int8) for name in stop_counts}
        stopped = {name: np.zeros(batch, dtype=bool) for name in stop_counts}
        for round_index in range(3, ROUNDS):
            n = (round_index + 1) * PER_ROUND
            means = means_by_round[round_index]
            leaders = leader_by_round[round_index]
            rows = np.arange(batch)

            # Treatment: simultaneous, look-adjusted bounded intervals.
            rad = radius(n)
            runner_uppers = means + rad
            runner_uppers[rows, leaders] = -np.inf
            certify = (means[rows, leaders] - rad > runner_uppers.max(axis=1)) & ~stopped["hoeffding"]
            stop_rounds["hoeffding"][certify] = round_index + 1
            selected["hoeffding"][certify] = leaders[certify]
            stopped["hoeffding"] |= certify
            round_counts["hoeffding"][round_index + 1] += int(certify.sum())

            # Frozen M624 source-matched comparator.
            stable = (
                (leaders == leader_by_round[round_index - 1])
                & (leader_by_round[round_index - 1] == leader_by_round[round_index - 2])
            )
            runner_means = means.copy()
            runner_means[rows, leaders] = -np.inf
            runners = ARMS - 1 - np.argmax(runner_means[:, ::-1], axis=1)
            se = np.sqrt(
                variances_by_round[round_index][rows, leaders] / n
                + variances_by_round[round_index][rows, runners] / n
            )
            clear = stable & ((means[rows, leaders] - means[rows, runners]) > 1.96 * se) & ~stopped["move_stability"]
            stop_rounds["move_stability"][clear] = round_index + 1
            selected["move_stability"][clear] = leaders[clear]
            stopped["move_stability"] |= clear
            round_counts["move_stability"][round_index + 1] += int(clear.sum())

        fixed_choice = leader_by_round[-1]
        for name in stop_counts:
            final_choice = np.where(stopped[name], selected[name], fixed_choice)
            stop_n = int(stopped[name].sum())
            wrong_count = int((stopped[name] & (selected[name] != 0)).sum())
            stop_counts[name] += stop_n
            wrong_stop[name] += wrong_count
            wrong_final[name] += int((final_choice != 0).sum())
            sample_totals[name] += int(np.where(stopped[name], stop_rounds[name] * PER_ROUND, MAX_PER_ARM).sum())
        wrong_final["fixed"] += int((fixed_choice != 0).sum())
        completed += batch

    result_methods = {}
    for name in stop_counts:
        stops = stop_counts[name]
        errors = wrong_stop[name]
        mean_samples = sample_totals[name] / REPS
        result_methods[name] = {
            "early_stops": stops,
            "early_stop_rate": stops / REPS,
            "mean_samples_per_arm": mean_samples,
            "mean_compute_fraction": mean_samples / MAX_PER_ARM,
            "wrong_early_certificates": errors,
            "conditional_wrong_certificate_rate": errors / stops if stops else None,
            "conditional_wrong_certificate_wilson95": wilson(errors, stops),
            "unconditional_wrong_certificate_rate": errors / REPS,
            "unconditional_wrong_certificate_wilson95": wilson(errors, REPS),
            "overall_wrong_final_rate": wrong_final[name] / REPS,
            "overall_wrong_final_wilson95": wilson(wrong_final[name], REPS),
            "stops_by_round": {str(i): int(round_counts[name][i]) for i in range(1, ROUNDS + 1) if round_counts[name][i]},
        }
    candidate = result_methods["hoeffding"]
    candidate["meets_gap_gate"] = (
        candidate["early_stop_rate"] >= 0.25
        and candidate["mean_samples_per_arm"] <= 48.0
        and candidate["conditional_wrong_certificate_wilson95"][1] <= 0.05
    )
    return {
        "gap": gap,
        "seed": seed,
        "replicates": REPS,
        "methods": result_methods,
        "fixed_budget": {
            "wrong_selection_count": wrong_final["fixed"],
            "wrong_selection_rate": wrong_final["fixed"] / REPS,
            "wrong_selection_wilson95": wilson(wrong_final["fixed"], REPS),
        },
        "candidate_meets_gap_gate": candidate["meets_gap_gate"],
        "elapsed_seconds": round(time.perf_counter() - started, 3),
    }


def build_freeze() -> dict:
    return {
        "experiment_id": "M-625",
        "status": "FROZEN_BEFORE_SIMULATION",
        "preregistration_sha256": digest(PREREG),
        "source_audit_sha256": digest(SOURCE_AUDIT),
        "simulator_sha256": digest(SCRIPT),
        "m624_comparator_sha256": digest(M624_SCRIPT),
        "rust_search_source_sha256": digest(RUST_SOURCE),
        "python": sys.version,
        "platform": platform.platform(),
        "numpy": np.__version__,
        "replicates_per_gap": REPS,
        "gaps": list(GAPS),
        "seeds": [BASE_SEED + i for i in range(len(GAPS))],
        "batch_size": BATCH,
        "candidate": {"alpha": ALPHA, "arms": ARMS, "looks": LOOKS,
                      "radius": "sqrt(2*ln(2*K*L/alpha)/n)", "range": [-1, 1],
                      "decision": "leader LCB strictly exceeds all rival UCBs"},
        "preflight": "PASS",
    }


def main() -> None:
    if len(sys.argv) != 2 or sys.argv[1] not in {"freeze", "run"}:
        raise SystemExit("usage: m625_look_adjusted_hoeffding.py freeze|run")
    verify_candidate()
    manifest = build_freeze()
    if sys.argv[1] == "freeze":
        if FREEZE.exists():
            raise SystemExit("refusing to overwrite M625 freeze")
        write_json(FREEZE, manifest)
        print(json.dumps({"status": manifest["status"], "freeze": str(FREEZE), "preflight": "PASS"}))
        return
    frozen = json.loads(FREEZE.read_text(encoding="utf-8"))
    if manifest != frozen:
        raise SystemExit("M625 source/runtime freeze mismatch; no simulation run")
    if RESULTS.exists():
        raise SystemExit("refusing to overwrite M625 results")
    started = time.perf_counter()
    results = [simulate_gap(gap, BASE_SEED + i) for i, gap in enumerate(GAPS)]
    useful = sum(row["candidate_meets_gap_gate"] for row in results)
    payload = {
        "experiment_id": "M-625",
        "status": "USEFULNESS_GATE_PASSED" if useful >= 2 else "USEFULNESS_GATE_FAILED",
        "freeze_sha256": digest(FREEZE),
        "useful_gap_regimes": useful,
        "required_useful_gap_regimes": 2,
        "results": results,
        "total_elapsed_seconds": round(time.perf_counter() - started, 3),
        "scope": "synthetic bounded IID diagnostic; no engine strength inference",
    }
    write_json(RESULTS, payload)
    print(json.dumps({"status": payload["status"], "useful_gap_regimes": useful,
                      "total_elapsed_seconds": payload["total_elapsed_seconds"],
                      "output": str(RESULTS)}, indent=2))


if __name__ == "__main__":
    main()
