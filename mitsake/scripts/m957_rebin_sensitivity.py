#!/usr/bin/env python3
"""Post-hoc M-957 contiguous-block-width sensitivity (exploratory; not preregistered)."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import statistics
from pathlib import Path

from scipy import stats

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments/M-957"
POSITIONS = EXP / "positions.jsonl"
POSITIONS_META = EXP / "positions.meta.json"
RAW = EXP / "raw_diagnostic.json"
FREEZE = EXP / "source_freeze.json"
ORIGINAL_ANALYSIS = EXP / "analysis.json"
N_WORLDS = 48
EXPECTED_SEEDS = list(range(20298795, 20298815))
BLOCK_WIDTHS = (8, 12, 16)
LABEL = (
    "exploratory/post-hoc contiguous rebin of the same frozen 48 worlds; "
    "not independent confirmation; not a preregistered M-957 endpoint"
)


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def mean_ci(values: list[float]) -> dict:
    n = len(values)
    mean = statistics.mean(values)
    if n < 2:
        return {"n_seed_clusters": n, "mean": mean, "lower_95": None, "upper_95": None}
    se = stats.sem(values)
    q = stats.t.ppf(0.975, n - 1)
    return {
        "n_seed_clusters": n,
        "mean": mean,
        "lower_95": mean - q * se,
        "upper_95": mean + q * se,
        "interval": "two-sided_95_student_t",
        "label": LABEL,
    }


def wilson(successes: int, n: int) -> list[float]:
    z = stats.norm.ppf(0.975)
    p = successes / n
    denominator = 1.0 + z * z / n
    center = (p + z * z / (2 * n)) / denominator
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denominator
    return [center - half, center + half]


def argmax_stable(values: list[float]) -> int:
    best_i = 0
    best_v = values[0]
    for i, v in enumerate(values):
        if v > best_v:
            best_v = v
            best_i = i
    return best_i


def pairwise_agreement(winners: list[int]) -> float:
    n = len(winners)
    if n < 2:
        return 1.0
    agree = 0
    pairs = 0
    for i in range(n):
        for j in range(i + 1, n):
            pairs += 1
            if winners[i] == winners[j]:
                agree += 1
    return agree / pairs


def spearman_mean(block_vectors: list[list[float]]) -> float:
    n_blocks = len(block_vectors)
    k = len(block_vectors[0])
    if k <= 1:
        return 1.0
    rhos = []
    for i in range(n_blocks):
        for j in range(i + 1, n_blocks):
            rho, _ = stats.spearmanr(block_vectors[i], block_vectors[j])
            if rho is None or not math.isfinite(float(rho)):
                const_i = len(set(block_vectors[i])) == 1
                const_j = len(set(block_vectors[j])) == 1
                rho = 1.0 if const_i and const_j else 0.0
            rhos.append(float(rho))
    return statistics.mean(rhos)


def block_means_from_worlds(world_values: list[float], block_size: int) -> list[float]:
    n = len(world_values)
    if n != N_WORLDS or n % block_size != 0:
        raise ValueError(f"worlds={n} not compatible with block_size={block_size}")
    n_blocks = n // block_size
    out = []
    for b in range(n_blocks):
        chunk = world_values[b * block_size : (b + 1) * block_size]
        out.append(sum(chunk) / block_size)
    return out


def loo_crossfit_regret(per_cand_worlds: list[list[float]], winners: list[int], block_size: int) -> float:
    """Select on one contiguous block; score that move on the complementary worlds."""
    k = len(per_cand_worlds)
    n_worlds = len(per_cand_worlds[0])
    n_blocks = n_worlds // block_size
    holdout_n = n_worlds - block_size
    regrets = []
    for b in range(n_blocks):
        start = b * block_size
        end = start + block_size
        sel = winners[b]
        holdout_means = []
        for c in range(k):
            vals = per_cand_worlds[c][:start] + per_cand_worlds[c][end:]
            holdout_means.append(sum(vals) / holdout_n)
        regrets.append(max(holdout_means) - holdout_means[sel])
    return statistics.mean(regrets)


def verify_shared_world_alignment(row: dict) -> None:
    cands = row["candidate_rows"]
    k = len(cands)
    if k < 1:
        raise ValueError(f"seed {row['seed']}: empty support")
    if int(row["production_root_count"]) != k:
        raise ValueError(f"seed {row['seed']}: support count mismatch")
    indices = [int(c["index"]) for c in cands]
    if indices != list(range(k)):
        raise ValueError(f"seed {row['seed']}: candidate index misalignment")
    root_ids = [c["root_id"] for c in cands]
    if len(set(root_ids)) != k:
        raise ValueError(f"seed {row['seed']}: duplicate root_id")
    world_lens = {len(c["world_values"]) for c in cands}
    reply_lens = {len(c["world_reply_scores"]) for c in cands}
    if world_lens != {N_WORLDS} or reply_lens != {N_WORLDS}:
        raise ValueError(f"seed {row['seed']}: world-row length misalignment")
    for cand in cands:
        vals = list(map(float, cand["world_values"]))
        replies = list(map(float, cand["world_reply_scores"]))
        if any(not math.isfinite(v) for v in vals + replies):
            raise ValueError(f"seed {row['seed']}: non-finite diagnostic value")
    prod_i = int(row["production_selected_index"])
    if not (0 <= prod_i < k):
        raise ValueError(f"seed {row['seed']}: selected index out of support")


def analyze_width(row: dict, block_size: int) -> dict:
    verify_shared_world_alignment(row)
    cands = row["candidate_rows"]
    k = len(cands)
    per_cand_worlds = [list(map(float, c["world_values"])) for c in cands]
    n_blocks = N_WORLDS // block_size
    per_cand_blocks = [block_means_from_worlds(vals, block_size) for vals in per_cand_worlds]
    winners = []
    for b in range(n_blocks):
        means = [per_cand_blocks[c][b] for c in range(k)]
        winners.append(argmax_stable(means))
    counts: dict[int, int] = {}
    for w in winners:
        counts[w] = counts.get(w, 0) + 1
    modal = max(counts.items(), key=lambda kv: (kv[1], -kv[0]))[0]
    block_vectors = [[per_cand_blocks[c][b] for c in range(k)] for b in range(n_blocks)]
    return {
        "seed": row["seed"],
        "block_size": block_size,
        "n_blocks": n_blocks,
        "support_size_k": k,
        "candidate_world_evaluations_k_times_48": k * N_WORLDS,
        "pairwise_block_agreement": pairwise_agreement(winners),
        "all_blocks_agree": int(len(set(winners)) == 1),
        "modal_frequency": counts[modal] / n_blocks,
        "n_distinct_block_winners": len(set(winners)),
        "block_winners": winners,
        "modal_index": modal,
        "crossfit_loo_regret": loo_crossfit_regret(per_cand_worlds, winners, block_size),
        "spearman_mean_pairwise": spearman_mean(block_vectors),
        "label": LABEL,
    }


def summarize_width(parsed: list[dict], block_size: int) -> dict:
    all_agree = sum(p["all_blocks_agree"] for p in parsed)
    n = len(parsed)
    n_blocks = N_WORLDS // block_size
    ks = [p["support_size_k"] for p in parsed]
    median_k = statistics.median(ks)
    return {
        "label": LABEL,
        "block_size": block_size,
        "n_blocks": n_blocks,
        "pairwise_block_agreement": mean_ci([p["pairwise_block_agreement"] for p in parsed]),
        "all_blocks_agree": {
            "successes": all_agree,
            "n": n,
            "rate": all_agree / n,
            "wilson_95_ci": wilson(all_agree, n),
            "label": LABEL,
        },
        "modal_frequency": mean_ci([p["modal_frequency"] for p in parsed]),
        "n_distinct_block_winners": mean_ci([float(p["n_distinct_block_winners"]) for p in parsed]),
        "crossfit_loo_regret": mean_ci([p["crossfit_loo_regret"] for p in parsed]),
        "spearman_mean_pairwise": mean_ci([p["spearman_mean_pairwise"] for p in parsed]),
        "support_size_k": {
            "median": median_k,
            "min": min(ks),
            "max": max(ks),
            "per_seed": ks,
        },
        "candidate_world_evaluations_k_times_48": {
            "median": median_k * N_WORLDS,
            "min": min(ks) * N_WORLDS,
            "max": max(ks) * N_WORLDS,
        },
        "illustrative_relative_compute_at_median_k": {
            "note": (
                "Fixed frozen support; not measured wall time. "
                "K×8 : K×12 : K×16 = 1 : 1.5 : 2."
            ),
            "median_k": median_k,
            "k_times_8": median_k * 8,
            "k_times_12": median_k * 12,
            "k_times_16": median_k * 16,
            "ratios_vs_k_times_8": [1.0, 1.5, 2.0],
        },
        "per_seed": parsed,
    }


def _fixture_row(cands: list[list[float]], seed: int = 0) -> dict:
    return {
        "seed": seed,
        "production_selected_index": 0,
        "production_root_count": len(cands),
        "candidate_rows": [
            {
                "index": i,
                "notation": f"c{i}",
                "root_id": f"id{i}",
                "score": 0,
                "world_values": vals,
                "world_reply_scores": [0.0] * N_WORLDS,
            }
            for i, vals in enumerate(cands)
        ],
    }


def self_test() -> None:
    winners = [0, 0, 0, 1, 1, 2]
    got = pairwise_agreement(winners)
    if abs(got - 4 / 15) > 1e-12:
        raise SystemExit(f"self-test agreement {got} != {4 / 15}")

    equal = _fixture_row([[1.0] * N_WORLDS, [1.0] * N_WORLDS])
    tied = analyze_width(equal, 8)
    if tied["block_winners"] != [0, 0, 0, 0, 0, 0]:
        raise SystemExit(f"tie-break failed: {tied['block_winners']}")

    opposite = _fixture_row(
        [
            [1.0] * 24 + [0.0] * 24,
            [0.0] * 24 + [1.0] * 24,
        ]
    )
    w8 = analyze_width(opposite, 8)
    if w8["block_winners"] != [0, 0, 0, 1, 1, 1]:
        raise SystemExit(f"width8 winners {w8['block_winners']}")
    if abs(w8["pairwise_block_agreement"] - 0.4) > 1e-12:
        raise SystemExit(f"width8 pairwise {w8['pairwise_block_agreement']}")
    if abs(w8["crossfit_loo_regret"] - 0.2) > 1e-12:
        raise SystemExit(f"width8 loo regret {w8['crossfit_loo_regret']}")

    w12 = analyze_width(opposite, 12)
    if w12["block_winners"] != [0, 0, 1, 1]:
        raise SystemExit(f"width12 winners {w12['block_winners']}")
    if abs(w12["pairwise_block_agreement"] - (2 / 6)) > 1e-12:
        raise SystemExit(f"width12 pairwise {w12['pairwise_block_agreement']}")

    w16 = analyze_width(opposite, 16)
    if w16["block_winners"] != [0, 0, 1]:
        raise SystemExit(f"width16 winners {w16['block_winners']}")
    if abs(w16["pairwise_block_agreement"] - (1 / 3)) > 1e-12:
        raise SystemExit(f"width16 pairwise {w16['pairwise_block_agreement']}")

    mixed = _fixture_row([[1.0] * N_WORLDS, [0.0] * N_WORLDS])
    for width in BLOCK_WIDTHS:
        parsed = analyze_width(mixed, width)
        if parsed["all_blocks_agree"] != 1 or parsed["n_distinct_block_winners"] != 1:
            raise SystemExit(f"width {width} expected unanimous winner")
        if parsed["candidate_world_evaluations_k_times_48"] != 2 * N_WORLDS:
            raise SystemExit("K×48 mismatch")

    bad = _fixture_row([[1.0] * N_WORLDS, [0.0] * 47 + [1.0]])
    bad["candidate_rows"][1]["world_values"] = [0.0] * 47
    try:
        verify_shared_world_alignment(bad)
    except ValueError:
        pass
    else:
        raise SystemExit("expected alignment failure")

    print(json.dumps({
        "self_test": "PASS",
        "label": LABEL,
        "pairwise_fixture": got,
        "width8_loo_regret_fixture": w8["crossfit_loo_regret"],
        "tie_break": "lowest_support_index",
    }))


def verify_freeze_inputs(raw: dict, freeze: dict) -> list[str]:
    errors = []
    pos_sha = sha(POSITIONS)
    meta_sha = sha(POSITIONS_META)
    if pos_sha != freeze["positions_sha256"]:
        errors.append("positions.jsonl hash mismatch vs source_freeze")
    if pos_sha != raw["positions_sha256"]:
        errors.append("positions.jsonl hash mismatch vs raw_diagnostic")
    if raw["positions_sha256"] != freeze["positions_sha256"]:
        errors.append("raw vs freeze positions_sha256 mismatch")
    if meta_sha != freeze["positions_meta_sha256"]:
        errors.append("positions.meta.json hash mismatch vs source_freeze")
    if raw["lexicon_sha256"] != freeze["lexicon_sha256"]:
        errors.append("raw vs freeze lexicon_sha256 mismatch")
    if raw["extension_sha256"] != freeze["extension_sha256"]:
        errors.append("raw vs freeze extension_sha256 mismatch")
    for name, digest in raw["source_sha256"].items():
        if freeze["source_sha256"].get(name) != digest:
            errors.append(f"raw vs freeze source hash mismatch: {name}")
    rows = raw["results"]
    if [int(r["seed"]) for r in rows] != EXPECTED_SEEDS or len(rows) != 20:
        errors.append("seed panel mismatch")
    if int(raw.get("n_worlds", N_WORLDS)) != N_WORLDS:
        errors.append("n_worlds mismatch")
    for row in rows:
        if not row.get("completed"):
            errors.append(f"seed {row['seed']}: incomplete")
        if row.get("cap_hit"):
            errors.append(f"seed {row['seed']}: cap_hit")
        try:
            verify_shared_world_alignment(row)
        except ValueError as exc:
            errors.append(str(exc))
    return errors


def fmt_ci(obj: dict) -> str:
    return f"{obj['mean']:.6g} (95% t CI [{obj['lower_95']:.6g}, {obj['upper_95']:.6g}])"


def write_markdown(result: dict, path: Path) -> None:
    w = result["by_block_width"]
    orig = result["original_preregistered_endpoints_authoritative"]
    lines = [
        "# M-957 post-hoc contiguous rebin sensitivity",
        "",
        "**Exploratory / post-hoc only.** Not independent confirmation. "
        "Not a preregistered outcome. Does **not** create an implementation go/no-go threshold. "
        "The original preregistered M-957 endpoints remain authoritative.",
        "",
        "All widths reuse the **same ordered 48 worlds and 20 positions**. "
        "Cross-width comparisons are **paired sensitivity**, not independent evidence.",
        "",
        "## Input hashes",
        "",
        f"- positions.jsonl SHA-256 `{result['positions_sha256']}`",
        f"- positions.meta.json SHA-256 `{result['positions_meta_sha256']}`",
        f"- raw_diagnostic.json SHA-256 `{result['raw_diagnostic_sha256']}`",
        f"- source_freeze.json SHA-256 `{result['source_freeze_sha256']}`",
        f"- original analysis.json SHA-256 `{result['original_analysis_sha256']}` (read-only; not overwritten)",
        f"- this script SHA-256 `{result['analysis_script_sha256']}`",
        f"- freeze match: `{result['freeze_input_hashes_match']}`",
        "",
        "## Authoritative original M-957 (cited, not re-decided)",
        "",
        f"- Primary pairwise (6×8): **{orig['primary_pairwise_block_agreement']['mean']:.6g}** "
        f"(95% t CI [{orig['primary_pairwise_block_agreement']['lower_95']:.6g}, "
        f"{orig['primary_pairwise_block_agreement']['upper_95']:.6g}]).",
        f"- All-six agree **{orig['all_six_agree']['successes']}/{orig['all_six_agree']['n']}**.",
        f"- Half-sample cross-fit regret **{orig['crossfit_regret']['mean']:.6g}** "
        f"(95% t CI [{orig['crossfit_regret']['lower_95']:.6g}, {orig['crossfit_regret']['upper_95']:.6g}]).",
        "",
        "Width-8 **pairwise / all-agree / modal / distinct / Spearman** below recompute the same contiguous 8-world blocks from raw values (sanity vs original). "
        "Width-8 **LOO complementary-world regret is a different definition** from the preregistered half-sample split and is post-hoc.",
        "",
        "## Exploratory block-width metrics",
        "",
    ]
    for size in BLOCK_WIDTHS:
        s = w[str(size)]
        aa = s["all_blocks_agree"]
        lines += [
            f"### Width {size} ({s['n_blocks']} blocks) — {LABEL}",
            "",
            f"- (a) Pairwise block-move agreement: **{fmt_ci(s['pairwise_block_agreement'])}**.",
            f"- (b) All-block agree **{aa['successes']}/{aa['n']}** "
            f"(Wilson 95% CI [{aa['wilson_95_ci'][0]:.6g}, {aa['wilson_95_ci'][1]:.6g}]); "
            f"mean modal frequency **{fmt_ci(s['modal_frequency'])}**; "
            f"mean distinct winners **{fmt_ci(s['n_distinct_block_winners'])}**.",
            f"- (c) Leave-one-block-out complementary-world selection regret: **{fmt_ci(s['crossfit_loo_regret'])}**.",
            f"- (d) Mean pairwise Spearman of block-mean vectors: **{fmt_ci(s['spearman_mean_pairwise'])}**.",
            "",
        ]
    rel = w["8"]["illustrative_relative_compute_at_median_k"]
    kinfo = w["8"]["support_size_k"]
    keval = w["8"]["candidate_world_evaluations_k_times_48"]
    lines += [
        "## Support and illustrative compute (frozen K, not wall time)",
        "",
        f"- Per-position support K: median **{kinfo['median']}** (range {kinfo['min']}–{kinfo['max']}).",
        f"- Frozen candidate×world evaluations K×48: median **{keval['median']}** "
        f"(range {keval['min']}–{keval['max']}).",
        f"- Illustrative one-block work at median K={rel['median_k']}: "
        f"K×8={rel['k_times_8']}, K×12={rel['k_times_12']}, K×16={rel['k_times_16']} "
        f"(ratios **1 : 1.5 : 2**).",
        "",
        "## Dependence / limitations",
        "",
        "- Same 20 ply-12 Greedy public states and same 48 worlds; rebinned contiguously.",
        "- Native two-ply utilities, not match outcomes; production support only.",
        "- n=20 clusters; CIs are cluster t / Wilson, not causal estimates.",
        "- Larger blocks use overlapping world subsets of the smaller blocks; they are not new samples.",
        "- Working-tree engine files may now differ from the freeze; this script **does not re-evaluate** the engine.",
        "",
        "## Proposed implications (not routing, not a gate)",
        "",
        "If agreement rises and LOO regret falls as contiguous blocks widen on this **same** matrix, "
        "that is consistent with 8-trial sampling variance on this cohort. It does **not** authorize "
        "changing production trials, allocator, or defaults. Any intervention still needs a **new** "
        "preregistered comparison on unused seeds.",
        "",
    ]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return

    freeze = json.loads(FREEZE.read_text(encoding="utf-8"))
    raw = json.loads(RAW.read_text(encoding="utf-8"))
    original = json.loads(ORIGINAL_ANALYSIS.read_text(encoding="utf-8"))
    errors = verify_freeze_inputs(raw, freeze)
    if errors:
        result = {
            "experiment_id": "M-957",
            "analysis": "rebin_sensitivity",
            "status": "INVALID",
            "label": LABEL,
            "integrity_errors": sorted(set(errors)),
        }
        out = EXP / "rebin_sensitivity.json"
        out.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        print(json.dumps(result, indent=2))
        raise SystemExit(2)

    by_width = {}
    sanity_errors = []
    for block_size in BLOCK_WIDTHS:
        parsed = [analyze_width(row, block_size) for row in raw["results"]]
        by_width[str(block_size)] = summarize_width(parsed, block_size)
        if block_size == 8:
            for p, orig in zip(parsed, original["per_seed"]):
                if abs(p["pairwise_block_agreement"] - orig["pairwise_block_agreement"]) > 1e-12:
                    sanity_errors.append(f"seed {p['seed']}: width-8 pairwise mismatch vs original analysis")
                if p["all_blocks_agree"] != orig["all_six_agree"]:
                    sanity_errors.append(f"seed {p['seed']}: width-8 all-agree mismatch vs original analysis")
                if abs(p["spearman_mean_pairwise"] - orig["spearman_mean_pairwise"]) > 1e-12:
                    sanity_errors.append(f"seed {p['seed']}: width-8 Spearman mismatch vs original analysis")
                if abs(p["modal_frequency"] - orig["modal_frequency"]) > 1e-12:
                    sanity_errors.append(f"seed {p['seed']}: width-8 modal mismatch vs original analysis")
                if p["n_distinct_block_winners"] != orig["n_distinct_block_winners"]:
                    sanity_errors.append(f"seed {p['seed']}: width-8 distinct mismatch vs original analysis")
    if sanity_errors:
        raise SystemExit("width-8 sanity vs original analysis failed: " + "; ".join(sanity_errors[:8]))

    result = {
        "experiment_id": "M-957",
        "analysis": "rebin_sensitivity",
        "status": "EXPLORATORY_POST_HOC",
        "label": LABEL,
        "authoritative": False,
        "independent_confirmation": False,
        "creates_implementation_threshold": False,
        "dependence": (
            "All block widths reuse the same ordered 48 worlds and 20 positions. "
            "Cross-width comparisons are paired sensitivity only, not independent evidence."
        ),
        "crossfit_definition": (
            "Leave-one-contiguous-block-out: block winner selected on its block mean "
            "(lowest index on ties), scored on complementary worlds vs complementary oracle. "
            "Average over blocks, then 20-cluster mean and two-sided 95% Student-t CI. "
            "This is not the preregistered M-957 half-sample (blocks 1-3 vs 4-6) regret."
        ),
        "tie_break": "lowest_support_index",
        "recomputed_from": "raw per-candidate world_values; not summary-only shortcuts",
        "shared_world_alignment": "verified: sequential unique indices, unique root_id, common 48-length finite rows",
        "freeze_input_hashes_match": True,
        "positions_sha256": sha(POSITIONS),
        "positions_meta_sha256": sha(POSITIONS_META),
        "raw_diagnostic_sha256": sha(RAW),
        "source_freeze_sha256": sha(FREEZE),
        "original_analysis_sha256": sha(ORIGINAL_ANALYSIS),
        "preregistration_sha256": freeze["protocol_sha256"],
        "analysis_script_sha256": sha(Path(__file__).resolve()),
        "original_preregistered_endpoints_authoritative": {
            "primary_pairwise_block_agreement": original["primary_pairwise_block_agreement"],
            "all_six_agree": original["all_six_agree"],
            "crossfit_regret": original["crossfit_regret"],
            "spearman_mean_pairwise": original["spearman_mean_pairwise"],
            "source": "ai-vault-scrabble/AI_Vault/experiments/M-957/analysis.json",
        },
        "by_block_width": by_width,
        "proposed_implications_not_a_gate": (
            "Agreement/regret changing with block width on this reused matrix is consistent with "
            "sampling variance; it is not authorization to change defaults. New work needs a new preregistration."
        ),
    }
    json_path = EXP / "rebin_sensitivity.json"
    md_path = EXP / "rebin_sensitivity.md"
    json_path.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    write_markdown(result, md_path)
    print(json.dumps({
        "status": result["status"],
        "label": LABEL,
        "freeze_input_hashes_match": True,
        "positions_sha256": result["positions_sha256"],
        "raw_diagnostic_sha256": result["raw_diagnostic_sha256"],
        "source_freeze_sha256": result["source_freeze_sha256"],
        "width8_pairwise": by_width["8"]["pairwise_block_agreement"],
        "width12_pairwise": by_width["12"]["pairwise_block_agreement"],
        "width16_pairwise": by_width["16"]["pairwise_block_agreement"],
        "width8_loo_regret": by_width["8"]["crossfit_loo_regret"],
        "width12_loo_regret": by_width["12"]["crossfit_loo_regret"],
        "width16_loo_regret": by_width["16"]["crossfit_loo_regret"],
        "wrote": [str(json_path), str(md_path)],
        "overwrote_original_analysis": False,
    }, indent=2))


if __name__ == "__main__":
    main()
