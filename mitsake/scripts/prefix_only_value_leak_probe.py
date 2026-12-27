"""Independent correction of M1487/M1488 prefix-value evaluation.

Exploration only. Reconstructs prefix-only public decision states from the three
released control cohorts M1474/M1475/M1476, verifies empty-cell/owner
consistency, reproduces the legacy leaky pre-move metrics to identify the timing
leak, evaluates the same frozen M1373 candidate model on prefix-only inputs,
and compares against the specified no-fit score+bag normal baseline.

No training, integration, official seeds, external games, defaults, or strength
claims.
"""
from __future__ import annotations

import hashlib
import json
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import torch

ROOT = Path(r"C:\GitHub\scrabble")
VAULT = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
sys.path[:0] = [
    str(ROOT / "mitsake"),
    str(ROOT / "training"),
    str(ROOT / "docs" / "research" / "discovery" / "tools"),
]
import m1243_spatial_value as base  # noqa: E402
import m1373_spatial_outcome as outcome  # noqa: E402
from plateau_references import control_data, digest, load  # noqa: E402

MODEL = VAULT / "M1373_models" / "candidate.pt"
FIT = VAULT / "M1373_models" / "fit.json"
OUT = VAULT / "PREFIX_ONLY_VALUE_CORRECTION_2026-12-27.json"
COHORTS = ("M1474", "M1475", "M1476")
PHASES = ("0", "1-6", "7-14", "15-30", "31+")
BOOTSTRAP_SEED = 149200001
BOOTSTRAPS = 20000


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def phase_name(bag: int) -> str:
    if bag == 0:
        return "0"
    if bag <= 6:
        return "1-6"
    if bag <= 14:
        return "7-14"
    if bag <= 30:
        return "15-30"
    return "31+"


def board_strings(r: dict) -> tuple[str, str]:
    before = "".join(str(x) for x in r["board_before"])
    after = "".join(str(x) for x in r["board_after"])
    if len(before) != 225 or len(after) != 225:
        raise ValueError("board must have 225 cells")
    return before, after


