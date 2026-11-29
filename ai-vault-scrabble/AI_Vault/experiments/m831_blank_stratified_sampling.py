"""M831 synthetic test of exact blank-count stratification."""
from __future__ import annotations

import hashlib
import itertools
import json
import math
import random
import statistics
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
MITSAKE = REPO / "mitsake"
sys.path.insert(0, str(MITSAKE))
EXP = Path(__file__).resolve().parent
PREREG = EXP / "M-831_blank_stratified_sampling_preregistration.md"
FREEZE = EXP / "M-831_source_freeze_v02.json"
PROGRESS = EXP / "M-831_progress.jsonl"
RESULT = EXP / "M-831_results.json"
TELEMETRY = EXP / "M-831_run_telemetry.json"
MANIFEST = EXP / "M-831_manifest.json"
SEED = 83101
BOOTSTRAP_SEED = 83102
REPLICATES = 5_000
WORLDS = 64
BOOTSTRAPS = 2_000
CAP_SECONDS = 300.0
ACTION_MEANS = (0.50, 0.30, 0.22, 0.16, 0.10, 0.04, 0.00, -0.05, -0.10, -0.15, -0.20, -0.25)


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def canonical(value) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"),
                                  ensure_ascii=True, allow_nan=False).encode("ascii")).hexdigest()


def atomic(path: Path, value) -> None:
    temp = path.with_name(path.name + f".{__import__('os').getpid()}.tmp")
    temp.write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n",
                    encoding="utf-8")
    temp.replace(path)


def tile_bag() -> list[str]:
    from scrabble_engine.tiles import DISTRIBUTION
    return [tile for tile, count in sorted(DISTRIBUTION.items()) for _ in range(count)]


def exact_stratum_probabilities(bag: list[str], rack_size: int = 7) -> dict[int, float]:
    blanks = sum(tile == "?" for tile in bag)
    nonblanks = len(bag) - blanks
    denominator = math.comb(len(bag), rack_size)
    probs = {}
    for h in range(min(blanks, rack_size) + 1):
        other = rack_size - h
        if other <= nonblanks:
            numerator = math.comb(blanks, h) * math.comb(nonblanks, other)
            if numerator:
                probs[h] = numerator / denominator
    return probs


def allocate_counts(probabilities: dict[int, float], total: int = WORLDS) -> dict[int, int]:
    """One per nonempty stratum, then largest remainder over the remaining budget."""
    if len(probabilities) > total:
        raise ValueError("budget smaller than number of nonempty strata")
    remaining = total - len(probabilities)
    quotas = {h: remaining * p for h, p in probabilities.items()}
    counts = {h: 1 + math.floor(q) for h, q in quotas.items()}
    left = total - sum(counts.values())
    order = sorted(probabilities, key=lambda h: (-(quotas[h] - math.floor(quotas[h])), h))
    for h in order[:left]:
        counts[h] += 1
    if sum(counts.values()) != total or any(counts[h] < 1 for h in probabilities):
        raise AssertionError("stratum allocation failed conservation")
    return counts


def rack_features(rack: list[str]) -> tuple[int, int]:
    blanks = sum(tile == "?" for tile in rack)
    vowels = sum(tile in "AEIOU" for tile in rack if tile != "?")
    return blanks, vowels


def sample_conditional(bag: list[str], h: int, rack_size: int, rng: random.Random) -> list[str]:
    blank_pool = [tile for tile in bag if tile == "?"]
    other_pool = [tile for tile in bag if tile != "?"]
    return rng.sample(blank_pool, h) + rng.sample(other_pool, rack_size - h)


def sample_worlds(bag: list[str], probabilities: dict[int, float],
                  counts: dict[int, int], rng: random.Random):
    control = [rng.sample(bag, 7) for _ in range(WORLDS)]
    treatment = []
    for h in sorted(probabilities):
        treatment.extend(sample_conditional(bag, h, 7, rng) for _ in range(counts[h]))
    rng.shuffle(treatment)
    return control, treatment


def exact_interaction_mean(bag: list[str], probabilities: dict[int, float], rack_size: int = 7) -> float:
    blanks = sum(x == "?" for x in bag)
    other_count = len(bag) - blanks
    vowels = sum(x in "AEIOU" for x in bag if x != "?")
    if other_count == 0:
        return 0.0
    return sum(p * h * (rack_size - h) * vowels / other_count for h, p in probabilities.items())


