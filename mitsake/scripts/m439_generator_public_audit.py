"""Integrity and public-summary audit for M439; never opens outcomes or actions."""
from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VAULT = ROOT.parent / "ai-vault-scrabble" / "AI_Vault" / "experiments"
POLICIES = ("greedy", "equity", "frontier")
SEEDS = tuple(range(20267500, 20267530))


def exact_mcnemar_one_sided(frontier_only: int, control_only: int) -> float:
    discordant = frontier_only + control_only
    if discordant == 0:
        return 1.0
    return sum(math.comb(discordant, k) for k in range(frontier_only, discordant + 1)) / (2 ** discordant)


def holm_adjust(p_values: dict[str, float]) -> dict[str, float]:
    ordered = sorted(p_values, key=p_values.get)
    adjusted = {}
    running = 0.0
    count = len(ordered)
    for index, name in enumerate(ordered):
        running = max(running, min(1.0, (count - index) * p_values[name]))
        adjusted[name] = running
    return adjusted


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def main() -> None:
    aggregate = json.loads((VAULT / "M-439_collection_manifest.json").read_text(encoding="utf-8"))
    if aggregate.get("collection_id") != "M-439" or aggregate.get("status") != "complete":
        raise ValueError("M439 collection incomplete")
    if aggregate.get("seeds") != list(SEEDS) or [p.get("policy_id") for p in aggregate.get("policies", [])] != list(POLICIES):
        raise ValueError("M439 policy/seed manifest mismatch")
    output = {"experiment_id": "M-439", "status": "PASS", "validation_test_opened": False,
              "action_value_analysis": False, "policies": {}}
    for policy in POLICIES:
        manifest = json.loads((VAULT / f"M-439_{policy}_manifest.json").read_text(encoding="utf-8"))
        trace_path = VAULT / f"M-439_{policy}.jsonl"
        if manifest.get("status") != "complete" or manifest.get("policy_id") != policy:
            raise ValueError(f"incomplete policy batch: {policy}")
        if manifest.get("seeds") != list(SEEDS) or digest(trace_path) != manifest.get("trace_sha256"):
            raise ValueError(f"seed/hash mismatch: {policy}")
        records = [json.loads(line) for line in trace_path.read_text(encoding="utf-8").splitlines()]
        if len(records) != len(SEEDS) or [r.get("seed") for r in records] != list(SEEDS):
            raise ValueError(f"game coverage mismatch: {policy}")
        if any(r.get("collection_id") != "M-439" or r.get("policy_id") != policy or r.get("status") != "complete" for r in records):
            raise ValueError(f"record identity/status mismatch: {policy}")
        for row in records:
            if row["high_branch_rows"] > row["eligible_exact_rows"] or row["max_exact_slate"] < 0:
                raise ValueError(f"invalid public count: {policy}:{row['seed']}")
        qualifying = [r for r in records if r["high_branch_rows"] > 0]
        output["policies"][policy] = {
            "games": len(records),
            "qualifying_game_groups": len(qualifying),
            "eligible_exact_rows": sum(r["eligible_exact_rows"] for r in records),
            "high_branch_rows": sum(r["high_branch_rows"] for r in records),
            "max_exact_slate": max(r["max_exact_slate"] for r in records),
            "paired_qualifying_seeds": [r["seed"] for r in qualifying],
            "trace_sha256": manifest["trace_sha256"],
        }
    comparisons = {}
    raw_p = {}
    frontier = set(output["policies"]["frontier"]["paired_qualifying_seeds"])
    for control in ("greedy", "equity"):
        control_seeds = set(output["policies"][control]["paired_qualifying_seeds"])
        wins = len(frontier - control_seeds)
        losses = len(control_seeds - frontier)
        comparisons[f"frontier_vs_{control}"] = {
            "frontier_only_groups": wins,
            "control_only_groups": losses,
            "both_qualify": len(frontier & control_seeds),
            "neither_qualifies": len(set(SEEDS) - (frontier | control_seeds)),
        }
        raw_p[f"frontier_vs_{control}"] = exact_mcnemar_one_sided(wins, losses)
    adjusted = holm_adjust(raw_p)
    for name in comparisons:
        comparisons[name]["p_one_sided_exact_mcnemar"] = raw_p[name]
        comparisons[name]["p_holm_adjusted"] = adjusted[name]
        comparisons[name]["holm_significant_alpha_0_05"] = adjusted[name] <= 0.05
    frontier_yield = output["policies"]["frontier"]["qualifying_game_groups"]
    output["paired_tests"] = comparisons
    output["confirmation_gate"] = {
        "minimum_frontier_groups_12_of_30": frontier_yield >= 12,
        "significant_vs_both_controls_after_holm": all(v["p_holm_adjusted"] <= 0.05 for v in comparisons.values()),
        "source_confirmation_pass": frontier_yield >= 12 and all(v["p_holm_adjusted"] <= 0.05 for v in comparisons.values()),
        "familywise_alpha": 0.05,
    }
    (VAULT / "M-439_public_audit.json").write_text(json.dumps(output, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"status": "PASS", "source_confirmation_pass": output["confirmation_gate"]["source_confirmation_pass"],
        "paired_tests": comparisons, "policies": {
        key: {"qualifying_game_groups": val["qualifying_game_groups"], "max_exact_slate": val["max_exact_slate"]}
        for key, val in output["policies"].items()}}, sort_keys=True))


if __name__ == "__main__":
    main()
