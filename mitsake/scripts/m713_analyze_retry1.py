"""Integrity audit, registered regret analysis, and staged M713 result freezing."""
from __future__ import annotations

import argparse
import hashlib
import json
import statistics
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
QUOTA = 20
MIN_COMPLETE = 16
METHODS = ("independent_uniform", "paired_uniform", "covariance_gated")


def canonical_sha(payload: dict) -> str:
    return hashlib.sha256(json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def stream_seed(label: str, source: dict) -> int:
    material = f"M713:{label}:{source['source_seed']}:{source['turn_index']}".encode("ascii")
    return int.from_bytes(hashlib.sha256(material).digest()[:8], "little")


def audit(stage: str) -> tuple[dict, list[float]]:
    cohort = json.loads((EXP / f"M-713_{stage}_cohort.json").read_text(encoding="utf-8"))
    result = json.loads((EXP / f"M-713_{stage}_results.json").read_text(encoding="utf-8"))
    if cohort.get("status") != "COHORT_FROZEN" or cohort.get("root_count") != QUOTA:
        raise ValueError(f"{stage} cohort integrity failure")
    if result.get("status") != "COMPLETE" or result.get("roots_complete") != QUOTA:
        raise ValueError(f"{stage} results incomplete")
    body = dict(result); recorded = body.pop("results_sha256", None)
    if recorded != canonical_sha(body):
        raise ValueError(f"{stage} result checksum mismatch")
    cohort_body = dict(cohort); cohort_recorded = cohort_body.pop("cohort_sha256", None)
    if cohort_recorded != canonical_sha(cohort_body):
        raise ValueError(f"{stage} cohort checksum mismatch")
    if result.get("cohort_sha256") != cohort_recorded:
        raise ValueError(f"{stage} cohort/result linkage mismatch")
    if len(result["roots"]) != len(cohort["roots"]):
        raise ValueError(f"{stage} root count mismatch")
    diffs = []
    for root_index, (root, source) in enumerate(zip(result["roots"], cohort["roots"], strict=True)):
        if (root["source_seed"], root["turn_index"]) != (source["source_seed"], source["turn_index"]):
            raise ValueError(f"{stage} root ordering/source mismatch at {root_index}")
        if len(root["holdout_world_digests"]) != 256:
            raise ValueError(f"{stage} holdout world stream has incomplete coverage")
        if len(root["holdout_candidate_means"]) != 12:
            raise ValueError(f"{stage} holdout reference incomplete")
        for method in METHODS:
            m = root["methods"][method]
            if m["evaluations"] != 768 or m["counts"] != [64] * 12 or len(m["world_digests"]) != 12:
                raise ValueError(f"{stage} method budget/count failure: root {root_index}/{method}")
            if any(len(v) != 64 for v in m["world_digests"] + m["evaluator_seeds"]):
                raise ValueError(f"{stage} method stream length failure")
            cov = m["pairwise_return_covariance"]
            dv = m["pairwise_difference_variance"]
            if len(cov) != 12 or any(len(row) != 12 for row in cov + dv):
                raise ValueError(f"{stage} pairwise covariance/variance matrix shape failure")
            for a in range(12):
                for b in range(12):
                    if abs(cov[a][b] - cov[b][a]) > 1e-9 or dv[a][b] < -1e-8:
                        raise ValueError(f"{stage} covariance symmetry or difference-variance failure")
            if method == "paired_uniform":
                if len({tuple(m["world_digests"][a]) for a in range(12)}) != 1:
                    raise ValueError("paired-uniform worlds are not common across candidates")
                if len({tuple(m["evaluator_seeds"][a]) for a in range(12)}) != 1:
                    raise ValueError("paired-uniform evaluator seeds are not common across candidates")
            elif method == "covariance_gated":
                branch = m["branch"]
                if branch not in ("shared", "independent") or m["pilot"] is None:
                    raise ValueError("adaptive branch/pilot missing")
                if bool(m["pilot"]["use_shared_worlds"]) != (branch == "shared"):
                    raise ValueError("adaptive branch disagrees with frozen covariance sign")
                prefix_worlds = [tuple(v[:8]) for v in m["world_digests"]]
                prefix_seeds = [tuple(v[:8]) for v in m["evaluator_seeds"]]
                if len(set(prefix_worlds)) != 1 or len(set(prefix_seeds)) != 1:
                    raise ValueError("adaptive pilot is not paired")
                if branch == "shared" and (
                    len({tuple(v) for v in m["world_digests"]}) != 1 or
                    len({tuple(v) for v in m["evaluator_seeds"]}) != 1):
                    raise ValueError("adaptive shared continuation is not paired")
                if branch == "independent" and (
                    len({tuple(v[8:]) for v in m["world_digests"]}) == 1 or
                    len({tuple(v[8:]) for v in m["evaluator_seeds"]}) == 1):
                    raise ValueError("adaptive independent continuation reused a shared stream")
            elif method == "independent_uniform":
                if len({tuple(v) for v in m["world_digests"]}) == 1:
                    raise ValueError("independent control reused one world sequence across candidates")
        diffs.append(root["methods"]["covariance_gated"]["holdout_regret"]
                      - root["methods"]["paired_uniform"]["holdout_regret"])
        # World hands can repeat because sampling is with replacement across scenarios.
        # Verify the deterministic scenario/evaluator RNG IDs, not sampled hand uniqueness.
        source = cohort["roots"][root_index]
        holdout_world_base = stream_seed("holdout_world_stream", source)
        holdout_world_ids = {holdout_world_base + i * 0x9E3779B1 for i in range(256)}
        holdout_eval_base = stream_seed("holdout_eval_stream", source)
        holdout_eval_ids = {holdout_eval_base + i for i in range(256)}
        if len(holdout_world_ids) != 256 or len(holdout_eval_ids) != 256:
            raise ValueError("holdout stream identifiers are not unique")
        discovery_world_ids, discovery_eval_ids = set(), set()
        for name in METHODS:
            m = root["methods"][name]
            for arm in range(12):
                for i in range(64):
                    if name == "independent_uniform":
                        discovery_world_ids.add(stream_seed(name, source) + i * 0x9E3779B1
                                                + (arm + 1) * 0x85EBCA77)
                        discovery_eval_ids.add(stream_seed(name, source) + i * 12 + arm)
                    elif name == "paired_uniform" or (name == "covariance_gated" and
                                                         (m["branch"] == "shared" or i < 8)):
                        discovery_world_ids.add(stream_seed("paired_pilot_stream", source)
                                                + i * 0x9E3779B1)
                        discovery_eval_ids.add(stream_seed("paired_eval_stream", source) + i)
                    else:
                        discovery_world_ids.add(stream_seed(name, source) + i * 0x9E3779B1
                                                + (arm + 1) * 0x85EBCA77)
                        discovery_eval_ids.add(stream_seed(name, source) + i * 12 + arm)
        if holdout_world_ids & discovery_world_ids or holdout_eval_ids & discovery_eval_ids:
            raise ValueError("holdout RNG identifiers overlap discovery stream identifiers")
    return {"cohort": cohort, "result": result}, diffs


def summary(stage: str, artifacts: dict, diffs: list[float]) -> dict:
    result = artifacts["result"]
    rng = np.random.default_rng(7130001)
    data = np.asarray(diffs, dtype=float)
    boot = np.mean(rng.choice(data, size=(10_000, len(data)), replace=True), axis=1)
    means = {}
    for name in METHODS:
        regrets = [root["methods"][name]["holdout_regret"] for root in result["roots"]]
        means[name] = {"mean_regret": statistics.fmean(regrets),
                       "median_regret": statistics.median(regrets),
                       "oracle_match_rate": statistics.fmean(
                           float(root["methods"][name]["holdout_oracle_match"])
                           for root in result["roots"]),
                       "mean_elapsed_seconds": statistics.fmean(
                           root["methods"][name].get("elapsed_seconds", 0.0)
                           for root in result["roots"])}
    branches = {b: sum(root["methods"]["covariance_gated"]["branch"] == b for root in result["roots"])
                for b in ("shared", "independent")}
    variance_ratios = {"paired_over_independent": [], "adaptive_over_paired": []}
    for root in result["roots"]:
        independent = root["methods"]["independent_uniform"]["pairwise_difference_variance"]
        paired = root["methods"]["paired_uniform"]["pairwise_difference_variance"]
        adaptive = root["methods"]["covariance_gated"]["pairwise_difference_variance"]
        for a in range(12):
            for b in range(a + 1, 12):
                if independent[a][b] > 1e-12:
                    variance_ratios["paired_over_independent"].append(paired[a][b] / independent[a][b])
                if paired[a][b] > 1e-12:
                    variance_ratios["adaptive_over_paired"].append(adaptive[a][b] / paired[a][b])
    return {"experiment": "M713", "stage": stage, "integrity": "PASS",
            "complete_roots": len(diffs), "primary_contrast": "covariance_gated_minus_paired_uniform_holdout_regret",
            "primary_mean_delta": statistics.fmean(diffs),
            "root_bootstrap_95": [float(np.quantile(boot, .025)), float(np.quantile(boot, .975))],
            "bootstrap_seed": 7130001, "bootstrap_replicates": 10_000,
            "method_summaries": means, "adaptive_branch_counts": branches,
            "mean_pairwise_difference_variance_ratios": {
                key: statistics.fmean(values) if values else None
                for key, values in variance_ratios.items()},
            "development_analysis_is_descriptive_only": stage == "development",
            "heldout_gate": ("ADVANCE" if len(diffs) >= MIN_COMPLETE and
                             statistics.fmean(diffs) <= -1.0 and float(np.quantile(boot, .975)) < 0
                             else "EVIDENCE_AGAINST" if len(diffs) >= MIN_COMPLETE and
                             float(np.quantile(boot, .025)) > 0 else "INCONCLUSIVE")}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--stage", choices=("development", "heldout"), required=True)
    args = parser.parse_args()
    if args.stage == "heldout" and not (EXP / "M-713_development_analysis_freeze.json").is_file():
        raise RuntimeError("heldout analysis requires development analysis freeze")
    artifacts, diffs = audit(args.stage)
    report = summary(args.stage, artifacts, diffs)
    out = EXP / f"M-713_{args.stage}_analysis.json"
    if out.exists():
        raise FileExistsError(f"refusing to overwrite {out}")
    if args.stage == "development":
        # Freeze only prespecified development outputs/diagnostics, before any heldout generation.
        freeze = {**report,
                  "cohort_sha256": artifacts["cohort"]["cohort_sha256"],
                  "results_sha256": artifacts["result"]["results_sha256"],
                  "corrected_analyzer_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                  "integrity_amendment_sha256": hashlib.sha256(
                      (EXP / "M-713_analysis_integrity_amendment_01.md").read_bytes()).hexdigest(),
                  "heldout_accessed": False}
        freeze["freeze_sha256"] = canonical_sha(freeze)
        freeze_path = EXP / "M-713_development_analysis_freeze.json"
        if freeze_path.exists():
            raise FileExistsError(f"refusing to overwrite {freeze_path}")
        freeze_path.write_text(json.dumps(freeze, indent=2) + "\n", encoding="utf-8")
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