def exact_small_bag_check() -> dict:
    bag = ["?", "?", "A", "E", "I", "B", "C", "D"]
    rack_size = 3
    probs = exact_stratum_probabilities(bag, rack_size)
    enumerated = {}
    combos = list(itertools.combinations(range(len(bag)), rack_size))
    for indices in combos:
        h = sum(bag[i] == "?" for i in indices)
        enumerated[h] = enumerated.get(h, 0) + 1 / len(combos)
    if set(probs) != set(enumerated) or any(abs(probs[h] - enumerated[h]) > 1e-12 for h in probs):
        raise AssertionError("hypergeometric probabilities differ from enumeration")
    weighted_mean = sum(p * h for h, p in probs.items())
    enum_mean = sum(sum(bag[i] == "?" for i in c) for c in combos) / len(combos)
    if abs(weighted_mean - enum_mean) > 1e-12:
        raise AssertionError("weighted exact stratum expectation differs from enumeration")
    rng = random.Random(83100)
    for h in probs:
        for _ in range(100):
            if rack_features(sample_conditional(bag, h, rack_size, rng))[0] != h:
                raise AssertionError("conditional rack sampler emitted wrong blank count")
    return {"probabilities": probs, "brute_force_probabilities": enumerated,
            "weighted_blank_mean": weighted_mean, "enumeration_pass": True,
            "conditional_sampler_pass": True}


def family_replicate(rng: random.Random, family: str, bag: list[str], probs: dict[int, float],
                     counts: dict[int, int]) -> dict:
    beta = [rng.uniform(-4.0, 4.0) for _ in ACTION_MEANS]
    gamma = [rng.uniform(-2.0, 2.0) for _ in ACTION_MEANS]
    control_worlds, treatment_worlds = sample_worlds(bag, probs, counts, rng)
    # Shared residuals pair the two sampling designs while preserving the marginal noise law.
    common_noise = [[rng.gauss(0.0, 2.0) for _ in ACTION_MEANS] for _ in range(WORLDS)]
    mean_h = sum(h * p for h, p in probs.items())
    mean_hv = exact_interaction_mean(bag, probs)

    def evaluate(worlds):
        values = [[] for _ in ACTION_MEANS]
        for wi, rack in enumerate(worlds):
            h, vowels = rack_features(rack)
            for action, base in enumerate(ACTION_MEANS):
                signal = 0.0
                if family != "null":
                    signal += beta[action] * (h - mean_h)
                if family == "misspecified":
                    signal += gamma[action] * (h * vowels - mean_hv)
                values[action].append(base + signal + common_noise[wi][action])
        return values

    control_values = evaluate(control_worlds)
    treatment_values = evaluate(treatment_worlds)
    control_est = [statistics.fmean(row) for row in control_values]
    treatment_est = [
        sum(probs[h] * statistics.fmean(
            vals for vals, rack in zip(treatment_values[action], treatment_worlds)
            if rack_features(rack)[0] == h) for h in probs)
        for action in range(len(ACTION_MEANS))
    ]
    best = max(range(len(ACTION_MEANS)), key=lambda i: (ACTION_MEANS[i], -i))
    control_pick = max(range(len(control_est)), key=lambda i: (control_est[i], -i))
    treatment_pick = max(range(len(treatment_est)), key=lambda i: (treatment_est[i], -i))
    control_regret = ACTION_MEANS[best] - ACTION_MEANS[control_pick]
    treatment_regret = ACTION_MEANS[best] - ACTION_MEANS[treatment_pick]
    control_gap = ((control_est[0] - control_est[1]) - (ACTION_MEANS[0] - ACTION_MEANS[1])) ** 2
    treatment_gap = ((treatment_est[0] - treatment_est[1]) - (ACTION_MEANS[0] - ACTION_MEANS[1])) ** 2
    control_center = statistics.fmean(control_est)
    treatment_center = statistics.fmean(treatment_est)
    truth_center = statistics.fmean(ACTION_MEANS)
    control_center_mse = statistics.fmean(
        ((e - control_center) - (mu - truth_center)) ** 2
        for e, mu in zip(control_est, ACTION_MEANS))
    treatment_center_mse = statistics.fmean(
        ((e - treatment_center) - (mu - truth_center)) ** 2
        for e, mu in zip(treatment_est, ACTION_MEANS))
    return {
        "control_regret": control_regret,
        "treatment_regret": treatment_regret,
        "regret_gain": control_regret - treatment_regret,
        "control_gap_squared_error": control_gap,
        "treatment_gap_squared_error": treatment_gap,
        "gap_error_reduction": control_gap - treatment_gap,
        "control_centered_value_mse": control_center_mse,
        "treatment_centered_value_mse": treatment_center_mse,
        "control_bias_best": control_est[best] - ACTION_MEANS[best],
        "treatment_bias_best": treatment_est[best] - ACTION_MEANS[best],
        "control_selected_optimal": control_pick == best,
        "treatment_selected_optimal": treatment_pick == best,
    }