def build_cohort(experiment: str):
    path, panel = control_data(experiment)
    outcomes = {
        (int(g["seed"]), int(g["index"])): float(g["outcome_a"])
        for g in panel["games_detail"]
    }
    spreads = {
        (int(g["seed"]), int(g["index"])): int(g["spread_search"])
        for g in panel["games_detail"]
    }
    games: dict[tuple[int, int], list[dict]] = defaultdict(list)
    with path.open(encoding="utf-8-sig") as f:
        for line in f:
            r = json.loads(line)
            if r.get("event_type") == "completed_decision":
                games[(int(r["seed"]), int(r["game_index"]))].append(r)

    legacy_rows = []
    prefix_rows = []
    diagnostics = {
        "legacy_empty_owner_marker_rows": 0,
        "legacy_empty_owner_marker_cells": 0,
        "legacy_rows_with_occupied_owner_mismatch": 0,
        "prefix_empty_owner_marker_rows": 0,
        "prefix_empty_owner_marker_cells": 0,
        "prefix_rows_with_occupied_owner_missing": 0,
        "prefix_rows_with_occupied_owner_mismatch": 0,
        "search_rows": 0,
        "search_nonplay_rows": 0,
        "search_move_kinds": {},
        "board_continuity_errors": 0,
        "prefix_owner_update_errors": 0,
        "prefix_empty_cells_checked": 0,
        "prefix_occupied_cells_checked": 0,
        "games": len(games),
    }
    for (seed, gi), game_rows in games.items():
        key = (seed, gi)
        if key not in outcomes:
            raise ValueError(f"missing outcome for {experiment} {key}")
        outcome_a = outcomes[key]
        spread = spreads[key]
        expected_wdl = 2 if outcome_a == 1.0 else 1 if outcome_a == 0.5 else 0
        spread_wdl = 2 if spread > 0 else 1 if spread == 0 else 0
        if expected_wdl != spread_wdl:
            raise ValueError(f"outcome/spread mismatch {experiment} {key}")
        game_rows = sorted(game_rows, key=lambda r: int(r["turn_index"]))
        # Legacy reconstruction, mirroring m1487/m1488: update owners using
        # board_before->board_after before emitting the Search row.
        legacy_owners = np.zeros(225, dtype=np.int16)
        legacy_prev = "." * 225
        # Prefix-only reconstruction: owner map reflects only boards strictly
        # before the current decision.
        prefix_owners = np.zeros(225, dtype=np.int16)
        prefix_prev = "." * 225
        for r in game_rows:
            before, after = board_strings(r)
            if before != legacy_prev:
                diagnostics["board_continuity_errors"] += 1
            actor = int(r["player"])
            # Update legacy owner map BEFORE emitting row (the timing leak).
            for pos, (old, new) in enumerate(zip(before, after)):
                if old == "." and new != ".":
                    legacy_owners[pos] = actor + 1
                elif old != "." and old != new:
                    diagnostics["legacy_rows_with_occupied_owner_mismatch"] += 1
            legacy_prev = after

            if r.get("agent_id") == "search":
                pv = r.get("public_view_before")
                if not isinstance(pv, dict) or "rack" not in pv:
                    raise ValueError(f"missing public view {experiment} {key}")
                rack = [str(t).upper() for t in pv["rack"]]
                scores = [int(x) for x in r["scores_before"]]
                bag = int(r["bag_count_before"])
                score_me, score_opp = scores[actor], scores[1 - actor]
                rack_counts, unseen_counts = base._rack_and_unseen(before, rack)
                phase = phase_name(bag)
                globals_ = np.asarray(
                    [
                        (score_me - score_opp) / 500.0,
                        score_me / 500.0,
                        score_opp / 500.0,
                        bag / 100.0,
                        before.count(".") / 225.0,
                        int(r["turn_index"]) / 180.0,
                        len(rack) / 7.0,
                        sum(t in "AEIOU" for t in rack) / 7.0,
                        rack.count("S") / 2.0,
                        rack.count("?") / 2.0,
                        1.0,
                        0.0,
                        0.0,
                    ],
                    dtype=np.float32,
                )
                base_row = {
                    "seed": seed,
                    "game_index": gi,
                    "turn_index": int(r["turn_index"]),
                    "bag": bag,
                    "phase": phase,
                    "tile": base._board_ids(before),
                    "premium": base.PREMIUMS_FLAT.copy(),
                    "tile_counts": np.stack((rack_counts, unseen_counts), axis=1),
                    "globals": globals_,
                    "wdl": expected_wdl,
                    "next_opp": np.zeros(225, dtype=np.float32),
                    "next_self": np.zeros(225, dtype=np.float32),
                    "opp_mask": 0.0,
                    "self_mask": 0.0,
                    "acting_margin": int(score_me - score_opp),
                    "bag_before": bag,
                }
                # Legacy row: leaky owner map.
                legacy_rel = np.where(
                    legacy_owners == actor + 1,
                    1,
                    np.where(legacy_owners == (1 - actor) + 1, 2, 0),
                ).astype(np.int64)
                empty_mask = np.asarray([c == "." for c in before], dtype=bool)
                legacy_empty_markers = int(np.count_nonzero(legacy_rel[empty_mask]))
                if legacy_empty_markers:
                    diagnostics["legacy_empty_owner_marker_rows"] += 1
                    diagnostics["legacy_empty_owner_marker_cells"] += legacy_empty_markers
                legacy_rows.append({**base_row, "owner": legacy_rel})

                # Prefix-only row: owner map before applying this move.
                if before != prefix_prev:
                    diagnostics["prefix_owner_update_errors"] += 1
                prefix_rel = np.where(
                    prefix_owners == actor + 1,
                    1,
                    np.where(prefix_owners == (1 - actor) + 1, 2, 0),
                ).astype(np.int64)
                occupied_mask = ~empty_mask
                prefix_empty_markers = int(np.count_nonzero(prefix_rel[empty_mask]))
                diagnostics["prefix_empty_cells_checked"] += int(empty_mask.sum())
                diagnostics["prefix_occupied_cells_checked"] += int(occupied_mask.sum())
                if prefix_empty_markers:
                    diagnostics["prefix_empty_owner_marker_rows"] += 1
                    diagnostics["prefix_empty_owner_marker_cells"] += prefix_empty_markers
                missing_occupied = int(
                    np.count_nonzero(prefix_rel[occupied_mask] == 0)
                )
                if missing_occupied:
                    diagnostics["prefix_rows_with_occupied_owner_missing"] += 1
                    diagnostics["prefix_rows_with_occupied_owner_mismatch"] += 1
                elif np.any(~np.isin(prefix_owners[occupied_mask], [1, 2])):
                    diagnostics["prefix_rows_with_occupied_owner_mismatch"] += 1
                kind = str(r.get("move_kind", ""))
                diagnostics["search_rows"] += 1
                diagnostics["search_move_kinds"][kind] = (
                    diagnostics["search_move_kinds"].get(kind, 0) + 1
                )
                if kind != "play":
                    diagnostics["search_nonplay_rows"] += 1
                prefix_rows.append({**base_row, "owner": prefix_rel})

            # AFTER the current row, update prefix owners for the next turn.
            for pos, (old, new) in enumerate(zip(before, after)):
                if old == "." and new != ".":
                    prefix_owners[pos] = actor + 1
                elif old != "." and old != new:
                    diagnostics["prefix_owner_update_errors"] += 1
            prefix_prev = after
    diagnostics["search_move_kinds"] = dict(sorted(diagnostics["search_move_kinds"].items()))
    return path, legacy_rows, prefix_rows, diagnostics


