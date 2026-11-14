"""Independent simulation audit of repeated UCB/LCB arm pruning."""
from __future__ import annotations
import bisect
import json
import math
import random
import time
from pathlib import Path

SEED = 3700001
REPS = 5000
DELTA = 0.05
BLOCK = 128
MAX_N = 5120
MAX_LOOKS = MAX_N // BLOCK
PROFILES = ((0.50, 0.50), (0.53, 0.50), (0.51, 0.50))
ARM_COUNTS = (8, 12, 50)


def binomial_cdf(n: int, p: float) -> list[float]:
    probs = [(1.0 - p) ** n]
    ratio = p / (1.0 - p)
    for k in range(n):
        probs.append(probs[-1] * (n-k) / (k+1) * ratio)
    total = sum(probs)
    running = 0.0
    cdf = []
    for value in probs:
        running += value / total
        cdf.append(running)
    cdf[-1] = 1.0
    return cdf


def draw_binomial(rng: random.Random, cdf: list[float]) -> int:
    return bisect.bisect_left(cdf, rng.random())


def run_method(blocks: list[list[int]], means: list[float], delta_mode: str) -> dict:
    k = len(means)
    successes = [0] * k
    active = [True] * k
    first_false_look = None
    finalist = None
    n = 0
    for look, block in enumerate(blocks, 1):
        n += BLOCK
        for i in range(k):
            if active[i]:
                successes[i] += block[i]
        if delta_mode == "single_final" and look < MAX_LOOKS:
            continue
        active_indices = [i for i, yes in enumerate(active) if yes]
        if len(active_indices) < 2:
            finalist = active_indices[0]
            break
        empirical = [successes[i] / n for i in active_indices]
        leader = active_indices[max(range(len(active_indices)), key=lambda j: empirical[j])]
        leader_mean = successes[leader] / n
        def se(i: int) -> float:
            mean = successes[i] / n
            variance = max(0.0, (successes[i] - n*mean*mean) / (n-1))
            return math.sqrt(variance/n)
        per_arm_delta = DELTA
        if delta_mode == "alpha_spending":
            per_arm_delta = DELTA / (look * (look+1))
        c = math.sqrt(2.0 * math.log(len(active_indices) / per_arm_delta))
        leader_lcb = leader_mean - c*se(leader)
        false_now = []
        for i in active_indices:
            if i == leader:
                continue
            ucb = successes[i] / n + c*se(i)
            if ucb < leader_lcb:
                active[i] = False
                if means[i] == max(means):
                    false_now.append(i)
        if false_now and first_false_look is None:
            first_false_look = look
        if len([x for x in active if x]) == 1:
            finalist = active.index(True)
            break
    if finalist is None:
        finalists = [i for i, yes in enumerate(active) if yes]
        finalist = max(finalists, key=lambda i: successes[i]) if finalists else None
    return {"false_prune": first_false_look is not None,
            "first_false_look": first_false_look,
            "finalist_optimal": finalist is not None and means[finalist] == max(means)}


def wilson(successes: int, n: int) -> list[float]:
    z = 1.959963984540054
    p = successes/n
    den = 1 + z*z/n
    center = (p + z*z/(2*n))/den
    half = z*math.sqrt(p*(1-p)/n + z*z/(4*n*n))/den
    return [center-half, center+half]


def audit() -> dict:
    rng = random.Random(SEED)
    deadline = time.monotonic() + 600
    rows = []
    for k in ARM_COUNTS:
        for best_mean, other_mean in PROFILES:
            means = [best_mean] + [other_mean] * (k-1)
            cdfs = [binomial_cdf(BLOCK, p) for p in means]
            counts = {mode: 0 for mode in ("repeated", "single_final", "alpha_spending")}
            finalist_hits = {mode: 0 for mode in counts}
            first_look_total = 0
            first_look_total = 0
            for _ in range(REPS):
                if time.monotonic() >= deadline:
                    raise TimeoutError("M-370 ten-minute simulation cap reached")
                blocks = [[draw_binomial(rng, cdfs[i]) for i in range(k)]
                          for _look in range(MAX_LOOKS)]
                repeated_first = None
                for mode in counts:
                    result = run_method(blocks, means, mode)
                    counts[mode] += int(result["false_prune"])
                    finalist_hits[mode] += int(result["finalist_optimal"])
                    if mode == "repeated":
                        repeated_first = result["first_false_look"]
                if repeated_first is not None:
                    first_look_total += repeated_first
            for mode in counts:
                rows.append({"arms": k, "best_mean": best_mean,
                             "other_mean": other_mean, "method": mode,
                             "replicates": REPS,
                             "false_prunes": counts[mode],
                             "false_prune_rate": counts[mode]/REPS,
                             "false_prune_wilson95": wilson(counts[mode], REPS),
                             "optimal_finalist_rate": finalist_hits[mode]/REPS,
                             "mean_first_false_look_repeated": (
                                 first_look_total/counts["repeated"] if counts["repeated"] else None)})
    tested = [r for r in rows if r["method"] == "repeated"]
    passed = all(r["false_prune_wilson95"][1] <= DELTA for r in tested)
    concern = any(r["false_prune_wilson95"][0] > DELTA for r in tested)
    outcome = "reject_audit_concern" if passed else "support_audit_concern" if concern else "inconclusive"
    return {"schema_version": 1, "experiment_id": "M-370",
            "source_commit": "f262fef01f93d89715c506e082bde5278f3ed306",
            "model": "independent Bernoulli arms, equal 128-draw blocks, empirical sample SE",
            "seed": SEED, "replicates_per_condition": REPS,
            "delta": DELTA, "max_plies": 5, "max_iterations": 5125,
            "looks": MAX_LOOKS, "outcome": outcome,
            "preregistered_H1_supported": concern,
            "all_repeated_conditions_upper_at_or_below_delta": passed,
            "limits": ["not a reproduction of Macondo's full simulator",
                       "omits unignorable and similar-play rules",
                       "independent arms do not model common random numbers or hidden-rack dependence"],
            "conditions": rows}


if __name__ == "__main__":
    report = audit()
    out = Path(__file__).resolve().parents[2] / "ai-vault-scrabble" / "AI_Vault" / "experiments" / "M-370_macondo_stopping_rule_audit.json"
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k:v for k,v in report.items() if k != "conditions"}, indent=2))
    for row in report["conditions"]:
        print(row["arms"], row["best_mean"], row["method"],
              round(row["false_prune_rate"],4), row["false_prune_wilson95"])
