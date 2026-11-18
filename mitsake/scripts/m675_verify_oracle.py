"""Recompute frozen development trees through a disjoint physical-subset oracle."""
from __future__ import annotations

import hashlib
import json
import sys
import time
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.m675_exact_search import (
    SearchBudget, clairvoyant_value, observation_consistent_value,
    public_state_to_template, worlds_from_public_state,
)
from scrabble_engine.m675_oracle import clairvoyant_oracle, observation_consistent_oracle
from m675_run import verify_freezes


def fdata(value: Fraction) -> dict:
    return {"numerator": value.numerator, "denominator": value.denominator}


def main() -> None:
    frozen, cohort_freeze = verify_freezes()
    cohort = json.loads((EXP / "M-675_public_cohort.json").read_text(encoding="utf-8"))
    chosen = cohort_freeze["selected"]["development"]
    rows = {(r["source_seed"], r["turn_index"]): r for r in cohort["rows"]}
    lex = get_cached_lexicon(default_lexicon_path())
    out_path = EXP / "M-675_development_oracle_audit_v7.json"
    if out_path.exists():
        prior = json.loads(out_path.read_text(encoding="utf-8"))
        if prior.get("analysis_source_freeze_sha256") != frozen["freeze_sha256"] or prior.get("cohort_freeze_sha256") != cohort_freeze["freeze_sha256"]:
            raise RuntimeError("existing oracle audit is bound to different frozen inputs")
        if prior.get("complete"):
            raise FileExistsError("development oracle audit already complete")
        output = list(prior["results"])
    else:
        output = []
    done = {(x["source_seed"], x["turn_index"]) for x in output}
    started = time.monotonic()
    for item in chosen:
        key = (item["source_seed"], item["turn_index"])
        if key in done:
            continue
        template = public_state_to_template(rows[key], lex)
        worlds = worlds_from_public_state(template, root_player=rows[key]["player"])
        try:
            budget = SearchBudget()
            dp_consistent = observation_consistent_value(worlds, root_player=rows[key]["player"], budget=budget)
            dp_consistent_expansions = budget.expansions
            budget = SearchBudget()
            enum_consistent = observation_consistent_oracle(template, root_player=rows[key]["player"], budget=budget)
            enum_consistent_expansions = budget.expansions
            budget = SearchBudget()
            dp_clairvoyant = clairvoyant_value(worlds, root_player=rows[key]["player"], budget=budget)
            dp_clairvoyant_expansions = budget.expansions
            budget = SearchBudget()
            enum_clairvoyant = clairvoyant_oracle(template, root_player=rows[key]["player"], budget=budget)
            enum_clairvoyant_expansions = budget.expansions
            row = {
                "source_seed": key[0], "turn_index": key[1], "status": "EXACT",
                "dp_observation_consistent": fdata(dp_consistent),
                "oracle_observation_consistent": fdata(enum_consistent),
                "dp_clairvoyant": fdata(dp_clairvoyant),
                "oracle_clairvoyant": fdata(enum_clairvoyant),
                "consistent_match": dp_consistent == enum_consistent,
                "clairvoyant_match": dp_clairvoyant == enum_clairvoyant,
                "expansions": {
                    "dp_consistent": dp_consistent_expansions,
                    "oracle_consistent": enum_consistent_expansions,
                    "dp_clairvoyant": dp_clairvoyant_expansions,
                    "oracle_clairvoyant": enum_clairvoyant_expansions,
                },
            }
        except (TimeoutError, MemoryError) as exc:
            row = {"source_seed": key[0], "turn_index": key[1], "status": "RESOURCE_CAP", "failure": f"{type(exc).__name__}: {exc}"}
        output.append(row)
        done.add(key)
        print(json.dumps(row, sort_keys=True), flush=True)
        result = {
            "experiment": "M675", "stage": "development independent oracle audit", "complete": False,
            "analysis_source_freeze_sha256": frozen["freeze_sha256"],
            "cohort_freeze_sha256": cohort_freeze["freeze_sha256"],
            "elapsed_seconds": time.monotonic() - started, "results": output,
            "all_exact_matches": len(output) == len(chosen) and all(x.get("status") == "EXACT" and x["consistent_match"] and x["clairvoyant_match"] for x in output),
        }
        temp = out_path.with_suffix(".json.tmp")
        temp.write_text(json.dumps(result, sort_keys=True, indent=2) + "\n", encoding="utf-8")
        temp.replace(out_path)
    result = {
        "experiment": "M675", "stage": "development independent oracle audit",
        "analysis_source_freeze_sha256": frozen["freeze_sha256"],
        "cohort_freeze_sha256": cohort_freeze["freeze_sha256"],
        "elapsed_seconds": time.monotonic() - started, "results": output,
        "all_exact_matches": len(output) == len(chosen) and all(x.get("status") == "EXACT" and x["consistent_match"] and x["clairvoyant_match"] for x in output),
    }
    result["complete"] = len(output) == len(chosen)
    result["elapsed_seconds"] = time.monotonic() - started
    temp = out_path.with_suffix(".json.tmp")
    temp.write_text(json.dumps(result, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    temp.replace(out_path)
    if not result["all_exact_matches"]:
        raise SystemExit("M675 independent oracle disagreement")


if __name__ == "__main__":
    main()