def normal_cdf(z: float) -> float:
    return 0.5 * (1.0 + math.erf(z / math.sqrt(2.0)))


def baseline_probabilities(rows: list[dict]) -> np.ndarray:
    probs = np.zeros((len(rows), 3), dtype=np.float64)
    for i, row in enumerate(rows):
        mu = float(row["acting_margin"])
        sigma = 25.0 * math.sqrt(1.0 + float(row["bag_before"]) / 8.0)
        # final spread in [-0.5, +0.5] is a draw; win above +0.5.
        loss = normal_cdf((-0.5 - mu) / sigma)
        draw_cdf = normal_cdf((0.5 - mu) / sigma)
        draw = max(0.0, draw_cdf - loss)
        win = max(0.0, 1.0 - draw_cdf)
        probs[i] = (loss, draw, win)
        probs[i] /= probs[i].sum()
    return probs


def metric_arrays(probs: np.ndarray, labels: np.ndarray):
    idx = np.arange(len(labels))
    clipped = np.clip(probs[idx, labels], 1e-8, 1.0)
    logloss = -np.log(clipped)
    onehot = np.eye(3, dtype=np.float64)[labels]
    brier = np.sum((probs - onehot) ** 2, axis=1)
    accuracy = (np.argmax(probs, axis=1) == labels).astype(np.float64)
    return logloss, brier, accuracy


def summarize(probs, labels, rows, phase=None):
    if phase is not None:
        sel = np.asarray([i for i, r in enumerate(rows) if r["phase"] == phase], dtype=np.int64)
    else:
        sel = np.arange(len(rows))
    if len(sel) == 0:
        return {"rows": 0}
    ll, br, acc = metric_arrays(probs[sel], labels[sel])
    return {
        "rows": int(len(sel)),
        "games": len({(rows[i]["seed"], rows[i]["game_index"]) for i in sel}),
        "logloss": float(ll.mean()),
        "brier": float(br.mean()),
        "accuracy": float(acc.mean()),
    }


def cluster_bootstrap_diff(rows, model_metric, baseline_metric, phases=("all", "1-6")):
    """Percentile CI for per-row mean metric difference resampling seed deals."""
    seeds = sorted({int(r["seed"]) for r in rows})
    seed_index = {seed: i for i, seed in enumerate(seeds)}
    diffs = np.asarray(model_metric) - np.asarray(baseline_metric)
    rng = np.random.default_rng(BOOTSTRAP_SEED)
    draws = rng.integers(0, len(seeds), size=(BOOTSTRAPS, len(seeds)))
    out = {}
    for phase in phases:
        if phase == "all":
            sel = np.arange(len(rows))
        else:
            sel = np.asarray([i for i, r in enumerate(rows) if r["phase"] == phase], dtype=np.int64)
        sums = np.zeros(len(seeds), dtype=np.float64)
        counts = np.zeros(len(seeds), dtype=np.float64)
        for i in sel:
            si = seed_index[int(rows[i]["seed"])]
            sums[si] += diffs[i]
            counts[si] += 1.0
        boot_sum = sums[draws].sum(axis=1)
        boot_n = counts[draws].sum(axis=1)
        ok = boot_n > 0
        samples = boot_sum[ok] / boot_n[ok]
        out[phase] = {
            "mean_delta_model_minus_baseline": float(diffs[sel].mean()) if len(sel) else None,
            "ci95": [
                float(np.quantile(samples, 0.025)),
                float(np.quantile(samples, 0.975)),
            ],
            "clusters": len(seeds),
            "bootstrap_replicates": int(BOOTSTRAPS),
            "cluster_unit": "game seed/deal",
        }
    return out


