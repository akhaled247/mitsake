"""Persist replay audits for the two seedless M1258 smoke arms."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from scripts import m1247_view_generation_audit as audit


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def main() -> int:
    preflight_path = EXP / "M1258_seedless_preflight.json"
    preflight = json.loads(preflight_path.read_text(encoding="utf-8-sig"))
    audit_rows = {}
    for arm in ("control", "candidate"):
        experiment = f"M1258_smoke_{arm}"
        audit.EXPERIMENT_ID = experiment
        audit.BASE_SEED = 12580801
        audit.CLUSTERS = 1
        audit.GAMES = 2
        audit.EXPECTED_WORKERS = 4
        audit.EXPECTED_SIU_MODEL = "macondo-tf"
        paths = [EXP / f"{experiment}_panel.json", EXP / f"{experiment}_progress.jsonl",
                 EXP / f"{experiment}_turns.jsonl"]
        out = EXP / f"{experiment}_audit.json"
        if out.exists():
            raise SystemExit(f"refusing to overwrite {out}")
        panel = json.loads(paths[0].read_text(encoding="utf-8-sig"))
        progress = [json.loads(x) for x in paths[1].read_text(encoding="utf-8-sig").splitlines() if x]
        turns = [json.loads(x) for x in paths[2].read_text(encoding="utf-8-sig").splitlines() if x]
        result = audit.audit_records(panel, progress, turns)
        result["input_sha256"] = {path.name: sha(path) for path in paths}
        out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
        if result["stage"] != "integrity_pass":
            raise SystemExit(f"{experiment} smoke replay audit failed: {result['integrity_errors'][:5]}")
        audit_rows[experiment] = {"stage": result["stage"], "errors": len(result["integrity_errors"]),
                                  "audit_sha256": sha(out), "input_sha256": result["input_sha256"]}
    preflight["legal_replay_audits"] = audit_rows
    preflight_path.write_text(json.dumps(preflight, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(audit_rows, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
