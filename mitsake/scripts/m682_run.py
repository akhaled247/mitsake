"""One-shot M682 fixed-budget development or heldout decision-regret run."""
from __future__ import annotations

import hashlib
import json
import sys
import time
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
IMPLEMENTATION = EXP / "M-682_implementation_freeze.json"
COHORT = EXP / "M-682_public_cohort.json"
COHORT_FREEZE = EXP / "M-682_cohort_freeze.json"
DEV_FREEZE = EXP / "M-682_development_analysis_freeze.json"


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def atom(value: Fraction) -> dict:
    return {"numerator": value.numerator, "denominator": value.denominator}


def action_record(move) -> dict:
    return {
        "kind": move.kind,
        "placements": [[p.row, p.col, p.letter, p.is_blank] for p in move.placements],
        "score": move.score,
        "words": list(move.words),
        "main_word": move.main_word,
        "direction": move.direction,
        "row": move.row,
        "col": move.col,
    }


def verify_inputs():
    implementation = json.loads(IMPLEMENTATION.read_text(encoding="utf-8"))
    for item in implementation["frozen_files"]:
        path = ROOT / item["path"]
        if path.stat().st_size != item["bytes"] or digest(path) != item["sha256"]:
            raise SystemExit(f"frozen M682 source changed: {item['path']}")
    for path_key, size_key, hash_key in (
        ("native_extension", "native_bytes", "native_sha256"),
        ("lexicon_path", "lexicon_bytes", "lexicon_sha256"),
        ("leave_table_path", "leave_table_bytes", "leave_table_sha256"),
    ):
        path = Path(implementation[path_key])
        if path.stat().st_size != implementation[size_key] or digest(path) != implementation[hash_key]:
            raise SystemExit(f"frozen M682 input changed: {path_key}")
    if digest(EXP / "M-682_interval_coverage.json") != implementation["synthetic_coverage_result_sha256"]:
        raise SystemExit("M682 synthetic interval coverage artifact changed")
    scenario_audit_path = EXP / "M-682_scenario_audit.json"
    scenario_audit = json.loads(scenario_audit_path.read_text(encoding="utf-8"))
    if (scenario_audit.get("status") != "PASS"
            or digest(scenario_audit_path) != implementation["scenario_audit_result_sha256"]):
        raise SystemExit("M682 fixed-seed scenario audit missing, failed, or changed")
    cohort_freeze = json.loads(COHORT_FREEZE.read_text(encoding="utf-8"))
    freeze_hash = cohort_freeze.pop("freeze_sha256", None)
    freeze_canonical = json.dumps(cohort_freeze, sort_keys=True, separators=(",", ":")).encode()
    if hashlib.sha256(freeze_canonical).hexdigest() != freeze_hash:
        raise SystemExit("M682 cohort freeze checksum mismatch")
    cohort_freeze["freeze_sha256"] = freeze_hash
    cohort = json.loads(COHORT.read_text(encoding="utf-8"))
    cohort_hash = cohort.pop("cohort_sha256", None)
    encoded = json.dumps(cohort, sort_keys=True, separators=(",", ":")).encode()
    if hashlib.sha256(encoded).hexdigest() != cohort_hash:
        raise SystemExit("M682 cohort checksum mismatch")
    cohort["cohort_sha256"] = cohort_hash
    if cohort_freeze["cohort_sha256"] != digest(COHORT):
        raise SystemExit("M682 cohort changed after root freeze")
    if cohort_freeze["implementation_freeze_sha256"] != digest(IMPLEMENTATION):
        raise SystemExit("M682 cohort and implementation freeze disagree")
    return implementation, cohort_freeze, cohort


def verify_dev_freeze():
    dev = json.loads(DEV_FREEZE.read_text(encoding="utf-8"))
    recorded = dev.pop("freeze_sha256", None)
    encoded = json.dumps(dev, sort_keys=True, separators=(",", ":")).encode()
    if hashlib.sha256(encoded).hexdigest() != recorded:
        raise SystemExit("M682 development analysis freeze checksum mismatch")
    dev["freeze_sha256"] = recorded
    if digest(EXP / "M-682_development_exact_results.json") != dev["development_result_sha256"]:
        raise SystemExit("M682 development results changed after freeze")
    if dev.get("cohort_freeze_sha256") != digest(COHORT_FREEZE):
        raise SystemExit("M682 development freeze belongs to another cohort")
    if dev.get("oracle_mismatches", 1):
        raise SystemExit("M682 development oracle mismatches block heldout")
    if not dev.get("continue_to_heldout"):
        raise SystemExit("M682 development feasibility gate blocks heldout")
    return dev


