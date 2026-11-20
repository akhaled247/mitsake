"""Postrun integrity and metric audit for M736's one-shot fixture."""
from __future__ import annotations

import hashlib
import json
import math
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"


def canonical(value) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"),
                                  ensure_ascii=True).encode("ascii")).hexdigest()


def read(name: str):
    return json.loads((EXP / name).read_text(encoding="utf-8"))


def audit() -> dict:
    cohort = read("M-736_fixture_roots.json")
    result = read("M-736_tier2_results.json")
    freeze = read("M-736_source_freeze.json")
    reservation = read("M-736_fixture_reservation.json")
    runner = read("worker-state/M-736-fixture.worker.json")
    cohort_body = dict(cohort)
    cohort_hash = cohort_body.pop("cohort_sha256")
    assert canonical(cohort_body) == cohort_hash == result["cohort_sha256"]
    assert cohort["status"] == "FIXTURE_ROOTS_FROZEN"
    assert cohort["games_attempted"] <= 20 and len(cohort["roots"]) == 6
    assert cohort["branch_quotas"] == {"low": 2, "medium": 2, "high": 2}
    assert len({x["seed"] for x in cohort["roots"]}) == 6
    assert all(7360001 <= x["seed"] <= 7360020 and
               1 <= x["bag_count_before"] <= 20 and
               len(x["acting_rack_before"]) == 7 and
               "opponent_rack_before" not in x for x in cohort["roots"])
    rows = result["results"]
    assert len(rows) == 6 and result["root_count"] == 6
    assert result["branch_quotas"] == {"low": 2, "medium": 2, "high": 2}
    ratios = []
    for row in rows:
        assert row["candidate_count"] == 12 and row["world_count"] == 8
        assert row["values_bit_exact"] is True and row["public_view_unchanged"] is True
        assert len(row["scalar_seconds"]) == len(row["batch_seconds"]) == 3
        assert all(math.isfinite(x) and x > 0 for x in row["scalar_seconds"]+row["batch_seconds"])
        scalar = statistics.median(row["scalar_seconds"])
        batch = statistics.median(row["batch_seconds"])
        ratio = scalar / batch
        assert math.isclose(ratio, row["throughput_ratio"], rel_tol=0, abs_tol=1e-12)
        assert math.isclose(scalar, row["scalar_median_seconds"], rel_tol=0, abs_tol=1e-12)
        assert math.isclose(batch, row["batch_median_seconds"], rel_tol=0, abs_tol=1e-12)
        ratios.append(ratio)
    median = statistics.median(ratios)
    assert math.isclose(median, result["median_throughput_ratio"], rel_tol=0, abs_tol=1e-12)
    assert min(ratios) >= 1.0 and median >= 1.25
    freeze_body = dict(freeze)
    freeze_hash = freeze_body.pop("freeze_sha256")
    assert canonical(freeze_body) == freeze_hash
    reservation_body = dict(reservation)
    reservation_hash = reservation_body.pop("reservation_sha256")
    assert canonical(reservation_body) == reservation_hash
    assert reservation["implementation_freeze_sha256"] == freeze_hash
    assert runner["status"] == "COMPLETE" and runner["exit_code"] == 0
    states = [json.loads(p.read_text(encoding="utf-8")) for p in
              (EXP / "worker-state" / "M-736").glob("*.state.json")]
    assert len(states) == 6 and all(x["status"] == "COMPLETE" and
                                    x["elapsed_seconds"] <= 180 for x in states)
    return {
        "experiment": "M736", "status": "PASS",
        "cohort_sha256": cohort_hash, "root_count": 6,
        "branch_quotas": result["branch_quotas"],
        "batch_scalar_bit_exact": True, "public_views_unchanged": True,
        "per_root_min_ratio": min(ratios), "median_throughput_ratio": median,
        "all_workers_complete_within_180s": True,
        "outer_elapsed_seconds": runner["elapsed_seconds"],
        "interpretation": "fixed-world performance feasibility only; no strength inference",
        "reproduction_command": "cd mitsake; .venv/Scripts/python.exe scripts/m736_audit.py",
    }


def main() -> int:
    result = audit()
    output = EXP / "M-736_integrity_audit.json"
    output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
