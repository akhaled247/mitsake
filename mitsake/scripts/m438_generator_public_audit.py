"""Integrity and public-summary audit for M438; never opens outcomes or actions."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VAULT = ROOT.parent / "ai-vault-scrabble" / "AI_Vault" / "experiments"
POLICIES = ("greedy", "equity", "frontier")
SEEDS = tuple(range(20267495, 20267500))


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def main() -> None:
    aggregate = json.loads((VAULT / "M-438_collection_manifest.json").read_text(encoding="utf-8"))
    if aggregate.get("collection_id") != "M-438" or aggregate.get("status") != "complete":
        raise ValueError("M438 collection incomplete")
    if aggregate.get("seeds") != list(SEEDS) or [p.get("policy_id") for p in aggregate.get("policies", [])] != list(POLICIES):
        raise ValueError("M438 policy/seed manifest mismatch")
    output = {"experiment_id": "M-438", "status": "PASS", "validation_test_opened": False,
              "action_value_analysis": False, "policies": {}}
    for policy in POLICIES:
        manifest = json.loads((VAULT / f"M-438_{policy}_manifest.json").read_text(encoding="utf-8"))
        trace_path = VAULT / f"M-438_{policy}.jsonl"
        if manifest.get("status") != "complete" or manifest.get("policy_id") != policy:
            raise ValueError(f"incomplete policy batch: {policy}")
        if manifest.get("seeds") != list(SEEDS) or digest(trace_path) != manifest.get("trace_sha256"):
            raise ValueError(f"seed/hash mismatch: {policy}")
        records = [json.loads(line) for line in trace_path.read_text(encoding="utf-8").splitlines()]
        if len(records) != len(SEEDS) or [r.get("seed") for r in records] != list(SEEDS):
            raise ValueError(f"game coverage mismatch: {policy}")
        if any(r.get("collection_id") != "M-438" or r.get("policy_id") != policy or r.get("status") != "complete" for r in records):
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
    (VAULT / "M-438_public_audit.json").write_text(json.dumps(output, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"status": "PASS", "policies": {
        key: {"qualifying_game_groups": val["qualifying_game_groups"], "max_exact_slate": val["max_exact_slate"]}
        for key, val in output["policies"].items()}}, sort_keys=True))


if __name__ == "__main__":
    main()
