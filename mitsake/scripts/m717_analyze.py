"""One-shot integrity audit and preregistered M717 regret analysis."""
from __future__ import annotations

import hashlib
import json
import statistics
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
FREEZE = EXP / "M-717_implementation_freeze.json"
COHORT = EXP / "M-717_target_cohort.json"
RESULTS = EXP / "M-717_target_results.json"
ROWS = EXP / "M-717_target_rows.jsonl"
OUT = EXP / "M-717_target_analysis.json"
NROOTS, ARMS, BUDGET, RWORLDS = 20, 64, 32, 32


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def canonical_sha(value: dict) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def audit():
    freeze = json.loads(FREEZE.read_text(encoding="utf-8")); fb = dict(freeze)
    fh = fb.pop("freeze_sha256", None)
    if freeze.get("status") != "FROZEN_PRE_COLLECTION" or fh != canonical_sha(fb):
        raise ValueError("M717 implementation freeze checksum invalid")
    for item in freeze["frozen_files"]:
        p = Path(item["path"]) if Path(item["path"]).is_absolute() else ROOT / item["path"]
        if not p.is_file() or p.stat().st_size != item["bytes"] or sha(p) != item["sha256"]:
            raise ValueError(f"M717 frozen input changed: {item['path']}")
    cohort = json.loads(COHORT.read_text(encoding="utf-8")); result = json.loads(RESULTS.read_text(encoding="utf-8"))
    cb, rb = dict(cohort), dict(result)
    ch, rh = cb.pop("cohort_sha256", None), rb.pop("results_sha256", None)
    if (cohort.get("status") != "COHORT_FROZEN" or cohort.get("root_count") != NROOTS
            or ch != canonical_sha(cb) or cohort.get("implementation_freeze_sha256") != sha(FREEZE)):
        raise ValueError("M717 cohort integrity/freeze linkage failure")
    if (result.get("status") != "COMPLETE" or result.get("roots_complete") != NROOTS
            or rh != canonical_sha(rb) or result.get("cohort_sha256") != ch
            or result.get("implementation_freeze_sha256") != sha(FREEZE)):
        raise ValueError("M717 result integrity/quota/cohort linkage failure")
    if result.get("root_rows_sha256") != sha(ROWS):
        raise ValueError("M717 JSONL checksum mismatch")
    rows = [json.loads(line) for line in ROWS.read_text(encoding="utf-8").splitlines() if line.strip()]
    if len(rows) != NROOTS or rows != result.get("roots"):
        raise ValueError("M717 durable rows differ from result record")
    world_ids, eval_ids, seeds = set(), set(), set()
    for i, (source, row) in enumerate(zip(cohort["roots"], rows, strict=True)):
        seed, turn = int(source["source_seed"]), int(source["turn_index"])
        if (seed, turn) != (int(row["source_seed"]), int(row["turn_index"])):
            raise ValueError(f"M717 root provenance mismatch at {i}")
        if seed in seeds or not 7170201 <= seed <= 7170500 or row["legal_count"] < ARMS:
            raise ValueError("M717 source seed/eligibility failure")
        seeds.add(seed)
        if (row["b3_evaluations"] != BUDGET or sum(row["b3_counts"]) != BUDGET
                or len(row["independent_uniform_means"]) != BUDGET
                or len(row["paired_uniform_means"]) != BUDGET
                or row["reference_calls"] != ARMS * RWORLDS):
            raise ValueError(f"M717 unequal or incomplete call budget at root {i}")
        if len(row["reference_candidate_means"]) != ARMS or len(row["candidate_keys"]) != ARMS:
            raise ValueError(f"M717 support/reference schema failure at root {i}")
        if not np.isfinite(row["reference_candidate_means"]).all():
            raise ValueError(f"M717 nonfinite reference at root {i}")
        for name, choice in row["choices"].items():
            if not 0 <= int(choice) < ARMS:
                raise ValueError(f"M717 invalid {name} choice")
            expected = max(row["reference_candidate_means"]) - row["reference_candidate_means"][int(choice)]
            if abs(float(row["regrets"][name]) - expected) > 1e-8:
                raise ValueError(f"M717 regret reconstruction mismatch at root {i}")
        if len(row["reference_world_ids"]) != RWORLDS or len(set(row["reference_world_ids"])) != RWORLDS:
            raise ValueError("M717 duplicate/incomplete reference world IDs")
        if len(row["reference_evaluator_ids"]) != RWORLDS or len(set(row["reference_evaluator_ids"])) != RWORLDS:
            raise ValueError("M717 duplicate/incomplete evaluator IDs")
        if len(row["reference_world_digests"]) != RWORLDS:
            raise ValueError("M717 reference-world digest stream incomplete")
        if world_ids.intersection(row["reference_world_ids"]) or eval_ids.intersection(row["reference_evaluator_ids"]):
            raise ValueError("M717 RNG identifiers collide across roots")
        world_ids.update(row["reference_world_ids"]); eval_ids.update(row["reference_evaluator_ids"])
    return cohort, result, rows


