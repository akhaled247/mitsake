"""Integrity-first root-cluster analysis for M724 paired validation values."""
from __future__ import annotations

import hashlib
import json
import random
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
FREEZE = EXP / "M-724_implementation_freeze.json"
RESERVATION = EXP / "M-724_seed_reservation.json"
COHORT = EXP / "M-724_target_cohort.json"
RESULTS = EXP / "M-724_target_results.json"
ROWS = EXP / "M-724_target_rows.jsonl"
OUT = EXP / "M-724_target_analysis.json"
BOOTSTRAPS, BOOT_SEED = 10_000, 7240901


def file_sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def canonical_sha(value: dict) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def checked(path: Path, status: str, field: str) -> dict:
    doc = json.loads(path.read_text(encoding="utf-8")); body = dict(doc)
    claim = body.pop(field, None)
    if doc.get("status") != status or claim != canonical_sha(body):
        raise RuntimeError(f"M724 {path.name} checksum/status failure")
    return doc


def bootstrap_ci(values: list[float], seed: int) -> list[float]:
    rng = random.Random(seed); n = len(values)
    samples = [sum(values[rng.randrange(n)] for _ in range(n)) / n for _ in range(BOOTSTRAPS)]
    low, high = np.quantile(np.asarray(samples), [0.025, 0.975], method="linear")
    return [float(low), float(high)]


