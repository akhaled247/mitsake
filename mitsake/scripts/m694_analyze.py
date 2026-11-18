"""Analyze the single frozen M694 heldout decision-value panel."""
from __future__ import annotations

import hashlib
import json
import random
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
OUT = EXP / "M-694_results.json"
REPORT = EXP / "M-694_results.md"


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def average(values: list[float]) -> float:
    return sum(values) / len(values)


def main() -> None:
    if OUT.exists() or REPORT.exists():
        raise FileExistsError("refusing to repeat M694 result analysis")
    choices = json.loads((EXP / "M-694_training_choices_freeze.json").read_text(encoding="utf-8"))
    gate = json.loads((EXP / "M-694_development_gate.json").read_text(encoding="utf-8"))
    if gate.get("continue_to_heldout_training") is not True:
        raise RuntimeError("M694 heldout results are not authorized by development gate")
    held_path = EXP / "M-694_heldout_evaluation.json"
    dev_path = EXP / "M-694_development_evaluation.json"
    held = json.loads(held_path.read_text(encoding="utf-8"))
    dev = json.loads(dev_path.read_text(encoding="utf-8"))
    if held.get("choices_freeze_sha256") != digest(EXP / "M-694_training_choices_freeze.json"):
        raise RuntimeError("M694 heldout evaluation does not match frozen choices")
    if dev.get("choices_freeze_sha256") != held.get("choices_freeze_sha256"):
        raise RuntimeError("M694 split evaluations use different choices freezes")

    training = json.loads((EXP / "M-694_heldout_training.json").read_text(encoding="utf-8"))
    train_by_root = {(r["source_seed"], r["turn_index"]): r for r in training["results"]
                     if r.get("status") == "COMPLETE"}
    roots = []
    for record in held["results"]:
        if record.get("status") != "COMPLETE":
            continue
        evaluation = record["evaluation"]
        key = (record["source_seed"], record["turn_index"])
        train = train_by_root.get(key)
        if train is None:
            raise RuntimeError("M694 heldout evaluation lacks its frozen training root")
        train_seeds = {seed for arm in ("treatment", "control")
                       for rep in train["training"][arm] for seed in rep["scenario_seeds"]}
        eval_seeds = {seed for rep in evaluation["treatment"] for seed in rep["world_seeds"]}
        if train_seeds.intersection(eval_seeds):
            raise RuntimeError("M694 training and heldout world streams overlap")
        differences = [float(t["mean_utility"]) - float(c["mean_utility"])
                       for t, c in zip(evaluation["treatment"], evaluation["control"])]
        roots.append({"source_seed": key[0], "turn_index": key[1],
                      "treatment_minus_control": average(differences),
                      "repetition_differences": differences,
                      "treatment_means": [float(x["mean_utility"]) for x in evaluation["treatment"]],
                      "control_means": [float(x["mean_utility"]) for x in evaluation["control"]],
                      "heldout_worlds_per_arm": sum(x["world_count"] for x in evaluation["treatment"])})
    deltas = [r["treatment_minus_control"] for r in roots]
    mean_delta = average(deltas) if deltas else None
    positive = sum(x > 0 for x in deltas)
    nonpositive = sum(x <= 0 for x in deltas)
    bootstrap = []
    if len(deltas) >= 8:
        rng = random.Random(6946001)
        for _ in range(20_000):
            bootstrap.append(average([deltas[rng.randrange(len(deltas))] for _ in deltas]))
        bootstrap.sort()
        lower = bootstrap[int(.025 * len(bootstrap))]
        upper = bootstrap[min(len(bootstrap) - 1, int(.975 * len(bootstrap)))]
    else:
        lower = upper = None

    arm_cpu = {arm: [rep["cpu_seconds"] / rep["simulation_count"]
                     for result in training["results"] if result.get("status") == "COMPLETE"
                     for rep in result["training"][arm]] for arm in ("treatment", "control")}
    med_cpu = {arm: statistics.median(values) if values else None for arm, values in arm_cpu.items()}
    cpu_ratio = (max(med_cpu.values()) / min(med_cpu.values()) - 1.0
                 if all(value is not None and value > 0 for value in med_cpu.values()) else None)
    resource_confounded = cpu_ratio is None or cpu_ratio > .10
    valid_n = len(roots) >= 8
    advance = (valid_n and not resource_confounded and mean_delta is not None
               and mean_delta >= 1.0 and positive >= 7 and lower is not None and lower > 0)
    evidence_against = (valid_n and not resource_confounded and mean_delta is not None
                        and mean_delta <= 0 and nonpositive >= 7)
    disposition = ("RESOURCE_CONFOUNDED" if resource_confounded else
                   "LOCAL_DECISION_VALUE_ADVANCE" if advance else
                   "HYPOTHESIS_UNSUPPORTED" if evidence_against else
                   "INCONCLUSIVE" if valid_n else "EVALUATION_INFEASIBLE")
    payload = {
        "experiment": "M694", "primary_family": "Search structure and endgame solving",
        "stage": "heldout local decision-value panel", "status": disposition,
        "heldout_evaluation_sha256": digest(held_path),
        "development_evaluation_sha256": digest(dev_path),
        "training_choices_freeze_sha256": digest(EXP / "M-694_training_choices_freeze.json"),
        "complete_heldout_roots": len(roots), "attempted_heldout_roots": len(held["results"]),
        "root_treatment_minus_control": deltas, "mean_treatment_minus_control": mean_delta,
        "positive_roots": positive, "nonpositive_roots": nonpositive,
        "root_cluster_bootstrap": {"seed": 6946001, "resamples": 20_000,
                                   "confidence": .95, "lower": lower, "upper": upper},
        "median_cpu_seconds_per_simulation": med_cpu,
        "relative_cpu_difference": cpu_ratio,
        "resource_confounded": resource_confounded,
        "roots": roots,
        "general_strength_claim": False, "promotes_default_or_champion": False,
        "development_gate": gate,
    }
    payload["result_sha256"] = hashlib.sha256(
        json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    OUT.write_text(json.dumps(payload, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    report = (
        "# M694 result: public-observation MCTS local decision value\n\n"
        f"**Disposition:** {disposition}. **Complete heldout roots:** {len(roots)}/10.\n\n"
        f"Treatment-minus-control mean heldout utility: {mean_delta}; root-cluster 95% interval "
        f"[{lower}, {upper}]. Positive roots: {positive}; nonpositive roots: {nonpositive}.\n\n"
        f"Median CPU seconds/simulation: treatment {med_cpu['treatment']}, control {med_cpu['control']}; "
        f"relative difference {cpu_ratio}.\n\n"
        "This is a local, short-horizon decision-value result under the preregistered RandomAgent "
        "root distribution and fixed Greedy/static-equity continuation. It is not a match-strength "
        "or champion claim. See `M-694_results.json` for hashes, per-root outcomes, and reproduction.\n"
    )
    REPORT.write_text(report, encoding="utf-8")
    print(json.dumps({k: payload[k] for k in (
        "status", "complete_heldout_roots", "mean_treatment_minus_control",
        "positive_roots", "root_cluster_bootstrap", "relative_cpu_difference",
    )}, indent=2))


if __name__ == "__main__":
    main()
