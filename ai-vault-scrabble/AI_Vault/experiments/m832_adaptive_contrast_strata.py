"""M832 synthetic test of adaptive blank-stratum allocation for move contrasts."""
from __future__ import annotations

import hashlib
import json
import math
import random
import statistics
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
MITSAKE = REPO / "mitsake"
EXP = Path(__file__).resolve().parent
sys.path.insert(0, str(MITSAKE))
sys.path.insert(0, str(EXP))
import m831_blank_stratified_sampling as base  # noqa: E402

PREREG = EXP / "M-832_adaptive_contrast_strata_preregistration.md"
AMENDMENT = EXP / "M-832_amendment01.md"
FREEZE = EXP / "M-832_source_freeze.json"
PROGRESS = EXP / "M-832_progress.jsonl"
RESULT = EXP / "M-832_results.json"
TELEMETRY = EXP / "M-832_run_telemetry.json"
STOP = EXP / "M-832_stop.json"
MANIFEST = EXP / "M-832_manifest.json"
SEED, BOOTSTRAP_SEED = 83201, 83202
REPLICATES, WORLDS, BOOTSTRAPS = 3_000, 64, 2_000
CAP_SECONDS, BONUS = 300.0, 4.0
ACTION_MEANS = (0.50, 0.30, 0.22, 0.16, 0.10, 0.04, 0.00, -0.05, -0.10, -0.15, -0.20, -0.25)
FAMILIES = ("heteroscedastic", "null", "common_mode")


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


def allocate_weighted(probabilities: dict[int, float], weights: dict[int, float],
                      minimum: int = 2, total: int = WORLDS) -> dict[int, int]:
    if len(probabilities) * minimum > total:
        raise ValueError("budget cannot satisfy minimum stratum counts")
    norm = sum(probabilities[h] * max(0.0, weights[h]) for h in probabilities)
    if norm <= 0:
        weights = probabilities
        norm = sum(probabilities[h] * weights[h] for h in probabilities)
    remaining = total - minimum * len(probabilities)
    quotas = {h: remaining * probabilities[h] * max(0.0, weights[h]) / norm
              for h in probabilities}
    counts = {h: minimum + math.floor(quotas[h]) for h in probabilities}
    extras = total - sum(counts.values())
    order = sorted(probabilities, key=lambda h: (-(quotas[h] - math.floor(quotas[h])), h))
    for h in order[:extras]:
        counts[h] += 1
    if sum(counts.values()) != total or any(counts[h] < minimum for h in probabilities):
        raise AssertionError("weighted stratum allocation failed")
    return counts


def adaptive_pick_one(probabilities: dict[int, float], samples_by_h: dict[int, list[list[float]]],
                      bonus: float = BONUS) -> int:
    scores = {}
    for h, rows in samples_by_h.items():
        n, actions = len(rows), len(ACTION_MEANS)
        if n < 2:
            raise ValueError("each nonempty stratum needs two samples")
        action_means = [statistics.fmean(row[a] for row in rows) for a in range(actions)]
        variances = []
        for a in range(actions):
            centered = [row[a] - statistics.fmean(row) for row in rows]
            mean = statistics.fmean(centered)
            variances.append(sum((x - mean) ** 2 for x in centered) / (n - 1))
        sigma = math.sqrt(statistics.fmean(variances))
        scores[h] = probabilities[h] / n * (sigma + bonus / math.sqrt(n))
    return max(probabilities, key=lambda h: (scores[h], -h))


def centered_vector(row):
    mean = statistics.fmean(row)
    return [value - mean for value in row]


def adaptive_pick_sufficient(probabilities, counts, sums, sumsquares, bonus=BONUS):
    scores = {}
    for h in probabilities:
        n = counts[h]
        if n < 2:
            raise ValueError("each nonempty stratum needs two samples")
        variance_sum = 0.0
        for total, total_sq in zip(sums[h], sumsquares[h]):
            variance_sum += max(0.0, total_sq - total * total / n) / (n - 1)
        sigma = math.sqrt(variance_sum / len(ACTION_MEANS))
        scores[h] = probabilities[h] / n * (sigma + bonus / math.sqrt(n))
    return max(probabilities, key=lambda h: (scores[h], -h))


