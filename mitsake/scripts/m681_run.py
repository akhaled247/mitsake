"""Run one frozen M681 exact-value split exactly once."""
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
IMPLEMENTATION = EXP / "M-681_implementation_freeze.json"
COHORT = EXP / "M-681_public_cohort.json"
COHORT_FREEZE = EXP / "M-681_cohort_freeze.json"
DEV_FREEZE = EXP / "M-681_development_analysis_freeze.json"


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def atom(value: Fraction) -> dict:
    return {"numerator": value.numerator, "denominator": value.denominator}


def verify() -> tuple[dict, dict, dict]:
    implementation = json.loads(IMPLEMENTATION.read_text(encoding="utf-8"))
    for item in implementation["frozen_files"]:
        path = ROOT / item["path"]
        if path.stat().st_size != item["bytes"] or digest(path) != item["sha256"]:
            raise SystemExit(f"implementation source changed: {item['path']}")
    leaves = Path(implementation["leave_table_path"])
    if leaves.stat().st_size != implementation["leave_table_bytes"] or digest(leaves) != implementation["leave_table_sha256"]:
        raise SystemExit("frozen static-equity leave table changed")
    for path_key, size_key, hash_key, label in (
        ("native_extension", "native_bytes", "native_sha256", "native extension"),
        ("lexicon_path", "lexicon_bytes", "lexicon_sha256", "lexicon"),
    ):
        path = Path(implementation[path_key])
        if path.stat().st_size != implementation[size_key] or digest(path) != implementation[hash_key]:
            raise SystemExit(f"frozen {label} changed")
    cohort_freeze = json.loads(COHORT_FREEZE.read_text(encoding="utf-8"))
    cohort = json.loads(COHORT.read_text(encoding="utf-8"))
    cohort_hash = cohort.pop("cohort_sha256", None)
    canonical = json.dumps(cohort, sort_keys=True, separators=(",", ":")).encode()
    if hashlib.sha256(canonical).hexdigest() != cohort_hash:
        raise SystemExit("public cohort checksum mismatch")
    cohort["cohort_sha256"] = cohort_hash
    if cohort_freeze["cohort_sha256"] != digest(COHORT):
        raise SystemExit("cohort changed after public-ranking freeze")
    if cohort_freeze["implementation_freeze_sha256"] != digest(IMPLEMENTATION):
        raise SystemExit("cohort and implementation freeze disagree")
    return implementation, cohort_freeze, cohort


def run(stage: str) -> None:
    implementation, cohort_freeze, cohort = verify()
    if stage == "heldout":
        if not DEV_FREEZE.is_file():
            raise SystemExit("heldout remains sealed until development analysis is frozen")
        dev = json.loads(DEV_FREEZE.read_text(encoding="utf-8"))
        if dev.get("cohort_freeze_sha256") != digest(COHORT_FREEZE):
            raise SystemExit("development analysis freeze is not bound to this cohort")
        dev_hash = dev.pop("freeze_sha256", None)
        canonical_dev = json.dumps(dev, sort_keys=True, separators=(",", ":")).encode()
        if hashlib.sha256(canonical_dev).hexdigest() != dev_hash:
            raise SystemExit("development analysis freeze checksum mismatch")
        dev["freeze_sha256"] = dev_hash
        if digest(EXP / "M-681_development_exact_results.json") != dev["development_result_sha256"]:
            raise SystemExit("development exact values changed after freeze")
        if dev.get("summary", {}).get("oracle_mismatches", 1) != 0:
            raise SystemExit("development oracle mismatch blocks heldout values")
    out = EXP / f"M-681_{stage}_exact_results.json"
    if out.exists():
        raise FileExistsError(f"refusing to repeat M681 {stage}: {out}")

    from scrabble_engine.lexicon import get_cached_lexicon
    from scrabble_engine.m675_exact_search import (
        SearchBudget, public_state_to_template, worlds_from_public_state,
    )
    from scrabble_engine.m681_oracle import fixed_action_value
    from scrabble_engine.m681_root_policy import baseline_value, public_information_value

    lex = get_cached_lexicon(implementation["lexicon_path"])
    selected = cohort_freeze["selected"][stage]
    rows_by_key = {(row["source_seed"], row["turn_index"]): row for row in cohort["rows"]}
    results = []
    started = time.monotonic()
    for selected_root in selected:
        key = selected_root["source_seed"], selected_root["turn_index"]
        row = rows_by_key[key]
        record = {**selected_root, "status": "RUNNING"}
        try:
            template = public_state_to_template(row, lex)
            worlds = worlds_from_public_state(template, root_player=row["player"])
            budget = SearchBudget()
            begin = time.monotonic()
            treatment_move, treatment = public_information_value(
                worlds, root_player=row["player"], budget=budget
            )
            record.update(treatment=atom(treatment), treatment_move=repr(treatment_move),
                          treatment_expansions=budget.expansions,
                          treatment_seconds=time.monotonic() - begin)
            budget = SearchBudget()
            begin = time.monotonic()
            baseline_move, baseline = baseline_value(
                worlds, root_player=row["player"], budget=budget
            )
            record.update(baseline=atom(baseline), baseline_move=repr(baseline_move),
                          baseline_expansions=budget.expansions,
                          baseline_seconds=time.monotonic() - begin)
            budget = SearchBudget()
            begin = time.monotonic()
            treatment_oracle = fixed_action_value(
                template, root_player=row["player"], first_action=treatment_move,
                second_policy="optimal-information", budget=budget,
            )
            record.update(treatment_oracle=atom(treatment_oracle),
                          treatment_oracle_expansions=budget.expansions,
                          treatment_oracle_seconds=time.monotonic() - begin)
            budget = SearchBudget()
            begin = time.monotonic()
            baseline_oracle = fixed_action_value(
                template, root_player=row["player"], first_action=baseline_move,
                second_policy="greedy", budget=budget,
            )
            record.update(baseline_oracle=atom(baseline_oracle),
                          baseline_oracle_expansions=budget.expansions,
                          baseline_oracle_seconds=time.monotonic() - begin)
            record["oracle_parity"] = treatment == treatment_oracle and baseline == baseline_oracle
            record["delta"] = atom(treatment - baseline)
            record["status"] = "EXACT" if record["oracle_parity"] else "ORACLE_MISMATCH"
        except (TimeoutError, MemoryError) as exc:
            record["status"] = "RESOURCE_CAP"
            record["failure"] = f"{type(exc).__name__}: {exc}"
        results.append(record)
        payload = {
            "experiment": "M681", "stage": stage, "complete": False,
            "implementation_freeze_sha256": digest(IMPLEMENTATION),
            "cohort_freeze_sha256": digest(COHORT_FREEZE),
            "elapsed_seconds": time.monotonic() - started,
            "results": results,
        }
        tmp = out.with_suffix(".json.tmp")
        tmp.write_text(json.dumps(payload, sort_keys=True, indent=2) + "\n", encoding="utf-8")
        tmp.replace(out)
        print(json.dumps(record, sort_keys=True), flush=True)
    payload["complete"] = True
    tmp = out.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(payload, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    tmp.replace(out)


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in {"development", "heldout"}:
        raise SystemExit("usage: m681_run.py development|heldout")
    run(sys.argv[1])
