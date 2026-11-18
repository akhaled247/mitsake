"""Frozen read-only analysis of the completed M655 local resource screen."""

from __future__ import annotations

import hashlib
import json
import statistics
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
VAULT = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
RAW = VAULT / "M-655_retry1_resource_screen.json"
CODE_FREEZE = VAULT / "M-655_retry1_implementation_freeze_v2.json"
ROOT_FREEZE = VAULT / "M-655_retry1_root_freeze_v2.json"
OUTPUT = VAULT / "M-655_retry1_resource_analysis.json"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def arm_summary(arm_rows: list[dict]) -> dict:
    rows = [row for arm in arm_rows for row in arm["rows"]]
    return {
        "games": len(arm_rows),
        "decisions": len(rows),
        "full_trials": sum(int(row["depth2_trials_full"]) for row in rows),
        "fallback_trials": sum(int(row["depth2_trials_fallback_depth1"]) for row in rows),
        "cap_hits": sum(int(bool(row["depth2_cap_hit"])) for row in rows),
        "cap_meter_elapsed_ms": round(sum(float(row["cap_meter_elapsed_ms"]) for row in rows), 6),
        "root_movegen_ms": round(sum(float(row["root_movegen_ms"]) for row in rows), 6),
        "native_search_call_ms": round(sum(float(row["native_search_call_ms"]) for row in rows), 6),
        "cap_overrun_decisions": sum(
            float(row["cap_meter_elapsed_ms"]) > float(row["requested_cap_ms"])
            for row in rows
        ),
    }


def main() -> None:
    raw = json.loads(RAW.read_text(encoding="utf-8"))
    code_freeze = json.loads(CODE_FREEZE.read_text(encoding="utf-8"))
    root_freeze = json.loads(ROOT_FREEZE.read_text(encoding="utf-8"))
    errors = []
    if raw.get("experiment_id") != "M-655-retry1":
        errors.append("wrong raw experiment id")
    if raw.get("implementation_freeze_sha256") != sha256(CODE_FREEZE):
        errors.append("raw result references different implementation freeze")
    if raw.get("root_freeze_sha256") != sha256(ROOT_FREEZE):
        errors.append("raw result references different root freeze")
    if root_freeze.get("implementation_freeze_sha256") != sha256(CODE_FREEZE):
        errors.append("root freeze references different implementation freeze")
    if len(raw.get("results", [])) != 5:
        errors.append("expected five held-out groups")
    all_arms: dict[str, list[dict]] = {"control": [], "treatment": []}
    paired_rows = []
    for group in raw.get("results", []):
        seed = int(group.get("seed", -1))
        for arm_name in ("control", "treatment"):
            arm = group.get(arm_name)
            if not isinstance(arm, dict):
                errors.append(f"missing {arm_name} for seed {seed}")
                continue
            all_arms[arm_name].append(arm)
            rows = arm.get("rows", [])
            if len(rows) != 4 or arm.get("decisions") != 4:
                errors.append(f"wrong decision count for {arm_name}, seed {seed}")
            if arm.get("seed") != seed or arm.get("split") != "heldout":
                errors.append(f"identity/split mismatch for {arm_name}, seed {seed}")
            credits = float(arm.get("credits_ms", 0.0))
            charged = float(arm.get("charged_cap_meter_ms", 0.0))
            balance = float(arm.get("ending_balance_ms", 0.0))
            if abs(charged + balance - credits) > 1e-6 or not arm.get("conserved"):
                errors.append(f"ledger conservation failure for {arm_name}, seed {seed}")
            for index, row in enumerate(rows):
                if row.get("seed") != seed or row.get("root_index") != index:
                    errors.append(f"root identity mismatch for {arm_name}, seed {seed}, root {index}")
                if float(row.get("requested_cap_ms", float("inf"))) > float(raw["hard_cap_ms"]):
                    errors.append(f"hard cap exceeded for {arm_name}, seed {seed}, root {index}")
                if float(row.get("native_search_call_ms", 0.0)) <= 0.0:
                    errors.append(f"native Rust telemetry absent for {arm_name}, seed {seed}, root {index}")
                if float(row.get("cap_meter_elapsed_ms", 0.0)) <= 0.0:
                    errors.append(f"cap-meter telemetry absent for {arm_name}, seed {seed}, root {index}")
        if "control" in group and "treatment" in group:
            c = group["control"]["rows"]
            t = group["treatment"]["rows"]
            if len(c) == len(t) == 4:
                paired_rows.append({
                    "seed": seed,
                    "control_full_trials": sum(int(x["depth2_trials_full"]) for x in c),
                    "treatment_full_trials": sum(int(x["depth2_trials_full"]) for x in t),
                    "control_cap_meter_ms": round(sum(float(x["cap_meter_elapsed_ms"]) for x in c), 6),
                    "treatment_cap_meter_ms": round(sum(float(x["cap_meter_elapsed_ms"]) for x in t), 6),
                    "treatment_ending_balance_ms": group["treatment"]["ending_balance_ms"],
                    "move_agreement": sum(a["move"] == b["move"] for a, b in zip(c, t)),
                })
    integrity_pass = not errors and len(paired_rows) == 5
    if integrity_pass:
        control = arm_summary(all_arms["control"])
        treatment = arm_summary(all_arms["treatment"])
        ratio = treatment["full_trials"] / control["full_trials"] if control["full_trials"] else None
        no_treatment_debt = all(row["treatment_ending_balance_ms"] >= -1e-7 for row in paired_rows)
        gate_pass = (
            ratio is not None
            and ratio >= 1.5
            and no_treatment_debt
            and treatment["cap_meter_elapsed_ms"] <= sum(float(a["credits_ms"]) for a in all_arms["treatment"]) + 1e-6
        )
        deltas = [row["treatment_full_trials"] - row["control_full_trials"] for row in paired_rows]
        analysis = {
            "experiment_id": "M-655-retry1",
            "integrity": "PASS",
            "resource_mechanism_gate": "PASS" if gate_pass else "FAIL",
            "strength_claim": False,
            "control": control,
            "treatment": treatment,
            "full_trial_ratio": ratio,
            "treatment_nonnegative_balance_gate": no_treatment_debt,
            "paired_game_trial_deltas": deltas,
            "mean_paired_delta_trials": statistics.mean(deltas),
            "paired_delta_range": [min(deltas), max(deltas)],
            "move_agreement_by_game": [row["move_agreement"] for row in paired_rows],
            "groups": paired_rows,
            "thresholds": {"minimum_trial_ratio": 1.5, "base_credit_ms_per_decision": raw["base_credit_ms"], "hard_cap_ms": raw["hard_cap_ms"]},
            "interpretation": "resource/work evidence on five exogenous local root streams only; no playing-strength inference",
        }
    else:
        analysis = {"experiment_id": "M-655-retry1", "integrity": "FAIL", "outcome_statistics_emitted": False, "errors": errors}
    OUTPUT.write_text(json.dumps(analysis, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "output": str(OUTPUT.relative_to(ROOT)),
        "integrity": analysis["integrity"],
        "resource_mechanism_gate": analysis.get("resource_mechanism_gate"),
        "full_trial_ratio": analysis.get("full_trial_ratio"),
        "errors": errors,
    }, indent=2))


if __name__ == "__main__":
    main()