def preflight() -> dict:
    bag = ["?", "?", "A", "E", "I", "B", "C", "D"]
    probs = base.exact_stratum_probabilities(bag, rack_size=3)
    if abs(sum(probs.values()) - 1.0) > 1e-12:
        raise AssertionError("small-bag probabilities do not sum to one")
    brute = {h: 0 for h in probs}
    combinations = list(__import__("itertools").combinations(range(len(bag)), 3))
    for indices in combinations:
        brute[sum(bag[i] == "?" for i in indices)] += 1
    brute_probs = {h: count / len(combinations) for h, count in brute.items() if count}
    if set(probs) != set(brute_probs) or any(abs(probs[h] - brute_probs[h]) > 1e-12 for h in probs):
        raise AssertionError("exact stratum probabilities differ from brute force")
    sample_rng = random.Random(83200)
    for h in probs:
        for _ in range(100):
            rack = base.sample_conditional(bag, h, 3, sample_rng)
            if len(rack) != 3 or sum(tile == "?" for tile in rack) != h:
                raise AssertionError("conditional sampler emitted invalid rack")
    sample_sets = [2 for _ in probs]
    p_a = adaptive_sequence_for_preflight(probs, sample_sets, 12)
    p_b = adaptive_sequence_for_preflight(probs, sample_sets, 12)
    if p_a != p_b or len(p_a) != 12 - 2 * len(probs):
        raise AssertionError("adaptive allocator preflight is nondeterministic")
    p100 = base.exact_stratum_probabilities(base.tile_bag())
    fixed = base.allocate_counts(p100)
    oracle = allocate_weighted(p100, {h: 1.0 for h in p100})
    if fixed != {0: 54, 1: 9, 2: 1} or sum(oracle.values()) != WORLDS:
        raise AssertionError("fixed/oracle allocation preflight failed")
    if sum(fixed.values()) != WORLDS or sum(oracle.values()) != WORLDS:
        raise AssertionError("fixed/oracle counts do not conserve budget")
    return {"status": "PASS", "small_bag_probabilities": {str(k): v for k, v in probs.items()},
            "brute_force_probabilities": {str(k): v for k, v in brute_probs.items()},
            "conditional_sampler_pass": True,
            "allocator_deterministic": True, "fixed_counts": {str(k): v for k, v in fixed.items()},
            "uniform_weight_allocator_counts": {str(k): v for k, v in oracle.items()}}


def adaptive_sequence_for_preflight(probabilities, sample_sizes, total):
    # Synthetic, fixed vectors are solely a deterministic tie/order check.
    rows = {h: [[float((h + 1) * (a % 3 - 1)) for a in range(len(ACTION_MEANS))]
                 for _ in range(n)] for h, n in zip(probabilities, sample_sizes)}
    choices = []
    while sum(len(v) for v in rows.values()) < total:
        h = adaptive_pick_one(probabilities, rows)
        choices.append(h)
        rows[h].append([float((h + 1) * (a % 3 - 1)) for a in range(len(ACTION_MEANS))])
    return choices


def exact_means(probabilities):
    return statistics.fmean(ACTION_MEANS), sum(h * p for h, p in probabilities.items())


def residual_scales(family: str):
    if family == "heteroscedastic":
        return {0: 0.5, 1: 2.0, 2: 10.0}, None, 0.0
    if family == "null":
        return {0: 2.0, 1: 2.0, 2: 2.0}, None, 0.0
    return {0: 0.5, 1: 0.5, 2: 0.5}, {0: 0.5, 1: 5.0, 2: 10.0}, 0.0


def evaluate_rack(rack, h, action_noise, common_noise, family, beta, mean_h,
                  action_sigma, common_sigma):
    out = []
    for a, base_mean in enumerate(ACTION_MEANS):
        signal = beta[a] * (h - mean_h) if family == "heteroscedastic" else 0.0
        common = (common_sigma[h] * common_noise) if family == "common_mode" else 0.0
        out.append(base_mean + signal + common + action_sigma[h] * action_noise[a])
    return out


def world_record(bag, h, rng, world_index, noise_bank, family, beta, mean_h,
                 action_sigma, common_sigma):
    rack = base.sample_conditional(bag, h, 7, rng)
    action_noise, common_noise = noise_bank[world_index]
    y = evaluate_rack(rack, h, action_noise, common_noise, family, beta, mean_h,
                      action_sigma, common_sigma)
    return rack, y


