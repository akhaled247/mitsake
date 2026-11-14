"""Compare larger GADDAG-backed posterior budgets on frozen M-315 states."""

from __future__ import annotations

import argparse
import json
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scrabble_engine import native_bridge
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scripts import m324_native_budget_gate as gate


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--turn-jsonl", type=Path, required=True)
    parser.add_argument("--output-json", type=Path, required=True)
    parser.add_argument("--lexicon", default=str(default_lexicon_path()))
    args = parser.parse_args()

    import scrabble_native

    lexicon = get_cached_lexicon(args.lexicon)
    node_count = scrabble_native.init_gaddag_from_words(sorted(lexicon.words))
    original = native_bridge.native_softmax_action_probabilities
    native_bridge.native_softmax_action_probabilities = native_bridge.native_gaddag_softmax_action_probabilities
    budgets = []
    try:
        for budget in (96, 128):
            gate.PARTICLE_BUDGET = budget
            report = gate.audit(args.turn_jsonl, args.output_json.with_name(
                f"{args.output_json.stem}_{budget}.json"), args.lexicon)
            treatment_updates = [row["native_update_ms_treatment"] for row in report["positions"]]
            treatment_ess = [row["ess_treatment"] for row in report["positions"]]
            reference_ess = [row["ess_64"] for row in report["positions"]]
            summary = {
                "budget": budget,
                "selected_positions": report["selected_positions"],
                "completed_pairs": report["completed_pairs"],
                "errors": report["errors"],
                "fallbacks": sum(bool(row["fallback_8"]) or bool(row["fallback_64"])
                                  for row in report["positions"]),
                "update_p50_ms": statistics.median(treatment_updates) if treatment_updates else None,
                "update_p90_ms": sorted(treatment_updates)[min(len(treatment_updates)-1, int(.9*len(treatment_updates)))] if treatment_updates else None,
                "update_max_ms": max(treatment_updates) if treatment_updates else None,
                "mean_ess_treatment": statistics.mean(treatment_ess) if treatment_ess else None,
                "mean_ess_reference_64": statistics.mean(reference_ess) if reference_ess else None,
                "root_action_agreements": report["root_action_agreements"],
                "median_tv_vs_64": report["median_tv_treatment_vs_64"],
                "median_total_decision_ms_treatment": statistics.median(
                    row["decision_elapsed_ms_8"] for row in report["positions"]
                ) if report["positions"] else None,
                "all_states_complete": report["complete"],
            }
            summary["preregistered_budget_screen_passed"] = bool(
                summary["all_states_complete"]
                and not summary["errors"]
                and summary["fallbacks"] == 0
                and summary["update_p50_ms"] <= 219.4
                and summary["update_p90_ms"] <= 2063.0
                and summary["root_action_agreements"] >= 17
                and summary["mean_ess_treatment"] > summary["mean_ess_reference_64"]
            )
            budgets.append(summary)
    finally:
        native_bridge.native_softmax_action_probabilities = original

    result = {
        "schema_version": 1,
        "experiment_id": "M-332",
        "purpose": "GADDAG-backed posterior particle budget and root-action diagnostic; reused data, no strength claim",
        "trace_path": str(args.turn_jsonl),
        "gaddag_nodes": node_count,
        "budgets": budgets,
        "any_budget_passed": any(row["preregistered_budget_screen_passed"] for row in budgets),
    }
    args.output_json.parent.mkdir(parents=True, exist_ok=True)
    args.output_json.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
