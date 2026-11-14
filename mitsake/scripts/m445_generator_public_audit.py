"""Integrity and public-summary audit for M445; never opens game outcomes."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VAULT = ROOT.parent / "ai-vault-scrabble" / "AI_Vault" / "experiments"
POLICIES = ("greedy", "equity", "mobility")
SEEDS = tuple(range(20267530, 20267535))


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def main() -> None:
    aggregate = json.loads((VAULT / "M-445_collection_manifest.json").read_text(encoding="utf-8"))
    if aggregate.get("collection_id") != "M-445" or aggregate.get("status") != "complete":
        raise ValueError("M445 collection incomplete")
    if aggregate.get("seeds") != list(SEEDS) or [p.get("policy_id") for p in aggregate.get("policies", [])] != list(POLICIES):
        raise ValueError("M445 policy/seed manifest mismatch")
    output = {"experiment_id": "M-445", "status": "PASS", "validation_test_opened": False,
              "action_value_outcome_analysis": False, "policies": {}}
    for policy in POLICIES:
        manifest = json.loads((VAULT / f"M-445_{policy}_manifest.json").read_text(encoding="utf-8"))
        trace = VAULT / f"M-445_{policy}.jsonl"
        if manifest.get("status") != "complete" or manifest.get("policy_id") != policy:
            raise ValueError(f"incomplete policy batch: {policy}")
        if manifest.get("seeds") != list(SEEDS) or digest(trace) != manifest.get("trace_sha256"):
            raise ValueError(f"seed/hash mismatch: {policy}")
        rows = [json.loads(line) for line in trace.read_text(encoding="utf-8").splitlines()]
        if len(rows) != len(SEEDS) or [r.get("seed") for r in rows] != list(SEEDS):
            raise ValueError(f"game coverage mismatch: {policy}")
        for row in rows:
            if (row.get("collection_id") != "M-445" or row.get("policy_id") != policy or
                    row.get("status") != "complete" or row["high_branch_rows"] > row["eligible_exact_rows"] or
                    row["max_exact_slate"] < 0):
                raise ValueError(f"invalid public record: {policy}:{row.get('seed')}")
        qualifying = [r for r in rows if r["high_branch_rows"] > 0]
        output["policies"][policy] = {
            "games": len(rows), "qualifying_game_groups": len(qualifying),
            "eligible_exact_rows": sum(r["eligible_exact_rows"] for r in rows),
            "high_branch_rows": sum(r["high_branch_rows"] for r in rows),
            "max_exact_slate": max(r["max_exact_slate"] for r in rows),
            "paired_qualifying_seeds": [r["seed"] for r in qualifying],
            "trace_sha256": manifest["trace_sha256"]}
    mobility = set(output["policies"]["mobility"]["paired_qualifying_seeds"])
    greedy = set(output["policies"]["greedy"]["paired_qualifying_seeds"])
    equity = set(output["policies"]["equity"]["paired_qualifying_seeds"])
    output["paired_counts"] = {
        control: {"mobility_only": len(mobility - groups), "control_only": len(groups - mobility),
                  "both": len(mobility & groups), "neither": len(set(SEEDS) - (mobility | groups))}
        for control, groups in (("greedy", greedy), ("equity", equity))}
    output["screen_gate"] = {
        "mobility_at_least_2_of_5": len(mobility) >= 2,
        "mobility_exceeds_greedy_by_at_least_one": len(mobility - greedy) - len(greedy - mobility) >= 1,
        "all_policies_complete": True,
        "pass": len(mobility) >= 2 and len(mobility - greedy) - len(greedy - mobility) >= 1}
    path = VAULT / "M-445_public_audit.json"
    path.write_text(json.dumps(output, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"status": "PASS", "screen_gate": output["screen_gate"],
                      "policies": {key: {"qualifying_game_groups": value["qualifying_game_groups"],
                      "max_exact_slate": value["max_exact_slate"]} for key, value in output["policies"].items()}}, sort_keys=True))


if __name__ == "__main__":
    main()