def estimate_by_stratum(records, probabilities):
    out = []
    for a in range(len(ACTION_MEANS)):
        total = 0.0
        for h, p in probabilities.items():
            if not records[h]:
                raise AssertionError("empty active stratum")
            total += p * statistics.fmean(row[a] for row in records[h])
        out.append(total)
    return out


def estimate_iid(records):
    return [statistics.fmean(row[a] for row in records) for a in range(len(ACTION_MEANS))]


def metrics(estimate):
    best = max(range(len(ACTION_MEANS)), key=lambda i: (ACTION_MEANS[i], -i))
    pick = max(range(len(estimate)), key=lambda i: (estimate[i], -i))
    centered_est_mean = statistics.fmean(estimate)
    centered_true_mean = statistics.fmean(ACTION_MEANS)
    centered_mse = statistics.fmean(
        ((x - centered_est_mean) - (mu - centered_true_mean)) ** 2
        for x, mu in zip(estimate, ACTION_MEANS))
    gap_error = ((estimate[0] - estimate[1]) - (ACTION_MEANS[0] - ACTION_MEANS[1])) ** 2
    return {"regret": ACTION_MEANS[best] - ACTION_MEANS[pick],
            "gap_squared_error": gap_error, "centered_value_mse": centered_mse,
            "bias_best": estimate[best] - ACTION_MEANS[best],
            "selected_optimal": pick == best}


def fixed_records(bag, probabilities, counts, rng, noise_bank, family, beta,
                  mean_h, action_sigma, common_sigma):
    records = {h: [] for h in probabilities}
    idx = 0
    for h in sorted(probabilities):
        for _ in range(counts[h]):
            _, y = world_record(bag, h, rng, idx, noise_bank, family, beta, mean_h,
                                action_sigma, common_sigma)
            records[h].append(y)
            idx += 1
    return records


def adaptive_records(bag, probabilities, rng, noise_bank, family, beta,
                     mean_h, action_sigma, common_sigma):
    records = {h: [] for h in probabilities}
    counts = {h: 0 for h in probabilities}
    sums = {h: [0.0] * len(ACTION_MEANS) for h in probabilities}
    sumsquares = {h: [0.0] * len(ACTION_MEANS) for h in probabilities}

    def append_sample(h, index):
        _, values = world_record(bag, h, rng, index, noise_bank, family, beta,
                                 mean_h, action_sigma, common_sigma)
        record = centered_vector(values)
        records[h].append(values)
        counts[h] += 1
        for a, value in enumerate(record):
            sums[h][a] += value
            sumsquares[h][a] += value * value

    idx = 0
    for h in sorted(probabilities):
        for _ in range(2):
            append_sample(h, idx)
            idx += 1
    while idx < WORLDS:
        h = adaptive_pick_sufficient(probabilities, counts, sums, sumsquares)
        append_sample(h, idx)
        idx += 1
    return records


def replicate(rng, family, bag, probabilities, fixed_counts, noise_bank):
    beta = [rng.uniform(-3.0, 3.0) for _ in ACTION_MEANS]
    action_sigma, common_sigma, _ = residual_scales(family)
    mean_h = sum(h * p for h, p in probabilities.items())
    # IID arm: common rack scenarios across the 12 actions.
    iid_records = []
    for i in range(WORLDS):
        rack = rng.sample(bag, 7)
        h = sum(tile == "?" for tile in rack)
        action_noise, common_noise = noise_bank[i]
        iid_records.append(evaluate_rack(rack, h, action_noise, common_noise, family,
                                         beta, mean_h, action_sigma, common_sigma))
    fixed = fixed_records(bag, probabilities, fixed_counts, rng, noise_bank, family,
                          beta, mean_h, action_sigma, common_sigma)
    adaptive = adaptive_records(bag, probabilities, rng, noise_bank, family,
                                beta, mean_h, action_sigma, common_sigma)
    oracle_counts = allocate_weighted(probabilities, action_sigma, minimum=2)
    oracle = fixed_records(bag, probabilities, oracle_counts, rng, noise_bank, family,
                           beta, mean_h, action_sigma, common_sigma)
    return {
        "iid": metrics(estimate_iid(iid_records)),
        "fixed": metrics(estimate_by_stratum(fixed, probabilities)),
        "adaptive": metrics(estimate_by_stratum(adaptive, probabilities)),
        "oracle": metrics(estimate_by_stratum(oracle, probabilities)),
        "adaptive_counts": {str(h): len(rows) for h, rows in adaptive.items()},
        "oracle_counts": {str(h): n for h, n in oracle_counts.items()},
    }