def evaluate(rows, model, baseline_probs=None):
    probs, labels = outcome.predict(model, rows)
    probs = probs.astype(np.float64)
    if baseline_probs is None:
        baseline_probs = baseline_probabilities(rows)
    model_ll, model_br, model_acc = metric_arrays(probs, labels)
    base_ll, base_br, base_acc = metric_arrays(baseline_probs, labels)
    counts = np.bincount(labels, minlength=3)
    prior = counts / len(labels)
    prior_probs = np.tile(prior, (len(labels), 1))
    prior_ll, prior_br, prior_acc = metric_arrays(prior_probs, labels)
    result = {
        "rows": len(rows),
        "games": len({(r["seed"], r["game_index"]) for r in rows}),
        "class_counts_loss_draw_win": counts.tolist(),
        "mean_prob_loss_draw_win": [float(x) for x in probs.mean(axis=0)],
        "model": summarize(probs, labels, rows),
        "baseline_score_bag_normal": summarize(baseline_probs, labels, rows),
        "constant_prior": {
            "logloss": float(prior_ll.mean()),
            "brier": float(prior_br.mean()),
            "accuracy": float(prior_acc.mean()),
        },
        "model_minus_baseline": cluster_bootstrap_diff(
            rows, model_br, base_br, phases=("all", "1-6")
        ),
        "model_logloss_minus_baseline": cluster_bootstrap_diff(
            rows, model_ll, base_ll, phases=("all", "1-6")
        ),
        "by_phase": {},
    }
    for phase in PHASES:
        entry = {
            "model": summarize(probs, labels, rows, phase),
            "baseline_score_bag_normal": summarize(baseline_probs, labels, rows, phase),
        }
        if entry["model"]["rows"]:
            sel = np.asarray(
                [i for i, r in enumerate(rows) if r["phase"] == phase],
                dtype=np.int64,
            )
            entry["model_minus_baseline_brier"] = cluster_bootstrap_diff(
                rows,
                model_br,
                base_br,
                phases=(phase,),
            )[phase]
            entry["model_brier_gain_vs_constant_prior"] = float(
                prior_br[sel].mean() - model_br[sel].mean()
            )
            entry["baseline_brier_gain_vs_constant_prior"] = float(
                prior_br[sel].mean() - base_br[sel].mean()
            )
        result["by_phase"][phase] = entry
    return result, probs, labels, baseline_probs


