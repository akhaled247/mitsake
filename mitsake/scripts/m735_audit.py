"""Independent post-run integrity audit for the frozen M735 cohort."""
from __future__ import annotations

import hashlib
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from m735_discovery import match_roots, paired_bootstrap, select_mined_pairs  # noqa: E402


def canonical(value) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"),
                                  ensure_ascii=True).encode("ascii")).hexdigest()


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(name: str):
    return json.loads((EXP / name).read_text(encoding="utf-8"))


def audit() -> dict:
    cohort = read("M-735_public_cohort.json")
    pilots = read("M-735_pilot_scores.json")
    holdout = read("M-735_holdout_results.json")
    analysis = read("M-735_analysis.json")
    frozen = read("M-735_source_freeze_v02.json")
    reservation = read("M-735_source_reservation.json")
    runner = read("worker-state/M-735-source-collector.worker.json")

    cohort_body = dict(cohort)
    cohort_hash = cohort_body.pop("cohort_sha256")
    assert canonical(cohort_body) == cohort_hash
    assert all(x["cohort_sha256"] == cohort_hash
               for x in (pilots, holdout, analysis))
    assert cohort["status"] == "SOURCE_COHORT_FROZEN"
    assert cohort["root_count"] == 80 and cohort["games_attempted"] == 80
    assert cohort["bag_band_counts"] == {"bag_1_10": 40, "bag_11_20": 40}
    roots = cohort["roots"]
    identities = {(int(x["seed"]), int(x["game_index"])) for x in roots}
    assert len(identities) == len(roots) == 80
    assert len({int(x["seed"]) for x in roots}) == 80
    assert all(7350201 <= int(x["seed"]) <= 7350600 and
               1 <= int(x["bag_count_before"]) <= 20 and
               int(x["legal_move_count"]) >= 12 and len(x["acting_rack_before"]) == 7 and
               "opponent_rack_before" not in x for x in roots)

    pilot_rows = pilots["roots"]
    assert len(pilot_rows) == 80
    for row in pilot_rows:
        matrix = row["value_matrix"]
        assert len(matrix) in (12, 13) and row["champion_index"] < len(matrix)
        assert all(len(values) == 8 and all(math.isfinite(v) for v in values)
                   for values in matrix)
        assert row["calls"] == 8 * len(matrix) and row["stage"] == "pilot"

    selected = select_mined_pairs(match_roots(pilot_rows), per_band=10)
    pair_id = lambda p: ((p["mined"]["seed"], p["mined"]["game_index"]),
                         (p["control"]["seed"], p["control"]["game_index"]))
    assert len(selected) == 20
    assert [pair_id(x) for x in selected] == [pair_id(x) for x in holdout["selected_pairs"]]
    held_rows = holdout["roots"]
    assert len(held_rows) == 40
    by_key = {(x["seed"], x["game_index"], x["role"]): x for x in held_rows}
    pilot_by_key = {(x["seed"], x["game_index"]): x for x in pilot_rows}
    differences = []
    for pair in selected:
        mined, control = pair["mined"], pair["control"]
        assert (mined["bag_count"] <= 10) == (control["bag_count"] <= 10)
        assert abs(mined["legal_move_count"] - control["legal_move_count"]) <= max(
            10, math.ceil(.1 * max(mined["legal_move_count"], control["legal_move_count"])))
        mined_row = by_key[(mined["seed"], mined["game_index"], "mined")]
        control_row = by_key[(control["seed"], control["game_index"], "control")]
        for row in (mined_row, control_row):
            matrix = row["value_matrix"]
            assert len(matrix) in (12, 13) and row["champion_index"] < len(matrix)
            assert all(len(values) == 128 and all(math.isfinite(v) for v in values)
                       for values in matrix)
            assert row["calls"] == 128 * len(matrix) and row["stage"] == "holdout"
            assert row["world_seeds_sha256"] != pilot_by_key[
                (row["seed"], row["game_index"])
            ]["world_seeds_sha256"]
        differences.append(mined_row["champion_regret"] - control_row["champion_regret"])
    boot = paired_bootstrap(differences, resamples=20_000, seed=7_351_901)
    assert boot["mean"] == analysis["paired_holdout_regret_difference"]
    assert boot["ci95"] == analysis["paired_bootstrap_95"]
    assert analysis["advancement"] is False and analysis["evidence_against"] is False
    assert all(analysis["input_sha256"][name] == sha(EXP / name)
               for name in analysis["input_sha256"])

    freeze_body = dict(frozen)
    freeze_hash = freeze_body.pop("freeze_sha256")
    assert canonical(freeze_body) == freeze_hash
    reservation_body = dict(reservation)
    reservation_hash = reservation_body.pop("reservation_sha256")
    assert canonical(reservation_body) == reservation_hash
    assert reservation["implementation_freeze_sha256"] == freeze_hash
    assert runner["status"] == "COMPLETE" and runner["exit_code"] == 0
    worker_dir = EXP / "worker-state" / "M-735"
    workers = [json.loads(path.read_text(encoding="utf-8"))
               for path in worker_dir.glob("*.state.json")]
    assert len(workers) == 120
    assert all(x["status"] == "COMPLETE" and x["elapsed_seconds"] <= 180 for x in workers)

    return {
        "experiment": "M735", "status": "PASS",
        "cohort_sha256": cohort_hash, "source_roots": 80,
        "source_game_seeds_used": [7350201, 7350280], "matched_pairs": 20,
        "holdout_roots": 40, "pilot_workers": 80, "holdout_workers": 40,
        "all_workers_complete_within_180s": True,
        "all_inputs_and_cohort_hashes_valid": True,
        "pilot_holdout_world_streams_disjoint": True,
        "recomputed_delta": boot["mean"], "recomputed_ci95": boot["ci95"],
        "advancement": False, "evidence_against": False,
        "reproduction_command": "cd mitsake; .venv/Scripts/python.exe scripts/m735_audit.py",
    }


def main() -> int:
    result = audit()
    output = EXP / "M-735_integrity_audit.json"
    output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