def bootstrap_interval(values, rng):
    n = len(values)
    draws = [statistics.fmean(values[rng.randrange(n)] for _ in range(n))
             for _ in range(BOOTSTRAPS)]
    draws.sort()
    return [draws[int(0.025*BOOTSTRAPS)], draws[min(BOOTSTRAPS-1, int(0.975*BOOTSTRAPS))]]


def simulate(deadline, progress_path):
    rng = random.Random(SEED)
    bag = base.tile_bag()
    probabilities = base.exact_stratum_probabilities(bag)
    fixed_counts = base.allocate_counts(probabilities)
    # Shared bounded residuals by sample index pair all arms without changing marginals.
    root_rng = random.Random(SEED ^ 0x8320)
    scale = math.sqrt(3.0)
    rows = {family: [] for family in FAMILIES}
    with progress_path.open("x", encoding="utf-8", newline="\n") as stream:
        for family in FAMILIES:
            for rep in range(REPLICATES):
                if time.monotonic() >= deadline:
                    raise TimeoutError(f"M832 hard cap reached at {family}/{rep}")
                noise_bank = [([root_rng.uniform(-scale, scale) for _ in ACTION_MEANS],
                               root_rng.uniform(-scale, scale)) for _ in range(WORLDS)]
                row = replicate(rng, family, bag, probabilities, fixed_counts, noise_bank)
                rows[family].append(row)
                stream.write(json.dumps({"family": family, "replicate": rep,
                                         "arms": row}, sort_keys=True,
                                        allow_nan=False) + "\n")
                if rep % 100 == 99:
                    stream.flush()
    summary = {}
    for family_index, family in enumerate(FAMILIES):
        data = rows[family]
        arm_means = {}
        for arm in ("iid", "fixed", "adaptive", "oracle"):
            keys = tuple(data[0][arm])
            arm_means[arm] = {key: statistics.fmean(row[arm][key] for row in data) for key in keys}
        gain = [r["fixed"]["regret"] - r["adaptive"]["regret"] for r in data]
        gap_gain = [r["fixed"]["gap_squared_error"] - r["adaptive"]["gap_squared_error"] for r in data]
        penalty = [-x for x in gain]
        common_counts = None
        if family == "common_mode":
            common_counts = {h: statistics.fmean(int(r["adaptive_counts"][str(h)]) for r in data)
                             for h in probabilities}
        summary[family] = {
            "replicates": REPLICATES, "arm_means": arm_means,
            "adaptive_minus_fixed_regret_gain_95": bootstrap_interval(
                gain, random.Random(BOOTSTRAP_SEED + family_index)),
            "adaptive_minus_fixed_gap_mse_reduction_95": bootstrap_interval(
                gap_gain, random.Random(BOOTSTRAP_SEED + 10 + family_index)),
            "adaptive_minus_fixed_regret_penalty_95": bootstrap_interval(
                penalty, random.Random(BOOTSTRAP_SEED + 20 + family_index)),
            "adaptive_mean_stratum_counts": common_counts or {
                str(h): statistics.fmean(int(r["adaptive_counts"][str(h)]) for r in data)
                for h in probabilities},
            "oracle_mean_stratum_counts": {
                str(h): statistics.fmean(int(r["oracle_counts"][str(h)]) for r in data)
                for h in probabilities},
        }
    return {"experiment": "M832", "status": "COMPLETE_SYNTHETIC_ADAPTIVE_STRATA_DIAGNOSTIC",
            "seed": SEED, "bootstrap_seed": BOOTSTRAP_SEED,
            "replicates_per_family": REPLICATES, "worlds_per_arm": WORLDS,
            "actions": len(ACTION_MEANS), "bonus": BONUS,
            "stratum_probabilities": {str(h): p for h, p in probabilities.items()},
            "fixed_counts": {str(h): n for h, n in fixed_counts.items()},
            "families": summary,
            "interpretation_limit": "Synthetic mechanism diagnostic; no engine strength inference."}


