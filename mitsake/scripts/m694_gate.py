"""Apply the M694 development completion gate without reading training utilities."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
OUT = EXP / "M-694_development_gate.json"


def main() -> None:
    if OUT.exists():
        raise FileExistsError(OUT)
    source = EXP / "M-694_development_training.json"
    payload = json.loads(source.read_text(encoding="utf-8"))
    rows = payload.get("results", [])
    complete = sum(r.get("status") == "COMPLETE" for r in rows)
    invalid = sum(r.get("status") == "INTEGRITY_FAILURE" for r in rows)
    clean = all(
        r.get("worker", {}).get("worker_exited") is True
        for r in rows if r.get("status") == "COMPLETE"
    )
    proceed = complete >= 8 and invalid == 0 and clean
    result = {
        "experiment": "M694", "stage": "development training feasibility",
        "complete_roots": complete, "attempted_roots": len(rows),
        "integrity_failures": invalid, "completed_workers_exited": clean,
        "continue_to_heldout_training": proceed,
        "disposition": "CONTINUE" if proceed else "FEASIBILITY_STOP",
        "training_results_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
    }
    result["gate_sha256"] = hashlib.sha256(
        json.dumps(result, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    OUT.write_text(json.dumps(result, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))
    if not proceed:
        raise SystemExit("M694 development infeasible; heldout value work is blocked")


if __name__ == "__main__":
    main()
