"""Single checkpointed continuation for the frozen M682 development roots."""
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
ORIGINAL = EXP / "M-682_implementation_freeze.json"
CONTINUATION = EXP / "M-682_development_continuation_freeze.json"
COHORT = EXP / "M-682_public_cohort.json"
COHORT_FREEZE = EXP / "M-682_cohort_freeze.json"
PARTIAL = EXP / "M-682_development_exact_results.json"
BACKUP = EXP / "M-682_development_interrupted_results.json"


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


def verify() -> tuple[dict, dict, dict, dict]:
    continuation = json.loads(CONTINUATION.read_text(encoding="utf-8"))
    recorded = continuation.pop("freeze_sha256", None)
    canonical = json.dumps(continuation, sort_keys=True, separators=(",", ":")).encode()
    if hashlib.sha256(canonical).hexdigest() != recorded:
        raise SystemExit("M682 continuation freeze checksum mismatch")
    continuation["freeze_sha256"] = recorded
    for item in continuation["continuation_sources"]:
        path = ROOT / item["path"]
        if path.stat().st_size != item["bytes"] or digest(path) != item["sha256"]:
            raise SystemExit(f"M682 continuation source changed: {item['path']}")
    if digest(ORIGINAL) != continuation["original_implementation_freeze_sha256"]:
        raise SystemExit("original M682 implementation freeze changed")
    if digest(COHORT_FREEZE) != continuation["cohort_freeze_sha256"]:
        raise SystemExit("M682 cohort freeze changed")
    if digest(PARTIAL) != continuation["partial_result_sha256"]:
        raise SystemExit("M682 partial checkpoint changed after continuation freeze")

    original = json.loads(ORIGINAL.read_text(encoding="utf-8"))
    original_hash = original.pop("freeze_sha256", None)
    original_canonical = json.dumps(original, sort_keys=True, separators=(",", ":")).encode()
    if hashlib.sha256(original_canonical).hexdigest() != original_hash:
        raise SystemExit("original M682 implementation freeze checksum mismatch")
    original["freeze_sha256"] = original_hash
    for item in original["frozen_files"]:
        path = ROOT / item["path"]
        if path.stat().st_size != item["bytes"] or digest(path) != item["sha256"]:
            raise SystemExit(f"original M682 source changed: {item['path']}")
    cohort_freeze = json.loads(COHORT_FREEZE.read_text(encoding="utf-8"))
    cohort_freeze_hash = cohort_freeze.pop("freeze_sha256", None)
    cohort_freeze_canonical = json.dumps(
        cohort_freeze, sort_keys=True, separators=(",", ":")
    ).encode()
    if hashlib.sha256(cohort_freeze_canonical).hexdigest() != cohort_freeze_hash:
        raise SystemExit("M682 cohort freeze checksum mismatch")
    cohort_freeze["freeze_sha256"] = cohort_freeze_hash
    cohort = json.loads(COHORT.read_text(encoding="utf-8"))
    cohort_hash = cohort.pop("cohort_sha256", None)
    encoded = json.dumps(cohort, sort_keys=True, separators=(",", ":")).encode()
    if hashlib.sha256(encoded).hexdigest() != cohort_hash:
        raise SystemExit("M682 cohort checksum mismatch")
    cohort["cohort_sha256"] = cohort_hash
    if cohort_freeze["implementation_freeze_sha256"] != digest(ORIGINAL):
        raise SystemExit("M682 cohort is not from the original implementation freeze")

    partial = json.loads(PARTIAL.read_text(encoding="utf-8"))
    if partial.get("complete") or partial.get("stage") != "development":
        raise SystemExit("M682 result is not the frozen partial development checkpoint")
    keys = [(row["source_seed"], row["turn_index"]) for row in partial["results"]]
    if keys != [tuple(key) for key in continuation["partial_roots"]]:
        raise SystemExit("M682 partial root records differ from continuation freeze")
    if partial["implementation_freeze_sha256"] != digest(ORIGINAL):
        raise SystemExit("partial M682 results have unexpected source provenance")
    if partial["cohort_freeze_sha256"] != digest(COHORT_FREEZE):
        raise SystemExit("partial M682 results have unexpected cohort provenance")
    return original, cohort_freeze, cohort, partial


def run() -> None:
    original, frozen_cohort, cohort, partial = verify()
    if BACKUP.exists():
        raise FileExistsError(f"refusing to overwrite interrupted checkpoint: {BACKUP}")
    BACKUP.write_bytes(PARTIAL.read_bytes())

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
    lex = get_cached_lexicon(original["lexicon_path"])
    rows_by_id = {(row["source_seed"], row["turn_index"]): row for row in cohort["rows"]}
    selected = frozen_cohort["selected"]["development"]
    results = list(partial["results"])
    completed_keys = {(row["source_seed"], row["turn_index"]) for row in results}
    started = time.monotonic()
    previous_elapsed = float(partial.get("elapsed_seconds", 0.0))

    for frozen_root in selected:
        key = frozen_root["source_seed"], frozen_root["turn_index"]
        if key in completed_keys:
            continue
        row = rows_by_id[key]
        record = {"source_seed": key[0], "turn_index": key[1], "status": "RUNNING"}
        try:
            template = public_state_to_template(row, lex)
            public_world_count = len(
                worlds_from_public_state(template, root_player=row["player"])
            )
            actions = top_equity_candidates(template, 8)
            if [action_record(move) for move in actions] != frozen_root["candidate_actions"]:
                raise RuntimeError("regenerated M682 candidate support differs from freeze")
            budget = SearchBudget()
            begin = time.monotonic()
            exact_values = tuple(
                physical_index_value(
                    template, root_player=row["player"], action=action, budget=budget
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
                        template, root_player=row["player"], actions=actions,
                        root_id=root_id, repetition=repetition, arm=arm,
                        scenario_index=scenario_index,
                    )
                    low, high = bounds[arm]
                    if not low <= value <= high:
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

        if record["status"] == "RUNNING":
            raise AssertionError("M682 continuation reached an unclassified root")
        results.append(record)
        completed_keys.add(key)
        payload = {
            "experiment": "M682",
            "stage": "development",
            "complete": False,
            "implementation_freeze_sha256": digest(ORIGINAL),
            "cohort_freeze_sha256": digest(COHORT_FREEZE),
            "continuation_freeze_sha256": digest(CONTINUATION),
            "elapsed_seconds": previous_elapsed + time.monotonic() - started,
            "results": results,
        }
        temp = PARTIAL.with_suffix(".json.tmp")
        temp.write_text(json.dumps(payload, sort_keys=True, indent=2) + "\n", encoding="utf-8")
        temp.replace(PARTIAL)
        print(json.dumps({
            "source_seed": key[0], "turn_index": key[1],
            "status": record["status"],
            "oracle_expansions": record.get("oracle_expansions"),
            "oracle_seconds": record.get("oracle_seconds"),
            "record_count": len(results),
        }, sort_keys=True), flush=True)

    if len(results) != 12:
        raise SystemExit(f"M682 development continuation ended with {len(results)}/12 roots")
    payload["complete"] = True
    temp = PARTIAL.with_suffix(".json.tmp")
    temp.write_text(json.dumps(payload, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    temp.replace(PARTIAL)


if __name__ == "__main__":
    run()