def run():
    started = time.monotonic()
    outputs = (PROGRESS, RESULT, TELEMETRY, STOP, MANIFEST)
    if any(path.exists() for path in outputs):
        raise FileExistsError("M832 artifact exists; refusing rerun/overwrite")
    if not FREEZE.exists():
        raise FileNotFoundError("M832 source freeze required")
    frozen = json.loads(FREEZE.read_text(encoding="utf-8"))
    body = dict(frozen)
    digest = body.pop("freeze_sha256", None)
    if frozen.get("status") != "FROZEN_PRE_EXECUTION" or digest != canonical(body):
        raise RuntimeError("M832 source freeze invalid")
    for item in frozen["files"]:
        p = REPO / item["path"]
        if not p.is_file() or p.stat().st_size != item["bytes"] or sha(p) != item["sha256"]:
            raise RuntimeError(f"frozen input changed: {item['path']}")
    pre = preflight()
    try:
        result = simulate(started + CAP_SECONDS, PROGRESS)
    except TimeoutError as exc:
        atomic(STOP, {"experiment": "M832", "status": "RESOURCE_STOP",
                      "message": str(exc), "elapsed_seconds": time.monotonic()-started,
                      "hard_cap_seconds": CAP_SECONDS})
        raise
    result["preflight"] = pre
    fam = result["families"]
    aligned = fam["heteroscedastic"]
    fixed_gap = aligned["arm_means"]["fixed"]["gap_squared_error"]
    adaptive_gap = aligned["arm_means"]["adaptive"]["gap_squared_error"]
    reduction = (fixed_gap-adaptive_gap)/fixed_gap if fixed_gap else 0.0
    aligned_gain_ci = aligned["adaptive_minus_fixed_regret_gain_95"]
    null = fam["null"]
    common = fam["common_mode"]
    null_penalty = null["arm_means"]["adaptive"]["regret"] - null["arm_means"]["fixed"]["regret"]
    common_penalty = common["arm_means"]["adaptive"]["regret"] - common["arm_means"]["fixed"]["regret"]
    max_bias = max(abs(f["arm_means"]["adaptive"]["bias_best"]) for f in fam.values())
    p = {int(h): value for h, value in result["stratum_probabilities"].items()}
    q = {int(h): n/WORLDS for h, n in common["adaptive_mean_stratum_counts"].items()}
    common_tv = 0.5 * sum(abs(q[h]-p[h]) for h in p)
    result["derived_gates"] = {"aligned_gap_mse_reduction": reduction,
        "aligned_mean_regret_lower": aligned["arm_means"]["adaptive"]["regret"] < aligned["arm_means"]["fixed"]["regret"],
        "aligned_regret_gain_ci_lower": aligned_gain_ci[0],
        "null_regret_penalty": null_penalty, "null_penalty_ci_upper": null["adaptive_minus_fixed_regret_penalty_95"][1],
        "common_mode_regret_penalty": common_penalty,
        "common_mode_penalty_ci_upper": common["adaptive_minus_fixed_regret_penalty_95"][1],
        "common_mode_allocation_total_variation": common_tv,
        "maximum_absolute_adaptive_bias": max_bias}
    result["registered_gate_pass"] = (
        reduction >= 0.15
        and result["derived_gates"]["aligned_mean_regret_lower"]
        and aligned_gain_ci[0] > 0
        and null_penalty <= 0.02 and result["derived_gates"]["null_penalty_ci_upper"] < 0.05
        and common_penalty <= 0.02 and result["derived_gates"]["common_mode_penalty_ci_upper"] < 0.05
        and common_tv <= 0.10 and max_bias <= 0.02)
    atomic(RESULT, result)
    atomic(TELEMETRY, {"experiment": "M832", "elapsed_seconds": time.monotonic()-started,
                       "hard_cap_seconds": CAP_SECONDS})
    files = [PREREG, AMENDMENT, Path(__file__).resolve(), FREEZE, PROGRESS, RESULT, TELEMETRY]
    atomic(MANIFEST, {"experiment": "M832", "files": [
        {"path": str(p.relative_to(REPO)), "bytes": p.stat().st_size, "sha256": sha(p)}
        for p in files], "generated_after_run": True})
    return result


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, sort_keys=True, allow_nan=False))
