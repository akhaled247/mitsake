"""Apply the frozen M614 development advancement rule."""
from __future__ import annotations

import json
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXPERIMENTS = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
RAW = EXPERIMENTS / "M-614_development_results.json"
OUT = EXPERIMENTS / "M-614_development_analysis.json"


def median(values):
    return statistics.median(values) if values else None


def main() -> None:
    data = json.loads(RAW.read_text(encoding="utf-8"))
    if data.get("status") != "COMPLETE" or len(data.get("rows", [])) != 32:
        raise RuntimeError("development run is incomplete; frozen gate cannot be applied")
    indexed = {(r["state_id"], r["repetition"], r["arm"]): r for r in data["rows"]}
    pairs = []
    for state_id, repetition in sorted({(r["state_id"], r["repetition"]) for r in data["rows"]}):
        a = indexed[(state_id, repetition, "A")]
        b = indexed[(state_id, repetition, "B")]
        pairs.append((a, b))
    completion_a = sum(a["complete"] for a, _ in pairs)
    completion_b = sum(b["complete"] for _, b in pairs)
    incomplete_pairs = [(a, b) for a, b in pairs if not a["complete"] and not b["complete"]]
    a_nodes = [a["nodes"] for a, _ in incomplete_pairs]
    b_nodes = [b["nodes"] for _, b in incomplete_pairs]
    node_ratio = (median(b_nodes) / median(a_nodes)) if a_nodes and median(a_nodes) else None
    elapsed_ratios = [b["elapsed_ms"] / a["elapsed_ms"] for a, b in pairs if a["elapsed_ms"] > 0]
    runtime_ratio = median(elapsed_ratios)
    promotions = sum(r["tt_action_promotions"] for r in data["rows"] if r["arm"] == "B")
    completion_rule = completion_b - completion_a >= 2
    node_rule_available = len(incomplete_pairs) >= 4
    node_rule = node_rule_available and node_ratio is not None and node_ratio >= 1.15
    runtime_pass = runtime_ratio is not None and runtime_ratio <= 1.10
    mechanism_pass = promotions > 0
    advance = (completion_rule or node_rule) and runtime_pass and mechanism_pass
    out = {
        "experiment_id": "M-614",
        "stage": "development",
        "status": "PASS_ADVANCE_TO_HELDOUT" if advance else "FAIL_DO_NOT_OPEN_HELDOUT",
        "frozen_rule": {
            "completion_advantage_min": 2,
            "median_incomplete_node_ratio_min": 1.15,
            "minimum_paired_incomplete_calls": 4,
            "median_elapsed_ratio_max": 1.10,
            "minimum_legal_tt_action_promotions": 1,
        },
        "counts": {
            "paired_calls": len(pairs),
            "A_completions": completion_a,
            "B_completions": completion_b,
            "B_minus_A_completions": completion_b - completion_a,
            "paired_incomplete_calls": len(incomplete_pairs),
            "B_tt_action_promotions": promotions,
        },
        "medians": {
            "A_nodes_among_paired_incomplete": median(a_nodes),
            "B_nodes_among_paired_incomplete": median(b_nodes),
            "B_over_A_node_ratio": node_ratio,
            "B_over_A_elapsed_ratio": runtime_ratio,
        },
        "rule_results": {
            "completion_rule": completion_rule,
            "node_rule_available": node_rule_available,
            "node_rule": node_rule,
            "runtime_gate": runtime_pass,
            "mechanism_operated": mechanism_pass,
            "advance": advance,
        },
        "raw_results_sha256": __import__("hashlib").sha256(RAW.read_bytes()).hexdigest(),
    }
    OUT.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
