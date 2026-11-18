"""Integrity-first M674 fixed-versus-adaptive regret analysis."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import random
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"

from m674_freeze import verify_cohort, verify_development
from scrabble_engine.robust_reply_diagnostic import M673_REPLY_MODELS
from scrabble_engine.robust_reply_racing_experiment import (
    CONTROL_WORLDS,
    REFERENCE_WORLDS,
    TREATMENT_BLOCKS,
)


def _close(a: float, b: float) -> bool:
    return math.isfinite(a) and math.isfinite(b) and abs(a - b) <= 1e-9


def _digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _score_root(row: dict) -> dict:
    actions = row["root_action_ids"]
    if len(actions) != 12 or len(set(actions)) != 12:
        raise ValueError(f"{row['position_id']}: invalid action support")
    expected = {"control": 1152, "treatment": 1152, "reference": 9216}
    if row.get("expected_calls") != expected or row.get("calls") != expected:
        raise ValueError(f"{row['position_id']}: exact equal-call condition failed")
    allocation = row["allocation_by_action"]
    if len(allocation) != 12 or min(allocation) < 8 or sum(allocation) != TREATMENT_BLOCKS:
        raise ValueError(f"{row['position_id']}: invalid adaptive allocation")
    if not isinstance(row["treatment_estimated_regret_by_action"], list):
        raise ValueError("treatment regret vector must be JSON list")
    treatment_regrets = row["treatment_estimated_regret_by_action"]
    if len(treatment_regrets) != 12 or not all(math.isfinite(float(x)) for x in treatment_regrets):
        raise ValueError(f"{row['position_id']}: incomplete treatment regret vector")
    treatment_action = min(range(12), key=lambda i: (treatment_regrets[i], i))
    control_means = row["control_selection_means"]
    reference_means = row["reference_means"]
    if list(control_means) != list(M673_REPLY_MODELS) or list(reference_means) != list(M673_REPLY_MODELS):
        raise ValueError(f"{row['position_id']}: reply model set/order mismatch")
    for model in M673_REPLY_MODELS:
        if set(control_means[model]) != set(actions) or set(reference_means[model]) != set(actions):
            raise ValueError(f"{row['position_id']}: incomplete utility matrix")
    control_regrets = {
        action: max(
            max(control_means[model].values()) - control_means[model][action]
            for model in M673_REPLY_MODELS
        )
        for action in actions
    }
    control_action = min(actions, key=lambda action: (control_regrets[action], actions.index(action)))
    if row["control_action"] != control_action:
        raise ValueError(f"{row['position_id']}: control selector does not reproduce")
    if row["treatment_action"] != actions[treatment_action]:
        raise ValueError(f"{row['position_id']}: adaptive selector does not reproduce")
    best = {model: max(reference_means[model].values()) for model in M673_REPLY_MODELS}
    by_model = {
        model: {
            "control": best[model] - reference_means[model][control_action],
            "treatment": best[model] - reference_means[model][actions[treatment_action]],
        }
        for model in M673_REPLY_MODELS
    }
    control_loss = max(v["control"] for v in by_model.values())
    treatment_loss = max(v["treatment"] for v in by_model.values())
    delta = treatment_loss - control_loss
    if not _close(control_loss, float(row["control_worst_case_regret"])):
        raise ValueError(f"{row['position_id']}: control reference regret mismatch")
    if not _close(treatment_loss, float(row["treatment_worst_case_regret"])):
        raise ValueError(f"{row['position_id']}: treatment reference regret mismatch")
    if not _close(delta, float(row["paired_loss_delta"])):
        raise ValueError(f"{row['position_id']}: paired regret delta mismatch")
    return {
        "position_id": row["position_id"],
        "source_game_id": row["source_game_id"],
        "profile": row["profile"],
        "control_action": control_action,
        "treatment_action": actions[treatment_action],
        "selector_disagreed": control_action != actions[treatment_action],
        "allocation_by_action": allocation,
        "control_worst_case_regret": control_loss,
        "treatment_worst_case_regret": treatment_loss,
        "paired_loss_delta": delta,
        "regret_by_model": by_model,
    }


def _bootstrap(rows: list[dict], cohort_hash: str, stage: str, replicates: int = 10_000) -> dict:
    groups: dict[str, list[float]] = {}
    for row in rows:
        groups.setdefault(row["profile"], []).append(float(row["paired_loss_delta"]))
    if set(groups) != {"macondo-hasty", "macondo-simming", "macondo-elite"}:
        raise ValueError("M674 bootstrap requires all three frozen profiles")
    literal = f"M674-{stage}-bootstrap"
    seed = int.from_bytes(hashlib.sha256(f"{cohort_hash}|{literal}".encode()).digest()[:8], "big")
    rng = random.Random(seed)
    profiles = sorted(groups)
    estimates = []
    for _ in range(replicates):
        profile_means = []
        for profile in profiles:
            values = groups[profile]
            sample = [values[rng.randrange(len(values))] for _ in values]
            profile_means.append(statistics.mean(sample))
        estimates.append(statistics.mean(profile_means))
    estimates.sort()
    return {
        "method": "stratified source-game percentile bootstrap; equal mean over profiles",
        "replicates": replicates,
        "seed": seed,
        "ci95": [estimates[int(0.025 * (replicates - 1))], estimates[int(0.975 * (replicates - 1))]],
    }


def analyze(stage: str) -> dict:
    verify_cohort()
    if stage == "heldout":
        verify_development()
    input_path = EXP / f"M-674_{stage}_utilities.json"
    output_path = EXP / f"M-674_{stage}_analysis.json"
    if output_path.exists():
        raise RuntimeError(f"M674 {stage} analysis already exists; one pass only")
    payload = json.loads(input_path.read_text(encoding="utf-8"))
    cohort_path = EXP / "M-674_position_cohort.json"
    cohort = json.loads(cohort_path.read_text(encoding="utf-8"))
    if payload.get("stage") != stage or payload.get("cohort_sha256") != _digest(cohort_path):
        raise ValueError("M674 evaluation/cohort identity mismatch")
    if payload.get("worker_count") != 4:
        raise ValueError("M674 worker count changed")
    roots = payload["roots"]
    if len(roots) != 15 or any(row.get("split") != stage for row in roots):
        raise ValueError("M674 stage must contain exactly 15 roots from its frozen split")
    checked = [_score_root(row) for row in roots]
    profile_counts = {profile: sum(row["profile"] == profile for row in checked) for profile in (
        "macondo-hasty", "macondo-simming", "macondo-elite"
    )}
    if profile_counts != {profile: 5 for profile in profile_counts}:
        raise ValueError(f"M674 profile balance mismatch: {profile_counts}")
    if len({row["source_game_id"] for row in checked}) != 15:
        raise ValueError("M674 stage has duplicate source games")
    mean = statistics.mean(row["paired_loss_delta"] for row in checked)
    bootstrap = _bootstrap(checked, payload["cohort_sha256"], stage)
    if stage == "heldout":
        lower, upper = bootstrap["ci95"]
        if mean <= -1.0 and upper < 0.0:
            disposition = "DIAGNOSTIC_GATE_PASS"
        elif lower > 0.0:
            disposition = "EVIDENCE_AGAINST"
        else:
            disposition = "INCONCLUSIVE"
    else:
        disposition = "DEVELOPMENT_DESCRIPTIVE_ONLY"
    result = {
        "experiment": "M674",
        "stage": stage,
        "positions": len(checked),
        "profile_counts": profile_counts,
        "mean_treatment_minus_control_worst_case_regret": mean,
        "game_cluster_bootstrap": bootstrap,
        "profile_mean_deltas": {
            profile: statistics.mean(row["paired_loss_delta"] for row in checked if row["profile"] == profile)
            for profile in profile_counts
        },
        "mean_regret_by_model": {
            model: {
                "control": statistics.mean(row["regret_by_model"][model]["control"] for row in checked),
                "treatment": statistics.mean(row["regret_by_model"][model]["treatment"] for row in checked),
            }
            for model in M673_REPLY_MODELS
        },
        "selector_disagreements": sum(row["selector_disagreed"] for row in checked),
        "mean_adaptive_allocation_by_action_rank": [
            statistics.mean(row["allocation_by_action"][rank] for row in checked)
            for rank in range(12)
        ],
        "disposition": disposition,
        "gate": {
            "pass": "mean <= -1.0 and bootstrap 95% CI upper < 0",
            "evidence_against": "bootstrap 95% CI lower > 0",
            "otherwise": "inconclusive",
        },
        "roots": checked,
    }
    output_path.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in result.items() if key != "roots"}, indent=2))
    return result


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("stage", choices=("development", "heldout"))
    analyze(parser.parse_args().stage)


if __name__ == "__main__":
    main()
