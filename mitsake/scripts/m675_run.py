"""Run frozen M675 exact development or gated heldout fixtures."""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
ANALYSIS_FREEZE = EXP / "M-675_analysis_source_freeze_v7.json"
COHORT_FREEZE = EXP / "M-675_cohort_freeze.json"
COHORT = EXP / "M-675_public_cohort.json"

from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.m675_exact_search import (
    SearchBudget,
    clairvoyant_value,
    observation_consistent_value,
    public_state_to_template,
    worlds_from_public_state,
)


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_freezes() -> tuple[dict, dict]:
    frozen = json.loads(ANALYSIS_FREEZE.read_text(encoding="utf-8"))
    recorded = frozen.pop("freeze_sha256")
    canonical = json.dumps(frozen, sort_keys=True, separators=(",", ":")).encode()
    if hashlib.sha256(canonical).hexdigest() != recorded:
        raise RuntimeError("M675 analysis freeze checksum mismatch")
    for relative, expected in frozen["source_sha256"].items():
        if sha(ROOT / relative) != expected:
            raise RuntimeError(f"M675 source changed after freeze: {relative}")
    cohort_freeze = json.loads(COHORT_FREEZE.read_text(encoding="utf-8"))
    cf = cohort_freeze.pop("freeze_sha256")
    encoded = json.dumps(cohort_freeze, sort_keys=True, separators=(",", ":")).encode()
    if hashlib.sha256(encoded).hexdigest() != cf:
        raise RuntimeError("M675 cohort-freeze checksum mismatch")
    if sha(COHORT) != cohort_freeze["cohort_sha256"]:
        raise RuntimeError("M675 public cohort changed after freeze")
    frozen["freeze_sha256"] = recorded
    cohort_freeze["freeze_sha256"] = cf
    return frozen, cohort_freeze


def atom(fraction: Fraction | None) -> dict | None:
    if fraction is None:
        return None
    return {"numerator": fraction.numerator, "denominator": fraction.denominator}


def run(stage: str) -> None:
    frozen, cohort_freeze = verify_freezes()
    if stage == "heldout":
        dev_path = EXP / "M-675_development_analysis_freeze.json"
        if not dev_path.exists():
            raise RuntimeError("heldout is sealed until the development analysis freeze exists")
        dev = json.loads(dev_path.read_text(encoding="utf-8"))
        dev_hash = dev.pop("freeze_sha256")
        encoded = json.dumps(dev, sort_keys=True, separators=(",", ":")).encode()
        if hashlib.sha256(encoded).hexdigest() != dev_hash:
            raise RuntimeError("development analysis freeze checksum mismatch")
        if (dev.get("analysis_source_freeze_sha256") != frozen["freeze_sha256"]
                or dev.get("cohort_freeze_sha256") != cohort_freeze["freeze_sha256"]
                or not dev.get("continue_to_heldout")):
            raise RuntimeError("development gate does not authorize heldout stage")
    payload = json.loads(COHORT.read_text(encoding="utf-8"))
    selected = cohort_freeze["selected"][stage]
    rows_by_id = {(r["source_seed"], r["turn_index"]): r for r in payload["rows"]}
    lex = get_cached_lexicon(default_lexicon_path())
    path = EXP / f"M-675_{stage}_exact_results_v7.json"
    if path.exists():
        previous = json.loads(path.read_text(encoding="utf-8"))
        if previous.get("analysis_source_freeze_sha256") != frozen["freeze_sha256"] or previous.get("cohort_freeze_sha256") != cohort_freeze["freeze_sha256"]:
            raise RuntimeError("existing M675 results belong to different frozen inputs")
        if previous.get("complete"):
            raise FileExistsError(f"M675 {stage} results are already complete")
        results = list(previous.get("results", []))
    else:
        results = []
    completed_ids = {(r["source_seed"], r["turn_index"]) for r in results}
    started = time.monotonic()
    for item in selected:
        identity = (item["source_seed"], item["turn_index"])
        if identity in completed_ids:
            continue
        row = rows_by_id[identity]
        template = public_state_to_template(row, lex)
        worlds = worlds_from_public_state(template, root_player=row["player"])
        record = {
            "source_seed": identity[0], "turn_index": identity[1],
            "hidden_worlds": len(worlds), "legal_plays": row["legal_play_count"],
            "status": "RUNNING",
        }
        try:
            budget = SearchBudget()
            begin = time.monotonic()
            consistent = observation_consistent_value(
                worlds, root_player=row["player"], root_decisions=2, budget=budget
            )
            record["observation_consistent"] = atom(consistent)
            record["consistent_expansions"] = budget.expansions
            record["consistent_seconds"] = time.monotonic() - begin
            budget = SearchBudget()
            begin = time.monotonic()
            clairvoyant = clairvoyant_value(
                worlds, root_player=row["player"], root_decisions=2, budget=budget
            )
            record["clairvoyant"] = atom(clairvoyant)
            record["clairvoyant_expansions"] = budget.expansions
            record["clairvoyant_seconds"] = time.monotonic() - begin
            record["gap"] = atom(clairvoyant - consistent)
            record["status"] = "EXACT"
            if clairvoyant < consistent:
                record["status"] = "ORACLE_INVARIANT_FAILURE"
        except (TimeoutError, MemoryError) as exc:
            record["status"] = "RESOURCE_CAP"
            record["failure"] = f"{type(exc).__name__}: {exc}"
        results.append(record)
        out = {
            "experiment": "M675", "stage": stage, "complete": False,
            "analysis_source_freeze_sha256": frozen["freeze_sha256"],
            "cohort_freeze_sha256": cohort_freeze["freeze_sha256"],
            "elapsed_seconds": time.monotonic() - started,
            "results": results,
        }
        temp = path.with_suffix(".json.tmp")
        temp.write_text(json.dumps(out, sort_keys=True, indent=2) + "\n", encoding="utf-8")
        temp.replace(path)
        print(json.dumps(record, sort_keys=True), flush=True)
    out["complete"] = True
    out["elapsed_seconds"] = time.monotonic() - started
    temp = path.with_suffix(".json.tmp")
    temp.write_text(json.dumps(out, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    temp.replace(path)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("stage", choices=("development", "heldout"))
    run(parser.parse_args().stage)


if __name__ == "__main__":
    main()
