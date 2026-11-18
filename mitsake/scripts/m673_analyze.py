"""Integrity-first M673 regret-matrix analyzer for development or held-out roots."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import random
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"

from scrabble_engine.robust_reply_diagnostic import M673_REPLY_MODELS
from scrabble_engine.robust_reply_policy import minimax_regret_action


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _close(left: float, right: float, tolerance: float = 1e-9) -> bool:
    return math.isfinite(left) and math.isfinite(right) and abs(left - right) <= tolerance


def _verify_and_score(row: dict) -> dict:
    action_ids = row["root_action_ids"]
    if len(action_ids) != 12 or len(set(action_ids)) != 12:
        raise ValueError(f"{row['position_id']}: invalid root action support")
    expected = row["expected_calls"]
    if row["calls"] != expected or expected != {"baseline": 1152, "treatment": 1152, "reference": 9216}:
        raise ValueError(f"{row['position_id']}: evaluator call budget mismatch")
    baseline_values = row["baseline_selection_means"]
    treatment_values = row["treatment_selection_means"]
    reference_values = row["reference_means"]
    if list(treatment_values) != list(M673_REPLY_MODELS) or list(reference_values) != list(M673_REPLY_MODELS):
        raise ValueError(f"{row['position_id']}: model order/set mismatch")
    if any(set(matrix) != set(action_ids) for matrix in [baseline_values, *treatment_values.values(), *reference_values.values()]):
        raise ValueError(f"{row['position_id']}: incomplete action utility support")

    baseline_action = min(action_ids, key=lambda action: (-baseline_values[action], action_ids.index(action)))
    treatment_action = minimax_regret_action(
        treatment_values,
        reference_model="max_score",
        tie_order=action_ids,
    ).action
    if baseline_action != row["baseline_action"] or treatment_action != row["treatment_action"]:
        raise ValueError(f"{row['position_id']}: recorded selector action does not reproduce")

    by_model = {}
    for model in M673_REPLY_MODELS:
        reference_best = max(reference_values[model].values())
        by_model[model] = {
            "baseline": reference_best - reference_values[model][baseline_action],
            "treatment": reference_best - reference_values[model][treatment_action],
        }
    baseline_loss = max(values["baseline"] for values in by_model.values())
    treatment_loss = max(values["treatment"] for values in by_model.values())
    delta = treatment_loss - baseline_loss
    if not _close(baseline_loss, row["baseline_worst_case_regret"]):
        raise ValueError(f"{row['position_id']}: baseline regret does not reproduce")
    if not _close(treatment_loss, row["treatment_worst_case_regret"]):
        raise ValueError(f"{row['position_id']}: treatment regret does not reproduce")
    if not _close(delta, row["paired_loss_delta"]):
        raise ValueError(f"{row['position_id']}: paired loss does not reproduce")
    return {
        "position_id": row["position_id"],
        "source_game_id": row["source_game_id"],
        "profile": row["profile"],
        "baseline_action": baseline_action,
        "treatment_action": treatment_action,
        "selector_disagreed": baseline_action != treatment_action,
        "baseline_worst_case_regret": baseline_loss,
        "treatment_worst_case_regret": treatment_loss,
        "paired_loss_delta": delta,
        "regret_by_model": by_model,
    }


def _bootstrap(rows: list[dict], cohort_hash: str, stage: str, replicates: int = 10_000) -> dict:
    groups: dict[str, list[float]] = {}
    for row in rows:
        groups.setdefault(row["profile"], []).append(float(row["paired_loss_delta"]))
    if len(groups) != 3 or any(not values for values in groups.values()):
        raise ValueError("M673 bootstrap requires all three profile groups")
    seed_literal = "M673-heldout-bootstrap" if stage == "heldout" else "M673-development-bootstrap"
    seed = int.from_bytes(hashlib.sha256(f"{cohort_hash}|{seed_literal}".encode()).digest()[:8], "big")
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
    from scripts.m673_freeze import verify_cohort, verify_development

    verify_cohort()
    if stage == "heldout":
        verify_development()
    input_path = EXP / f"M-673_{stage}_utilities.json"
    output_path = EXP / f"M-673_{stage}_analysis.json"
    if output_path.exists():
        raise RuntimeError(f"M673 {stage} analysis already exists; one pass only")
    payload = json.loads(input_path.read_text(encoding="utf-8"))
    cohort_path = EXP / "M-673_position_cohort.json"
    cohort = json.loads(cohort_path.read_text(encoding="utf-8"))
    if payload.get("stage") != stage or payload.get("cohort_sha256") != digest(cohort_path):
        raise ValueError("M673 evaluation payload/cohort identity mismatch")
    rows = payload["roots"]
    if len(rows) != 15:
        raise ValueError(f"expected 15 {stage} roots, got {len(rows)}")
    if any(row.get("split") != stage for row in rows):
        raise ValueError("M673 stage contains a root from another split")
    groups = {profile: 0 for profile in ("macondo-hasty", "macondo-simming", "macondo-elite")}
    if any(row["profile"] not in groups for row in rows):
        raise ValueError("unexpected M673 source profile")
    checked = [_verify_and_score(row) for row in rows]
    for row in checked:
        groups[row["profile"]] += 1
    if groups != {profile: 5 for profile in groups}:
        raise ValueError(f"M673 {stage} profile balance mismatch: {groups}")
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
    per_profile = {
        profile: statistics.mean(row["paired_loss_delta"] for row in checked if row["profile"] == profile)
        for profile in groups
    }
    per_model = {
        model: {
            "baseline_mean_regret": statistics.mean(row["regret_by_model"][model]["baseline"] for row in checked),
            "treatment_mean_regret": statistics.mean(row["regret_by_model"][model]["treatment"] for row in checked),
        }
        for model in M673_REPLY_MODELS
    }
    result = {
        "experiment": "M673",
        "stage": stage,
        "positions": len(checked),
        "profile_counts": groups,
        "mean_treatment_minus_baseline_worst_case_regret": mean,
        "game_cluster_bootstrap": bootstrap,
        "profile_mean_deltas": per_profile,
        "mean_regret_by_model": per_model,
        "selector_disagreements": sum(row["selector_disagreed"] for row in checked),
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
    stage = parser.parse_args().stage
    analyze(stage)


if __name__ == "__main__":
    main()
