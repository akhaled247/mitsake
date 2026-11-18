"""Freeze M687 development completion gate without opening exact values."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    source = EXP / "M-687_development_feasibility.json"
    out = EXP / "M-687_development_gate.json"
    if out.exists():
        raise FileExistsError(f"refusing to overwrite M687 development gate: {out}")
    payload = json.loads(source.read_text())
    results = payload["results"]
    complete = [r for r in results if r.get("status") == "COMPLETE"]
    integrity = [r for r in results if r.get("status") == "INTEGRITY_FAILURE"]
    clean = all(r.get("worker_exited") is True for r in complete)
    proceed = len(complete) >= 8 and not integrity and clean
    gate = {"experiment": "M687", "complete_roots": len(complete),
            "attempted_roots": len(results), "integrity_failures": len(integrity),
            "all_workers_clean": clean,
            "continue_to_heldout": proceed,
            "disposition": "CONTINUE" if proceed else "FEASIBILITY_STOP",
            "result_file_sha256": digest(source),
            "exact_values_persisted": False}
    gate["gate_sha256"] = hashlib.sha256(
        json.dumps(gate, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    out.write_text(json.dumps(gate, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(gate, indent=2))


if __name__ == "__main__":
    main()
