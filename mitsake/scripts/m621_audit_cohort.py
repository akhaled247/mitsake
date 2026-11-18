"""Read-only legality/public-information audit of the frozen M621 cohort."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake" / "scripts"))
import m621_policy_portfolio_state_discovery as m621

VAULT = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
COHORT = VAULT / "M-621_position_cohort.json"
OUTPUT = VAULT / "M-621_cohort_integrity_audit.json"


def main() -> None:
    cohort_bytes = COHORT.read_bytes()
    cohort = json.loads(cohort_bytes)
    lex_path = ROOT / "mitsake" / "lexicons" / "nwl23.txt"
    lex = m621.get_cached_lexicon(str(lex_path.resolve()))
    rows = []
    for split in ("development", "heldout"):
        for record in cohort[split]:
            try:
                game, legal_count = m621.validate(record, lex)
                derived_cell = m621.descriptor_cell(sum(map(len, game.racks)), legal_count)
                row = {
                    "state_id": record["state_id"],
                    "split": split,
                    "policy": record["policy"],
                    "status": "PASS",
                    "legal_plays": legal_count,
                    "cell_matches": derived_cell == record["cell"],
                    "identity_matches": m621.state_id(game) == record["identity_sha256"],
                }
            except Exception as exc:
                row = {
                    "state_id": record.get("state_id"),
                    "split": split,
                    "status": "FAIL",
                    "error": f"{type(exc).__name__}: {exc}",
                }
            rows.append(row)
    passed = all(
        row["status"] == "PASS" and row["cell_matches"] and row["identity_matches"]
        for row in rows
    )
    payload = {
        "experiment_id": "M-621",
        "status": "PASS" if passed else "FAIL",
        "cohort_sha256": hashlib.sha256(cohort_bytes).hexdigest(),
        "audit_script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "validated_states": len(rows),
        "rows": rows,
        "scope": "legality, public reconstruction, descriptor and identity only; no held-out move or oracle outcomes",
    }
    OUTPUT.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"status": payload["status"], "validated_states": len(rows), "output": str(OUTPUT)}, indent=2))


if __name__ == "__main__":
    main()