def main() -> int:
    fit = load(FIT)
    if sha256(MODEL) != fit["models"]["candidate"]["sha256"]:
        raise RuntimeError("frozen M1373 model hash mismatch")
    model = outcome.OutcomeSpatialValueNet().cpu()
    state = torch.load(MODEL, map_location="cpu", weights_only=True)
    if state.get("supervision") not in ("candidate", "outcome"):
        raise RuntimeError("unexpected M1373 supervision")
    model.load_state_dict(state["state_dict"])
    model.eval()

    legacy_expected = {
        "M1474": {
            "rows": 1461,
            "mean_wdl_logloss": 0.49878180027008057,
            "wdl_accuracy": 0.7535934291581109,
            "mean_brier": 0.3232986573590834,
        },
        "M1475": {
            "rows": 1458,
            "mean_wdl_logloss": 0.5030981302261353,
            "wdl_accuracy": 0.7517146776406035,
            "mean_brier": 0.3212353332812214,
        },
        "M1476": {
            "rows": 2412,
            "mean_wdl_logloss": 0.591090977191925,
            "wdl_accuracy": 0.7072968490878938,
            "mean_brier": 0.38157488448726834,
        },
    }
    expected_baseline_brier = {
        "M1474": 0.2927,
        "M1475": 0.2969,
        "M1476": 0.3500,
    }
    result = {
        "schema": "mitsake-prefix-only-value-correction/v1",
        "stage": "exploration",
        "claim_scope": "corrected_exploratory_retrospective_no_training_no_integration",
        "supersedes": [
            "EXPL-1487 pre-move decision-state claims",
            "EXPL-1488 pre-move cross-cohort claims",
        ],
        "not_superseded": [
            "M1486 post-action evaluation (separate interpretation; no empty-square timing leak, but not pre-move evidence)",
            "DEV-1489 model-leaf negative probe (separate interpretation; owner map applied after moves)",
        ],
        "model_sha256": sha256(MODEL),
        "model_fit_sha256": sha256(FIT),
        "config": {
            "cohorts": list(COHORTS),
            "bootstrap_seed": BOOTSTRAP_SEED,
            "bootstrap_replicates": BOOTSTRAPS,
            "baseline_definition": (
                "No-fit public normal baseline: final spread ~ Normal(mean=acting margin, "
                "sd=25*sqrt(1+bag_before/8)); loss if final spread < -0.5, draw if "
                "in [-0.5,+0.5], win if >+0.5; probabilities are normal CDF interval "
                "masses; Brier is summed over the three classes."
            ),
            "prefix_only_definition": (
                "Board, rack, scores, bag, turn, and owner map use only boards strictly "
                "before the current decision; current row's board_after is applied only "
                "after emitting the row. Empty cells must have owner 0; every occupied "
                "cell must have a valid owner."
            ),
        },
        "cohorts": {},
        "source_paths": {
            "legacy_scripts": [
                "mitsake/scripts/m1487_m1373_decision_state_probe.py",
                "mitsake/scripts/m1488_m1373_cross_cohort_probe.py",
            ],
            "model_training_and_feature_code": [
                "training/m1373_spatial_outcome.py",
                "training/m1243_spatial_value.py",
            ],
            "old_artifacts_preserved": [
                "ai-vault-scrabble/AI_Vault/experiments/EXPL1487_decision_state_probe.json",
                "ai-vault-scrabble/AI_Vault/experiments/EXPL1488_cross_cohort_probe.json",
                "ai-vault-scrabble/AI_Vault/experiments/M1486_zero_shot_validation.json",
            ],
            "corrected_script": "mitsake/scripts/prefix_only_value_leak_probe.py",
        },
        "official_seeds_used": False,
        "external_games_used": False,
        "training_performed": False,
        "integration_performed": False,
        "strength_inference_permitted": False,
    }
    all_prefix_rows = []
    for experiment in COHORTS:
        path, legacy_rows, prefix_rows, diagnostics = build_cohort(experiment)
        legacy_result, _, _, _ = evaluate(legacy_rows, model)
        # Reuse exact model/baseline computed values in corrected evaluation by
        # calling evaluate separately for clarity and full records.
        prefix_result, prefix_probs, labels, prefix_baseline = evaluate(prefix_rows, model)
        all_prefix_rows.extend(prefix_rows)
        old = legacy_expected[experiment]
        result["cohorts"][experiment] = {
            "turns_sha256": digest(path),
            "diagnostics": diagnostics,
            "legacy_leaky_reproduction": {
                "computed_rows": legacy_result["rows"],
                "computed_mean_wdl_logloss": legacy_result["model"]["logloss"],
                "computed_wdl_accuracy": legacy_result["model"]["accuracy"],
                "computed_mean_brier": legacy_result["model"]["brier"],
                "old_artifact_reference": old,
                "rows_match": legacy_result["rows"] == old["rows"],
                "logloss_match_abs_diff": abs(
                    legacy_result["model"]["logloss"] - old["mean_wdl_logloss"]
                ),
                "accuracy_match_abs_diff": abs(
                    legacy_result["model"]["accuracy"] - old["wdl_accuracy"]
                ),
                "brier_match_abs_diff": abs(
                    legacy_result["model"]["brier"] - old["mean_brier"]
                ),
            },
            "prefix_only_evaluation": prefix_result,
            "baseline_brier_expected_reference": expected_baseline_brier[experiment],
            "baseline_brier_computed": prefix_result["baseline_score_bag_normal"]["brier"],
            "baseline_brier_abs_diff_from_reference": abs(
                prefix_result["baseline_score_bag_normal"]["brier"]
                - expected_baseline_brier[experiment]
            ),
        }
        print(
            json.dumps(
                {
                    "cohort": experiment,
                    "rows": prefix_result["rows"],
                    "leak_diagnostics": diagnostics,
                    "legacy": legacy_result["model"],
                    "prefix_model": prefix_result["model"],
                    "baseline": prefix_result["baseline_score_bag_normal"],
                    "delta_brier": prefix_result["model_minus_baseline"]["all"],
                    "delta_logloss": prefix_result["model_logloss_minus_baseline"]["all"],
                }
            ),
            flush=True,
        )
    combined_result, _, _, _ = evaluate(all_prefix_rows, model)
    result["combined_three_cohorts"] = combined_result
    print(
        json.dumps(
            {
                "cohort": "COMBINED",
                "rows": combined_result["rows"],
                "prefix_model": combined_result["model"],
                "baseline": combined_result["baseline_score_bag_normal"],
                "delta_brier": combined_result["model_minus_baseline"],
                "delta_logloss": combined_result["model_logloss_minus_baseline"],
            }
        ),
        flush=True,
    )
    OUT.write_text(json.dumps(result, indent=2, allow_nan=False), encoding="utf-8")
    print(json.dumps({"written": str(OUT)}, indent=2), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
