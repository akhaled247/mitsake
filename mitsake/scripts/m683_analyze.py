"""Apply preregistered M683 feasibility and heldout bootstrap gates."""
from __future__ import annotations

import hashlib
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def avg(items):
    return sum(items) / len(items) if items else None


def development() -> None:
    source = EXP / "M-683_development_results.json"
    out = EXP / "M-683_development_gate.json"
    if out.exists():
        raise FileExistsError(f"refusing to overwrite M683 development gate: {out}")
    payload = json.loads(source.read_text())
    results = payload["results"]
    complete = [r for r in results if r.get("status") == "COMPLETE"]
    failures = [r for r in results if r.get("status") == "INTEGRITY_FAILURE"]
    continue_gate = (len(complete) >= 8 and not failures
                     and all(r.get("workers", {}).get(m, {}).get("worker_exited") is True
                             for r in complete for m in ("exact", "simulate")))
    result = {
        "experiment": "M683", "stage": "development",
        "complete_roots": len(complete), "attempted_roots": len(results),
        "integrity_failures": len(failures),
        "continue_to_heldout": continue_gate,
        "disposition": "CONTINUE" if continue_gate else "FEASIBILITY_STOP",
        "result_sha256": digest(source),
    }
    result["gate_sha256"] = hashlib.sha256(
        json.dumps(result, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    out.write_text(json.dumps(result, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


def heldout() -> None:
    source = EXP / "M-683_heldout_results.json"
    out = EXP / "M-683_heldout_analysis.json"
    if out.exists():
        raise FileExistsError(f"refusing to overwrite M683 heldout analysis: {out}")
    payload = json.loads(source.read_text())
    rows = []
    for r in payload["results"]:
        if r.get("status") != "COMPLETE":
            rows.append({"source_seed": r["source_seed"], "turn_index": r["turn_index"],
                         "status": r.get("status"), "improvement": None})
            continue
        t = avg([rep["treatment"]["regret"] for rep in r["simulations"]])
        c = avg([rep["control"]["regret"] for rep in r["simulations"]])
        rows.append({"source_seed": r["source_seed"], "turn_index": r["turn_index"],
                     "status": "COMPLETE", "treatment_mean_regret": t,
                     "control_mean_regret": c, "improvement": c - t,
                     "treatment_selected": [rep["treatment"]["selected_root_index"] for rep in r["simulations"]],
                     "control_selected": [rep["control"]["selected_root_index"] for rep in r["simulations"]]})
    complete = [r for r in rows if r["status"] == "COMPLETE"]
    improvements = [r["improvement"] for r in complete]
    positive = sum(x > 0 for x in improvements)
    mean = avg(improvements)
    bootstrap = []
    if complete:
        rng = random.Random(6836001)
        n = len(complete)
        for _ in range(20_000):
            bootstrap.append(avg([improvements[rng.randrange(n)] for _ in range(n)]))
        bootstrap.sort()
        lo = bootstrap[int(0.025 * len(bootstrap))]
        hi = bootstrap[min(len(bootstrap) - 1, int(0.975 * len(bootstrap)))]
    else:
        lo = hi = None
    advance = (len(complete) >= 8 and mean is not None and mean >= 1.0
               and positive >= 7 and lo is not None and lo > 0)
    supported_against = (len(complete) >= 8 and mean is not None and mean <= 0
                         and sum(x <= 0 for x in improvements) >= 7)
    result = {
        "experiment": "M683", "stage": "heldout", "result_sha256": digest(source),
        "complete_roots": len(complete), "attempted_roots": len(rows),
        "root_improvements_control_minus_treatment": improvements,
        "mean_improvement": mean, "positive_roots": positive,
        "root_cluster_bootstrap": {"seed": 6836001, "resamples": 20_000,
                                    "confidence": 0.95, "lower": lo, "upper": hi},
        "roots": rows,
        "disposition": "LOCAL_MECHANISM_ADVANCE" if advance else
                       "HYPOTHESIS_UNSUPPORTED" if supported_against else "INCONCLUSIVE",
        "promotes_production_or_champion": False,
    }
    result["analysis_sha256"] = hashlib.sha256(
        json.dumps(result, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    out.write_text(json.dumps(result, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k != "roots"}, indent=2))


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in {"development", "heldout"}:
        raise SystemExit("usage: m683_analyze.py development|heldout")
    (development if sys.argv[1] == "development" else heldout)()