def main() -> None:
    if OUT.exists():
        raise FileExistsError("refusing to overwrite M724 analysis")
    freeze = checked(FREEZE, "FROZEN_PRE_COLLECTION", "freeze_sha256")
    reservation = checked(RESERVATION, "RESERVED_PRE_COLLECTION", "reservation_sha256")
    cohort = checked(COHORT, "COHORT_FROZEN", "cohort_sha256")
    results = checked(RESULTS, "COMPLETE", "results_sha256")
    if (cohort.get("root_count") != 20 or results.get("root_count") != 20
            or len(cohort.get("roots", [])) != 20 or len(results.get("roots", [])) != 20
            or results.get("implementation_freeze_sha256") != file_sha(FREEZE)
            or results.get("seed_reservation_sha256") != file_sha(RESERVATION)
            or results.get("cohort_sha256") != cohort.get("cohort_sha256")
            or reservation.get("seed_frame") != cohort.get("seed_frame")):
        raise RuntimeError("M724 freeze/reservation/cohort/results linkage failed")
    rows = [json.loads(line) for line in ROWS.read_text(encoding="utf-8").splitlines() if line]
    if len(rows) != 20 or rows != results["roots"]:
        raise RuntimeError("M724 JSONL/final result mismatch")
    by_id = {(int(root["source_seed"]), int(root["turn_index"])): root
             for root in cohort["roots"]}
    if len(by_id) != 20:
        raise RuntimeError("M724 cohort root identities are not unique")

    deltas, seats, profiles = [], {0: 0, 1: 0}, {}
    runtimes, legal_counts, choice_in_support = [], [], 0
    seen_worlds, seen_evaluators = set(), set()
    total_calls = 0
    for row in rows:
        root_id = int(row["source_seed"]), int(row["turn_index"])
        source = by_id.get(root_id)
        if source is None or int(row["search_seat"]) != int(source["search_seat"]):
            raise RuntimeError("M724 result does not match public cohort root")
        parity = row.get("parity_checks", {})
        if (not parity or not parity.get("passed")
                or not parity.get("python_rust_legal_sets_equal")
                or not parity.get("rust_full_ranked_covers_legal")
                or not parity.get("rust_shortlist_is_full_order_prefix")):
            raise RuntimeError("M724 independently reported parity subconditions failed")
        keys, shortlist = row["broad_candidate_keys"], row["shortlist_candidate_keys"]
        nlegal = int(row["legal_count"])
        if (nlegal != int(source["legal_count"]) or len(keys) != nlegal
                or len({json.dumps(k, sort_keys=True) for k in keys}) != nlegal
                or len(shortlist) != 12
                or len({json.dumps(k, sort_keys=True) for k in shortlist}) != 12
                or shortlist != keys[:12]):
            raise RuntimeError("M724 support size, uniqueness, or control-prefix integrity failed")
        bc, cc = row["broad_discovery_counts"], row["shortlist_discovery_counts"]
        if (len(bc) != nlegal or sum(bc) != 4800 or max(bc) - min(bc) > 1
                or len(cc) != 12 or cc != [400] * 12):
            raise RuntimeError("M724 discovery call allocation failed")
        broad_means, control_means = row["broad_discovery_values"], row["shortlist_discovery_values"]
        if (len(broad_means) != nlegal or len(control_means) != 12
                or any(not np.isfinite(float(x)) for x in (*broad_means, *control_means))):
            raise RuntimeError("M724 discovery values malformed")
        broad_choice = max(range(nlegal), key=lambda i: (broad_means[i], -i))
        control_choice = max(range(12), key=lambda i: (control_means[i], -i))
        if broad_choice != row["broad_choice"] or control_choice != row["shortlist_choice"]:
            raise RuntimeError("M724 discovery choice does not recompute")
        bval, cval, paired = (row["broad_validation_values"], row["shortlist_validation_values"],
                              row["paired_validation_differences"])
        if len(bval) != 128 or len(cval) != 128 or len(paired) != 128:
            raise RuntimeError("M724 validation sample sizes are incomplete")
        expected = [float(b) - float(c) for b, c in zip(bval, cval)]
        if any(not np.isfinite(float(v)) for v in (*bval, *cval, *paired)):
            raise RuntimeError("M724 validation values are nonfinite")
        if any(abs(float(a) - b) > 1e-9 for a, b in zip(paired, expected)):
            raise RuntimeError("M724 paired validation deltas do not recompute")
        delta = float(np.mean(expected))
        if (abs(delta - row["broad_minus_shortlist_validation_mean"]) > 1e-9
                or abs(float(np.mean(bval)) - row["broad_validation_mean"]) > 1e-9
                or abs(float(np.mean(cval)) - row["shortlist_validation_mean"]) > 1e-9):
            raise RuntimeError("M724 validation summary does not recompute")
        discovery_worlds, validation_worlds = row["discovery_world_ids"], row["validation_world_ids"]
        discovery_evals, validation_evals = row["discovery_evaluator_ids"], row["validation_evaluator_ids"]
        if (len(discovery_worlds) != 400 or len(set(discovery_worlds)) != 400
                or len(validation_worlds) != 128 or len(set(validation_worlds)) != 128
                or len(discovery_evals) != 400 or len(set(discovery_evals)) != 400
                or len(validation_evals) != 128 or len(set(validation_evals)) != 128
                or set(discovery_worlds) & set(validation_worlds)
                or set(discovery_evals) & set(validation_evals)):
            raise RuntimeError("M724 world/evaluator stream integrity failed")
        if seen_worlds.intersection(discovery_worlds + validation_worlds):
            raise RuntimeError("M724 world streams overlap across roots")
        if seen_evaluators.intersection(discovery_evals + validation_evals):
            raise RuntimeError("M724 evaluator streams overlap across roots")
        seen_worlds.update(discovery_worlds + validation_worlds)
        seen_evaluators.update(discovery_evals + validation_evals)
        if row["calls"] != 9856 or row["discovery_calls_per_arm"] != 4800:
            # The result shell stores arm counts as arrays; tolerate the absent convenience field.
            if row["calls"] != 9856 or sum(bc) != 4800 or sum(cc) != 4800:
                raise RuntimeError("M724 total or per-arm calls do not match amendment")
        if row["validation_calls"] != 256 or row["total_calls"] != 9856:
            raise RuntimeError("M724 result-shell aggregate accounting failed")
        if not 0 <= broad_choice < nlegal or not 0 <= control_choice < 12:
            raise RuntimeError("M724 selected action index outside support")
        deltas.append(delta); seats[int(row["search_seat"])] += 1
        profiles[str(row["opponent_profile"])] = profiles.get(str(row["opponent_profile"]), 0) + 1
        runtimes.append(float(row["elapsed_seconds"])); legal_counts.append(nlegal)
        choice_in_support += int(keys[broad_choice] in shortlist)
        total_calls += int(row["calls"])

    ci = bootstrap_ci(deltas, BOOT_SEED)
    mean_delta = float(np.mean(deltas))
    if mean_delta >= 1.0 and ci[0] > 0:
        disposition = "ADVANCE_DIAGNOSTIC"
    elif ci[1] < 0:
        disposition = "EVIDENCE_AGAINST"
    else:
        disposition = "INCONCLUSIVE"
    report = {
        "experiment": "M724", "status": "INTEGRITY_PASS", "disposition": disposition,
        "roots": len(deltas), "total_native_calls": total_calls,
        "broad_minus_shortlist_validation_mean": mean_delta,
        "broad_minus_shortlist_validation_median": float(np.median(deltas)),
        "root_bootstrap_ci95": ci, "broad_choice_outside_shortlist_rate":
            1.0 - choice_in_support / len(deltas),
        "search_seats": seats, "opponent_profiles": profiles,
        "legal_count_min_max": [min(legal_counts), max(legal_counts)],
        "root_runtime_p95_seconds": float(np.quantile(runtimes, 0.95)),
        "bootstrap_replicates": BOOTSTRAPS, "bootstrap_seed": BOOT_SEED,
        "integrity": {"cohort/result/freeze links": True, "public roots and support parity": True,
                      "equal 4,800-call discovery arms": True,
                      "independent paired validation": True,
                      "finite values/choices recomputed": True,
                      "disjoint root world/evaluator streams": True},
    }
    report["analysis_sha256"] = canonical_sha(report)
    OUT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