def run(stage: str) -> None:
    implementation, frozen_cohort, cohort = verify_inputs()
    if stage == "heldout":
        verify_dev_freeze()
    out = EXP / f"M-682_{stage}_exact_results.json"
    if out.exists():
        raise FileExistsError(f"refusing to repeat M682 {stage} evaluation")

    from scrabble_engine.lexicon import get_cached_lexicon
    from scrabble_engine.m675_exact_search import (
        SearchBudget, public_state_to_template, worlds_from_public_state,
    )
    from scrabble_engine.m682_bai import (
        EVALUATION_BUDGET, confidence_bound_lucb, equal_allocation,
        reward_bounds, top_equity_candidates,
    )
    from scrabble_engine.m682_oracle import physical_index_value
    from scrabble_engine.m682_rollout import common_scenario_sample
    from scrabble_engine.rules import Placement
    from scrabble_engine.moves import Move

    lex = get_cached_lexicon(implementation["lexicon_path"])
    rows_by_id = {(row["source_seed"], row["turn_index"]): row for row in cohort["rows"]}
    selected = frozen_cohort["selected"][stage]
    results = []
    started = time.monotonic()
    for frozen_root in selected:
        key = frozen_root["source_seed"], frozen_root["turn_index"]
        row = rows_by_id[key]
        record = {
            "source_seed": key[0],
            "turn_index": key[1],
            "status": "RUNNING",
        }
        try:
            template = public_state_to_template(row, lex)
            public_world_count = len(worlds_from_public_state(template, root_player=row["player"]))
            actions = top_equity_candidates(template, 8)
            if [action_record(move) for move in actions] != frozen_root["candidate_actions"]:
                raise RuntimeError("regenerated M682 candidate support differs from freeze")
            budget = SearchBudget()
            begin = time.monotonic()
            exact_values = tuple(
                physical_index_value(
                    template,
                    root_player=row["player"],
                    action=action,
                    budget=budget,
                )
                for action in actions
            )
            oracle_seconds = time.monotonic() - begin
            bounds = tuple(reward_bounds(template.board, action) for action in actions)
            root_id = f"{key[0]}:{key[1]}"
            treatment_rows = []
            control_rows = []
            for repetition in range(20):
                def sample(arm: int, scenario_index: int) -> int:
                    value = common_scenario_sample(
                        template,
                        root_player=row["player"],
                        actions=actions,
                        root_id=root_id,
                        repetition=repetition,
                        arm=arm,
                        scenario_index=scenario_index,
                    )
                    lo, hi = bounds[arm]
                    if not lo <= value <= hi:
                        raise AssertionError("sample reward escaped its board-specific bound")
                    return value

                treatment = confidence_bound_lucb(
                    8, sample, bounds, budget=EVALUATION_BUDGET
                )
                control = equal_allocation(8, sample, budget=EVALUATION_BUDGET)
                best_value = max(exact_values)
                treatment_regret = best_value - exact_values[treatment.selected_arm]
                control_regret = best_value - exact_values[control.selected_arm]
                treatment_rows.append({
                    "selected_arm": treatment.selected_arm,
                    "sample_counts": list(treatment.sample_counts),
                    "sample_means": list(treatment.sample_means),
                    "lower_bounds": list(treatment.lower_bounds),
                    "upper_bounds": list(treatment.upper_bounds),
                    "regret": atom(treatment_regret),
                })
                control_rows.append({
                    "selected_arm": control.selected_arm,
                    "sample_counts": list(control.sample_counts),
                    "sample_means": list(control.sample_means),
                    "regret": atom(control_regret),
                })
            record.update({
                "status": "EXACT",
                "legal_play_count": row["legal_play_count"],
                "hidden_world_count": public_world_count,
                "candidate_actions": frozen_root["candidate_actions"],
                "exact_arm_values": [atom(value) for value in exact_values],
                "reward_bounds": [list(pair) for pair in bounds],
                "oracle_expansions": budget.expansions,
                "oracle_seconds": oracle_seconds,
                "treatment": treatment_rows,
                "control": control_rows,
            })
        except (TimeoutError, MemoryError) as exc:
            record.update(status="RESOURCE_CAP", failure=f"{type(exc).__name__}: {exc}")
        except Exception as exc:
            record.update(status="INTEGRITY_FAILURE", failure=f"{type(exc).__name__}: {exc}")
        results.append(record)
        payload = {
            "experiment": "M682",
            "stage": stage,
            "complete": False,
            "implementation_freeze_sha256": digest(IMPLEMENTATION),
            "cohort_freeze_sha256": digest(COHORT_FREEZE),
            "elapsed_seconds": time.monotonic() - started,
            "results": results,
        }
        temp = out.with_suffix(".json.tmp")
        temp.write_text(json.dumps(payload, sort_keys=True, indent=2) + "\n", encoding="utf-8")
        temp.replace(out)
        print(json.dumps({
            "source_seed": key[0],
            "turn_index": key[1],
            "status": record["status"],
            "oracle_expansions": record.get("oracle_expansions"),
            "oracle_seconds": record.get("oracle_seconds"),
        }, sort_keys=True), flush=True)
    payload["complete"] = True
    temp = out.with_suffix(".json.tmp")
    temp.write_text(json.dumps(payload, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    temp.replace(out)


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in {"development", "heldout"}:
        raise SystemExit("usage: m682_run.py development|heldout")
    run(sys.argv[1])