def bootstrap_interval(values: list[float], rng: random.Random) -> list[float]:
    n = len(values)
    samples = []
    for _ in range(BOOTSTRAPS):
        samples.append(statistics.fmean(values[rng.randrange(n)] for _ in range(n)))
    samples.sort()
    return [samples[int(0.025 * BOOTSTRAPS)], samples[min(BOOTSTRAPS - 1, int(0.975 * BOOTSTRAPS))]]


def simulate(seed: int, *, deadline: float | None = None, progress_path: Path | None = None):
    rng = random.Random(seed)
    bag = tile_bag()
    probs = exact_stratum_probabilities(bag)
    counts = allocate_counts(probs)
    if abs(sum(probs.values()) - 1.0) > 1e-12 or sum(counts.values()) != WORLDS:
        raise AssertionError("probability or world allocation invariant failed")
    families = {}
    if progress_path is not None:
        with progress_path.open("x", encoding="utf-8", newline="\n"):
            pass
    for family_index, family in enumerate(("blank_aligned", "null", "misspecified")):
        rows = []
        for replicate in range(REPLICATES):
            if deadline is not None and time.monotonic() >= deadline:
                raise TimeoutError("M831 frozen 300-second cap reached")
            metrics = family_replicate(rng, family, bag, probs, counts)
            rows.append(metrics)
            if progress_path is not None:
                with progress_path.open("a", encoding="utf-8", newline="\n") as f:
                    f.write(json.dumps({"family": family, "replicate": replicate,
                                        "metrics": metrics}, sort_keys=True,
                                       allow_nan=False) + "\n")
        boot_rng = random.Random(BOOTSTRAP_SEED + family_index)
        keys = tuple(rows[0])
        means = {key: statistics.fmean(float(row[key]) for row in rows) for key in keys}
        gains = [float(row["regret_gain"]) for row in rows]
        gap_gains = [float(row["gap_error_reduction"]) for row in rows]
        regret_penalties = [-x for x in gains]
        families[family] = {
            "replicates": REPLICATES,
            "means": means,
            "paired_bootstrap_95": {
                "regret_gain": bootstrap_interval(gains, boot_rng),
                "gap_error_reduction": bootstrap_interval(gap_gains, boot_rng),
                "regret_penalty": bootstrap_interval(regret_penalties, boot_rng),
            },
        }
    return {
        "experiment": "M831", "status": "COMPLETE_SYNTHETIC_STRATIFIED_SAMPLING_DIAGNOSTIC",
        "seed": seed, "bootstrap_seed": BOOTSTRAP_SEED,
        "replicates_per_family": REPLICATES, "worlds_per_arm": WORLDS,
        "actions": len(ACTION_MEANS), "rack_size": 7,
        "stratum_probabilities": {str(h): p for h, p in probs.items()},
        "treatment_counts": {str(h): n for h, n in counts.items()},
        "families": families,
        "interpretation_limit": "Synthetic estimator mechanism only; no real Scrabble rollout or strength inference.",
    }


