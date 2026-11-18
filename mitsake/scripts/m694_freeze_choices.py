"""Hash all M694 search choices before computing any heldout utility values."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
OUT = EXP / "M-694_training_choices_freeze.json"


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    if OUT.exists():
        raise FileExistsError(OUT)
    gate = json.loads((EXP / "M-694_development_gate.json").read_text(encoding="utf-8"))
    if gate.get("continue_to_heldout_training") is not True:
        raise RuntimeError("M694 choices cannot freeze before development feasibility passes")
    choices = {}
    hashes = {}
    for stage in ("development", "heldout"):
        train_path = EXP / f"M-694_{stage}_training.json"
        cohort_path = EXP / f"M-694_{stage}_cohort.json"
        cohort_freeze_path = EXP / f"M-694_{stage}_cohort_freeze.json"
        training = json.loads(train_path.read_text(encoding="utf-8"))
        cohort = json.loads(cohort_path.read_text(encoding="utf-8"))
        cf = json.loads(cohort_freeze_path.read_text(encoding="utf-8"))
        if (len(training.get("results", [])) != 10
                or training.get("complete_roots", 0) < 8
                or cf.get("cohort_file_sha256") != digest(cohort_path)):
            raise RuntimeError(f"M694 {stage} training/cohort below preregistered gate")
        root_map = {(r["source_seed"], r["turn_index"]): r for r in cohort["roots"]}
        stage_rows = []
        for result in training["results"]:
            if result.get("status") != "COMPLETE":
                continue
            key = (result["source_seed"], result["turn_index"])
            if key not in root_map or result.get("public_root_sha256") != root_map[key]["public_root_sha256"]:
                raise RuntimeError("M694 training choice root mismatch")
            arm_choices = {}
            for arm in ("treatment", "control"):
                reps = result["training"][arm]
                if len(reps) != 5 or any(rep.get("simulation_count") != 512 for rep in reps):
                    raise RuntimeError("M694 incomplete training choices")
                arm_choices[arm] = [{
                    "repetition": rep["repetition"],
                    "selected_root_index": rep["selected_root_index"],
                    "selected_action": rep["selected_action"],
                    "scenario_seeds_sha256": hashlib.sha256(json.dumps(
                        rep["scenario_seeds"], separators=(",", ":")).encode()).hexdigest(),
                } for rep in reps]
            stage_rows.append({"source_seed": key[0], "turn_index": key[1],
                               "public_root_sha256": result["public_root_sha256"],
                               "treatment": arm_choices["treatment"],
                               "control": arm_choices["control"]})
        if len(stage_rows) < 8:
            raise RuntimeError(f"M694 {stage} has fewer than eight complete frozen policies")
        choices[stage] = stage_rows
        hashes[stage] = {
            "training_results_sha256": digest(train_path),
            "cohort_sha256": digest(cohort_path),
            "cohort_freeze_sha256": digest(cohort_freeze_path),
        }
    if hashes["development"]["training_results_sha256"] != gate["training_results_sha256"]:
        raise RuntimeError("M694 development gate input hash changed")
    payload = {
        "experiment": "M694", "status": "ALL_TRAINING_CHOICES_FROZEN",
        "development_gate_sha256": digest(EXP / "M-694_development_gate.json"),
        "input_hashes": hashes, "choice_count": {k: len(v) for k, v in choices.items()},
        "choices": choices, "heldout_utility_values_opened": False,
    }
    payload["freeze_sha256"] = hashlib.sha256(
        json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    OUT.write_text(json.dumps(payload, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": payload["status"], "choice_count": payload["choice_count"],
                      "freeze_sha256": payload["freeze_sha256"]}, indent=2))


if __name__ == "__main__":
    main()
