"""Recompute M1151's overlapping routing count without double-counting."""
import hashlib
import json
from pathlib import Path

EXP = Path(__file__).resolve().parent
SRC = EXP / "M1151_deficit_onset_results.json"
OUT = EXP / "M1151_corrected_routing_summary.json"
if OUT.exists():
    raise SystemExit("corrected summary exists; refusing overwrite")
data = json.loads(SRC.read_text(encoding="utf-8"))
losses = [r for r in data["rows"] if r["outcome"] == "loss"]
union = sum((r["phase_leads"]["middle"] is not None and r["phase_leads"]["middle"] <= 0)
            or not r["ever_ahead"] for r in losses)
result = {"experiment": "M1151", "status": "DERIVED_SUMMARY_CORRECTION",
          "losses": len(losses), "nonpositive_at_first_middle_view": data["losses_nonpositive_at_first_middle_view"],
          "never_ahead": data["losses_never_ahead"], "union_nonpositive_mid_or_never_ahead": union,
          "fraction": union / len(losses), "source_sha256": hashlib.sha256(SRC.read_bytes()).hexdigest(),
          "note": "union is computed per game; overlap is counted once"}
OUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
print(json.dumps(result, indent=2))