def run():
    started = time.monotonic()
    if any(p.exists() for p in (PROGRESS, RESULT, TELEMETRY, MANIFEST)):
        raise FileExistsError("M831 output exists; refusing rerun or overwrite")
    if not FREEZE.is_file():
        raise FileNotFoundError("M831 source freeze is required before running")
    frozen = json.loads(FREEZE.read_text(encoding="utf-8"))
    body = dict(frozen)
    digest = body.pop("freeze_sha256", None)
    if frozen.get("status") != "FROZEN_PRE_EXECUTION" or digest != canonical(body):
        raise RuntimeError("M831 source freeze invalid")
    for item in frozen["files"]:
        path = REPO / item["path"]
        if not path.is_file() or path.stat().st_size != item["bytes"] or sha(path) != item["sha256"]:
            raise RuntimeError(f"frozen input changed: {item['path']}")
    oracle = exact_small_bag_check()
    first = simulate(SEED, deadline=started + CAP_SECONDS, progress_path=PROGRESS)
    # Replay the complete fixed seed without writing a second progress file.
    replay = simulate(SEED, deadline=started + CAP_SECONDS)
    first_bytes = json.dumps(first, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("ascii")
    replay_bytes = json.dumps(replay, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("ascii")
    if first_bytes != replay_bytes:
        atomic(RESULT, {"experiment": "M831", "status": "DETERMINISM_FAILURE",
                        "first_sha256": hashlib.sha256(first_bytes).hexdigest(),
                        "replay_sha256": hashlib.sha256(replay_bytes).hexdigest(),
                        "oracle": oracle})
        raise RuntimeError("M831 frozen-seed replay was not deterministic")
    for family in ("blank_aligned", "null", "misspecified"):
        if first["families"][family]["replicates"] != REPLICATES:
            raise AssertionError("replicate quota mismatch")
    aligned = first["families"]["blank_aligned"]
    null = first["families"]["null"]
    miss = first["families"]["misspecified"]
    aligned_raw = aligned["means"]["control_gap_squared_error"]
    aligned_treatment = aligned["means"]["treatment_gap_squared_error"]
    aligned_reduction = (aligned_raw - aligned_treatment) / aligned_raw if aligned_raw else 0.0
    null_penalty = null["means"]["treatment_regret"] - null["means"]["control_regret"]
    miss_penalty = miss["means"]["treatment_regret"] - miss["means"]["control_regret"]
    null_upper = null["paired_bootstrap_95"]["regret_penalty"][1]
    miss_upper = miss["paired_bootstrap_95"]["regret_penalty"][1]
    bias = max(abs(x["means"]["treatment_bias_best"]) for x in first["families"].values())
    first["correctness_oracle"] = oracle
    first["derived_gates"] = {
        "aligned_contrast_mse_reduction": aligned_reduction,
        "aligned_mean_regret_lower": aligned["means"]["treatment_regret"] < aligned["means"]["control_regret"],
        "aligned_regret_ci_above_zero": aligned["paired_bootstrap_95"]["regret_gain"][0] > 0,
        "null_regret_penalty": null_penalty,
        "null_penalty_ci_upper": null_upper,
        "misspecified_regret_penalty": miss_penalty,
        "misspecified_penalty_ci_upper": miss_upper,
        "maximum_absolute_treatment_bias": bias,
    }
    first["registered_gate_pass"] = (
        aligned_reduction >= 0.15
        and first["derived_gates"]["aligned_mean_regret_lower"]
        and first["derived_gates"]["aligned_regret_ci_above_zero"]
        and null_penalty <= 0.02 and null_upper < 0.05
        and miss_penalty <= 0.02 and miss_upper < 0.05
        and bias <= 0.02
    )
    atomic(RESULT, first)
    atomic(TELEMETRY, {"experiment": "M831", "elapsed_seconds": time.monotonic() - started,
                       "hard_cap_seconds": CAP_SECONDS,
                       "deterministic_replay": "PASS"})
    files = [PREREG, EXP / "M-831_amendment01.md", EXP / "M-831_amendment02.md",
             Path(__file__).resolve(), FREEZE, PROGRESS, RESULT, TELEMETRY]
    atomic(MANIFEST, {"experiment": "M831", "files": [
        {"path": str(p.relative_to(REPO)), "bytes": p.stat().st_size, "sha256": sha(p)}
        for p in files], "generated_after_run": True})
    return first


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, sort_keys=True, allow_nan=False))