def bootstrap(values: list[float]) -> list[float]:
    x = np.asarray(values, dtype=np.float64); rng = np.random.default_rng(7170001)
    draws = np.mean(rng.choice(x, size=(10_000, len(x)), replace=True), axis=1)
    return [float(np.quantile(draws, .025)), float(np.quantile(draws, .975))]


def main() -> None:
    if OUT.exists():
        raise FileExistsError("refusing to overwrite M717 one-shot analysis")
    cohort, result, rows = audit()
    primary = [float(r["regrets"]["b3"] - r["regrets"]["equity_top32_independent_uniform"])
               for r in rows]
    paired = [float(r["regrets"]["b3"] - r["regrets"]["top32_paired_uniform"])
              for r in rows]
    mean, interval = statistics.fmean(primary), bootstrap(primary)
    advance = len(rows) >= 16 and mean <= -0.5 and interval[1] < 0
    against = len(rows) >= 16 and interval[0] > 0
    report = {
        "experiment": "M717", "status": "ANALYZED", "integrity": "PASS",
        "roots_complete": len(rows), "native_calls_per_root": 32 + 32 + 32 + 64 * 32,
        "primary_contrast": "B3_regret_minus_equity_top32_independent_uniform_regret",
        "mean_regret_delta": mean, "root_bootstrap_95": interval,
        "paired_uniform_secondary_mean_delta": statistics.fmean(paired),
        "paired_uniform_secondary_bootstrap_95": bootstrap(paired),
        "bootstrap_seed": 7170001, "bootstrap_replicates": 10_000,
        "mean_regret": {name: statistics.fmean(float(r["regrets"][name]) for r in rows)
                         for name in ("b3", "equity_top32_independent_uniform",
                                      "top32_paired_uniform", "static_equity_top1")},
        "reference_oracle_match_rate": {
            name: statistics.fmean(float(r["choices"][name] == r["oracle_choice"]) for r in rows)
            for name in ("b3", "equity_top32_independent_uniform", "top32_paired_uniform", "static_equity_top1")},
        "mean_unique_B3_actions_sampled": statistics.fmean(sum(n > 0 for n in r["b3_counts"]) for r in rows),
        "mean_B3_repeated_calls": statistics.fmean(sum(max(0, n - 1) for n in r["b3_counts"]) for r in rows),
        "runtime_p95_seconds": float(np.quantile([r["elapsed_seconds"] for r in rows], .95)),
        "advance_gate": "ADVANCE" if advance else "EVIDENCE_AGAINST" if against else "INCONCLUSIVE",
        "interpretation_limit": "fixed top-64 support and local depth-2 evaluator; not competitive strength",
    }
    report["analysis_sha256"] = canonical_sha(report)
    OUT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
