#!/usr/bin/env python3
"""POST_HOC_DEVELOPMENT M-957 12x8 vs 8x12 budget reshape diagnostic.

Exploratory tuning data only. Not confirmation. Not a keep/revert court.
Does not authorize adoption or default change. Does not overwrite M-957
preregistered artifacts. Reuses consumed-but-authorized-as-development
M-957 public positions and sampler; no new games or seed reservations.
"""
from __future__ import annotations

import argparse
import collections
import hashlib
import json
import math
import platform
import random
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PACKAGE = ROOT / "mitsake"
sys.path.insert(0, str(PACKAGE))

LABEL = "POST_HOC_DEVELOPMENT"
ANALYSIS = "budget_reshape"
SEEDS = tuple(range(20298795, 20298815))
N_WORLDS = 48
HALF = 24
SEARCH_SEED_OFFSET = 957000
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments/M-957"
POSITIONS = EXP / "positions.jsonl"
POSITIONS_META = EXP / "positions.meta.json"
RAW = EXP / "raw_diagnostic.json"
FREEZE = EXP / "source_freeze.json"
COMPLETION = EXP / "completion.json"
PROTOCOL = ROOT / "ai-vault-scrabble/AI_Vault/experiments/M-957_root_value_uncertainty_preregistration.md"
OUT_JSON = EXP / "budget_reshape.json"
OUT_MD = EXP / "budget_reshape.md"

PRODUCTION = {
    "name": "production_12x8",
    "candidates": 12,
    "trials": 8,
    "candidate_pool": "equity_score_union",
    "rollout_depth": 2,
    "rollout_depth_ms_cap": 6000.0,
}
CANDIDATE = {
    "name": "candidate_8x12",
    "candidates": 8,
    "trials": 12,
    "candidate_pool": "equity_score_union",
    "rollout_depth": 2,
    "rollout_depth_ms_cap": 6000.0,
}

PROTECTED_M957 = (
    "source_freeze.json",
    "positions.jsonl",
    "positions.meta.json",
    "raw_diagnostic.json",
    "analysis.json",
    "completion.json",
    "preflight.json",
    "results.md",
    "rebin_sensitivity.json",
    "rebin_sensitivity.md",
)


def sha(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as file:
        for block in iter(lambda: file.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def sha_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def search_seed_for(game_seed: int) -> int:
    """Same disclosed seed for both arms; M-957 production used seed+957000."""
    return int(game_seed) + SEARCH_SEED_OFFSET


def nominal_work(support_count: int, trials: int) -> int:
    return int(support_count) * int(trials)


def equal_work_proven(prod_nominal, cand_nominal, prod_full, cand_full) -> bool:
    return (
        len(prod_nominal) > 0
        and prod_nominal == cand_nominal
        and prod_full == cand_full
    )


def mean_ci(values: list[float]) -> dict:
    n = len(values)
    mean = statistics.mean(values) if n else float("nan")
    if n < 2:
        return {
            "n_seed_clusters": n,
            "mean": mean,
            "lower_95": None,
            "upper_95": None,
            "interval": "two-sided_95_student_t",
        }
    from scipy import stats as scipy_stats

    se = scipy_stats.sem(values)
    q = scipy_stats.t.ppf(0.975, n - 1)
    return {
        "n_seed_clusters": n,
        "mean": mean,
        "lower_95": mean - q * se,
        "upper_95": mean + q * se,
        "interval": "two-sided_95_student_t",
    }


def wilson(successes: int, n: int) -> list[float]:
    """Two-sided 95% Wilson score interval (M948 convention)."""
    from scipy import stats as scipy_stats

    z = float(scipy_stats.norm.ppf(0.975))
    p = successes / n
    denominator = 1.0 + z * z / n
    center = (p + z * z / (2 * n)) / denominator
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denominator
    return [center - half, center + half]


def proportion_ci(successes: int, n: int) -> dict:
    lo, hi = wilson(successes, n)
    return {
        "n_seed_clusters": n,
        "successes": successes,
        "mean": successes / n if n else float("nan"),
        "lower_95": lo,
        "upper_95": hi,
        "interval": "two-sided_95_wilson",
        "method": "two-sided_95_wilson_score_interval_M948",
    }


def limitations_text(verify: dict) -> str:
    freeze_ok = bool(verify.get("engine_matches_m957_freeze")) and not verify.get(
        "engine_source_hash_mismatches"
    )
    freeze_clause = (
        "working-tree engine source hashes matched the M-957 freeze"
        if freeze_ok
        else "working-tree engine may differ from the M-957 freeze"
    )
    return (
        "n=20 ply-12 Greedy public states; native two-ply utilities are not match outcomes; "
        f"{freeze_clause}; small-cohort t intervals on continuous metrics; "
        "binary support-contains-union-best uses two-sided 95% Wilson interval (M948 convention); "
        "POST_HOC_DEVELOPMENT cannot authorize adoption."
    )


def geo_mean_ci(ratios: list[float]) -> dict:
    if any(r <= 0 or not math.isfinite(r) for r in ratios):
        return {
            "n_seed_clusters": len(ratios),
            "geometric_mean": None,
            "lower_95": None,
            "upper_95": None,
            "invalid": True,
            "interval": "two-sided_95_student_t_on_log",
        }
    logs = [math.log(r) for r in ratios]
    ci = mean_ci(logs)
    return {
        "n_seed_clusters": ci["n_seed_clusters"],
        "geometric_mean": math.exp(ci["mean"]),
        "lower_95": None if ci["lower_95"] is None else math.exp(ci["lower_95"]),
        "upper_95": None if ci["upper_95"] is None else math.exp(ci["upper_95"]),
        "interval": "two-sided_95_student_t_on_log",
    }


def argmax_stable(values: list[float]) -> int:
    best_i = 0
    best_v = values[0]
    for i, v in enumerate(values):
        if v > best_v:
            best_v = v
            best_i = i
    return best_i


def rank_descending(values: list[float], index: int) -> int:
    """1 = best. Ties share the best (lowest) rank among equals."""
    target = values[index]
    better = sum(1 for v in values if v > target)
    return better + 1


def half_means(world_values: list[float]) -> tuple[float, float]:
    a = world_values[:HALF]
    b = world_values[HALF:]
    return sum(a) / HALF, sum(b) / HALF


def crossfit_choose_score(per_cand_worlds: list[list[float]], indices: list[int]) -> dict:
    """Choose best among indices on one 24-world half; score on the other; reverse."""
    if not indices:
        raise ValueError("empty choose set")
    train_a = []
    train_b = []
    for i in indices:
        a, b = half_means(per_cand_worlds[i])
        train_a.append(a)
        train_b.append(b)
    pick_a = indices[argmax_stable(train_a)]
    pick_b = indices[argmax_stable(train_b)]
    _a, score_b_of_pick_a = half_means(per_cand_worlds[pick_a])
    score_a_of_pick_b, _b = half_means(per_cand_worlds[pick_b])
    return {
        "choose_first24_index": pick_a,
        "score_second24_utility": score_b_of_pick_a,
        "choose_second24_index": pick_b,
        "score_first24_utility": score_a_of_pick_b,
        "mean_holdout_utility": (score_b_of_pick_a + score_a_of_pick_b) / 2.0,
    }


def world_without_replacement_ok(world: list, pool: list) -> bool:
    remaining = list(pool)
    for tile in world:
        try:
            remaining.remove(tile)
        except ValueError:
            return False
    return True


def verify_worlds(worlds: list, unseen: dict, opponent_rack_size: int) -> dict:
    pool = [token for token, n in sorted(unseen.items()) for _ in range(int(n))]
    if len(worlds) != N_WORLDS:
        raise RuntimeError("world count != 48")
    for world in worlds:
        if len(world) != opponent_rack_size:
            raise RuntimeError("world rack size mismatch")
        if not world_without_replacement_ok(world, pool):
            raise RuntimeError("world not a without-replacement draw from unseen")
    tuples = [tuple(w) for w in worlds]
    return {
        "n_worlds": len(worlds),
        "unique_world_tuples": len(set(tuples)),
        "duplicate_world_tuples": len(tuples) - len(set(tuples)),
        "within_world_without_replacement": True,
        "from_public_unseen_only": True,
        "actual_hidden_racks_used": False,
    }


def move_key(move) -> tuple:
    return tuple(sorted((p.row, p.col, p.letter, bool(p.is_blank)) for p in move.placements))


def root_id(move) -> str:
    from scrabble_engine.tiles import LETTERS

    parts = []
    for p in move.placements:
        parts.append(
            f"({p.row}, {p.col}, {LETTERS.index(p.letter)}, {str(bool(p.is_blank)).lower()})"
        )
    return "[" + ", ".join(parts) + "]"


def restore(row: dict, lexicon):
    from scrabble_engine.board import Board
    from scrabble_engine.game import PublicView
    from scrabble_engine.tiles import Tile

    board = Board()
    for r, line in enumerate(row["board"]):
        for c, token in enumerate(line):
            if token is not None:
                blank = token.islower()
                board.grid[r][c] = Tile(token.upper(), is_blank=blank)
                board._placed_count += 1
    rack = tuple(
        Tile(token.upper() if token != "?" else "?", is_blank=token == "?" or token.islower())
        for token in row["rack"]
    )
    return PublicView(
        board=board,
        rack=rack,
        unseen=collections.Counter(row["unseen"]),
        opponent_rack_size=int(row["opponent_rack_size"]),
        bag_count=int(row["bag_count"]),
        scores=tuple(row["scores"]),
        player=int(row["player"]),
        lexicon=lexicon,
        endgame_mode=row["endgame_mode"],
        consecutive_zeros=int(row["consecutive_zeros"]),
    )


def sample_worlds(view, seed: int, count: int = N_WORLDS):
    pool = [token for token, n in sorted(view.unseen.items()) for _ in range(int(n))]
    worlds, rng_states = [], []
    for i in range(count):
        rng = random.Random(seed * 1000 + i * 2 + 1)
        worlds.append(rng.sample(pool, view.opponent_rack_size))
        rng_states.append(random.Random(seed * 1000 + i * 2 + 2).getstate())
    return worlds, rng_states


def verify_inputs() -> dict:
    freeze = json.loads(FREEZE.read_text(encoding="utf-8"))
    completion = json.loads(COMPLETION.read_text(encoding="utf-8"))
    meta = json.loads(POSITIONS_META.read_text(encoding="utf-8"))
    errors = []
    pos_h = sha(POSITIONS)
    meta_h = sha(POSITIONS_META)
    freeze_h = sha(FREEZE)
    raw_h = sha(RAW)
    proto_h = sha(PROTOCOL)
    if pos_h != freeze["positions_sha256"]:
        errors.append("positions.jsonl != source_freeze.positions_sha256")
    if pos_h != completion["positions_sha256"]:
        errors.append("positions.jsonl != completion.positions_sha256")
    if pos_h != meta["positions_sha256"]:
        errors.append("positions.jsonl != positions.meta.json positions_sha256")
    if meta_h != freeze.get("positions_meta_sha256"):
        errors.append("positions.meta.json != source_freeze.positions_meta_sha256")
    if freeze_h != completion["source_freeze_sha256"]:
        errors.append("source_freeze.json bytes != completion.source_freeze_sha256")
    if raw_h != completion["raw_diagnostic_sha256"]:
        errors.append("raw_diagnostic.json != completion.raw_diagnostic_sha256")
    if proto_h != freeze["protocol_sha256"] or proto_h != completion["protocol_sha256"]:
        errors.append("preregistration protocol hash mismatch")
    if meta.get("actual_hidden_racks_recorded") is not False:
        errors.append("positions meta must not record actual hidden racks")
    if list(meta.get("seeds", [])) != list(SEEDS):
        errors.append("position seed panel is not M-957 20298795-20298814")
    from scrabble_engine.lexicon import default_lexicon_path

    lex_h = sha(default_lexicon_path())
    if lex_h != freeze["lexicon_sha256"]:
        errors.append("live lexicon hash != freeze lexicon_sha256")
    engine_mismatch = {}
    for name, expected in freeze["source_sha256"].items():
        live = sha(ROOT / name)
        if live != expected:
            engine_mismatch[name] = {"freeze": expected, "live": live}
    return {
        "ok": not errors,
        "errors": errors,
        "positions_sha256": pos_h,
        "positions_meta_sha256": meta_h,
        "source_freeze_sha256": freeze_h,
        "raw_diagnostic_sha256": raw_h,
        "protocol_sha256": proto_h,
        "lexicon_sha256": lex_h,
        "completion_status": completion.get("status"),
        "seed_lifecycle": completion.get("seed_lifecycle"),
        "engine_source_hash_mismatches": engine_mismatch,
        "engine_matches_m957_freeze": not engine_mismatch,
        "script_sha256": sha(Path(__file__).resolve()),
    }


def make_agent(cfg: dict, seed: int):
    from scrabble_engine.agents import SearchAgent

    return SearchAgent(
        seed=int(seed),
        candidates=int(cfg["candidates"]),
        trials=int(cfg["trials"]),
        rollout_depth=int(cfg["rollout_depth"]),
        rollout_depth_ms_cap=float(cfg["rollout_depth_ms_cap"]),
        candidate_pool=str(cfg["candidate_pool"]),
        depth2_inner_eval="score",
        depth2_objective="spread",
        depth2_transition="legacy",
        search_depth2_allocator="uniform",
        decision_trace=True,
    )


def run_arm(view, all_plays, cfg: dict, game_seed: int) -> dict:
    from scrabble_engine.moves import notation

    seed = search_seed_for(game_seed)
    agent = make_agent(cfg, seed)
    t0 = time.perf_counter()
    selected = agent.choose(view)
    wall_ms = (time.perf_counter() - t0) * 1000.0
    stats = agent.last_stats
    diag = agent.last_decision_diagnostics or {}
    by_root = {root_id(move): move for move in all_plays}
    support_ids = [candidate["root_id"] for candidate in diag.get("candidates", [])]
    if not support_ids and getattr(stats, "depth2_candidate_root_ids", None):
        support_ids = [str(x) for x in stats.depth2_candidate_root_ids]
    if any(rid not in by_root for rid in support_ids):
        raise RuntimeError(f"seed {game_seed} {cfg['name']} support identity failed to map")
    support = [by_root[rid] for rid in support_ids]
    selected_id = root_id(selected)
    if selected_id not in by_root:
        raise RuntimeError(f"seed {game_seed} {cfg['name']} selected action not legal")
    if move_key(selected) not in {move_key(m) for m in support}:
        raise RuntimeError(f"seed {game_seed} {cfg['name']} selected action not in support")
    full = int(stats.depth2_trials_full)
    fallback = int(stats.depth2_trials_fallback_depth1)
    cap = bool(stats.depth2_cap_hit) or bool(diag.get("cap_hit"))
    support_n = len(support_ids)
    return {
        "config": cfg["name"],
        "candidates_param": int(cfg["candidates"]),
        "trials_param": int(cfg["trials"]),
        "search_seed": seed,
        "search_seed_formula": "game_seed + 957000 (M-957; same seed both arms; fresh agent)",
        "support_count": support_n,
        "support_root_ids": support_ids,
        "support_order": list(range(support_n)),
        "selected_root_id": selected_id,
        "selected_notation": notation(view.board, selected),
        "selected_index": support_ids.index(selected_id),
        "depth2_trials_full": full,
        "depth2_trials_fallback_depth1": fallback,
        "cap_hit": cap,
        "decision_wall_ms": float(stats.full_decision_wall_ms or 0.0) or wall_ms,
        "rollout_elapsed_ms": float(stats.rollout_elapsed_ms),
        "native_search_call_ms": float(stats.native_search_call_ms),
        "outer_choose_wall_ms": wall_ms,
        "nominal_work_support_times_trials": nominal_work(support_n, cfg["trials"]),
        "actual_completed_full_trials": full,
        "equal_work_vs_configured_candidates_times_trials": support_n * int(cfg["trials"])
        == int(cfg["candidates"]) * int(cfg["trials"])
        and full == int(cfg["candidates"]) * int(cfg["trials"]),
    }


def evaluate_union(view, union_moves, worlds, rng_states):
    import scrabble_native
    from scrabble_engine.native_bridge import _rack_counts, pack_board_cells
    from scrabble_engine.tiles import LETTERS

    root_keys = [
        [(p.row, p.col, LETTERS.index(p.letter), bool(p.is_blank)) for p in move.placements]
        for move in union_moves
    ]
    unseen = sorted((str(token), int(n)) for token, n in view.unseen.items() if n)
    values = scrabble_native.diagnostic_legacy_depth2_trial_values(
        pack_board_cells(view.board),
        _rack_counts(view.rack),
        unseen,
        worlds,
        root_keys,
        rng_states,
        True,
    )
    if len(values) != len(union_moves) or any(len(row) != N_WORLDS for row in values):
        raise RuntimeError("native batch shape failure")
    if any(not all(math.isfinite(float(v)) for v in row) for row in values):
        raise RuntimeError("non-finite native value")
    return [[float(v) for v in row] for row in values]


def arm_value_block(arm: dict, union_ids: list[str], means: list[float], per_cand: list[list[float]], union_best: int) -> dict:
    sel = union_ids.index(arm["selected_root_id"])
    support_idx = [union_ids.index(rid) for rid in arm["support_root_ids"]]
    cf_support = crossfit_choose_score(per_cand, support_idx)
    cf_selected = crossfit_choose_score(per_cand, [sel])
    return {
        "selected_48_mean": means[sel],
        "selected_union_rank": rank_descending(means, sel),
        "selected_crossfit_utility": cf_selected["mean_holdout_utility"],
        "selected_crossfit_detail": cf_selected,
        "support_crossfit_utility": cf_support["mean_holdout_utility"],
        "support_crossfit_detail": cf_support,
        "support_contains_union_48_best": union_best in support_idx,
        "selection_reuse_note": (
            "SearchAgent selected move on this arm's runtime support; "
            "48-world values are the shared union evaluator, not SearchAgent trial means."
        ),
    }


def verdict_from_summary(summary: dict) -> dict:
    reasons = []
    support_delta = summary["support_count_delta_candidate_minus_production"]
    if support_delta["mean"] < 0:
        miss_p = summary["union_best_in_production_support"]["mean"]
        miss_c = summary["union_best_in_candidate_support"]["mean"]
        if miss_c < miss_p:
            reasons.append("support_loss")
        elif support_delta["mean"] < 0:
            reasons.append("support_loss")
    work = summary["nominal_work_ratio_candidate_over_production"]
    full = summary["full_trials_ratio_candidate_over_production"]
    if work["geometric_mean"] is not None and work["geometric_mean"] > 1.0:
        reasons.append("extra_work")
    elif full["geometric_mean"] is not None and full["geometric_mean"] > 1.0:
        reasons.append("extra_work")
    if summary["candidate_cap_hits"] > 0 or summary["production_cap_hits"] > 0:
        reasons.append("cap_hits")
    if summary["candidate_fallback_positions"] > 0:
        reasons.append("cap_hits")
    hold = summary["selected_48_mean_delta_candidate_minus_production"]
    if hold["upper_95"] is not None and hold["upper_95"] < 0:
        reasons.append("weaker_holdout_value")
    cf = summary["support_crossfit_utility_delta_candidate_minus_production"]
    if cf["upper_95"] is not None and cf["upper_95"] < 0:
        reasons.append("weaker_holdout_value")
    plausible = not reasons
    return {
        "candidate_8x12_plausible_for_fresh_prospective_comparison": plausible,
        "fail_reasons": reasons,
        "equal_work": False if not summary["equal_work_proven"] else True,
        "note": (
            "POST_HOC_DEVELOPMENT exploratory only. Cannot authorize adoption or default change. "
            "Not equal-work unless measurements prove identical nominal and full-trial work."
        ),
    }


def summary_from_per_seed(per_seed: list[dict]) -> dict:
    nom_p = [r["production"]["nominal_work_support_times_trials"] for r in per_seed]
    nom_c = [r["candidate"]["nominal_work_support_times_trials"] for r in per_seed]
    full_p = [r["production"]["actual_completed_full_trials"] for r in per_seed]
    full_c = [r["candidate"]["actual_completed_full_trials"] for r in per_seed]
    work_ratios = [r["paired"]["nominal_work_ratio_candidate_over_production"] for r in per_seed]
    full_ratios = [r["paired"]["full_trials_ratio_candidate_over_production"] for r in per_seed]
    wall_ratios = [r["paired"]["wall_ratio_candidate_over_production"] for r in per_seed]
    prod_union = sum(1 for r in per_seed if r["production"]["support_contains_union_48_best"])
    cand_union = sum(1 for r in per_seed if r["candidate"]["support_contains_union_48_best"])
    n = len(per_seed)
    return {
        "n": n,
        "equal_work_proven": equal_work_proven(nom_p, nom_c, full_p, full_c),
        "equal_work_positions": sum(1 for r in per_seed if r["equal_work_this_position"]),
        "production_cap_hits": sum(1 for r in per_seed if r["production"]["cap_hit"]),
        "candidate_cap_hits": sum(1 for r in per_seed if r["candidate"]["cap_hit"]),
        "candidate_fallback_positions": sum(
            1 for r in per_seed if r["candidate"]["depth2_trials_fallback_depth1"] > 0
        ),
        "same_selected_move_count": sum(1 for r in per_seed if r["paired"]["same_selected_move"]),
        "support_count_delta_candidate_minus_production": mean_ci(
            [r["paired"]["support_count_delta"] for r in per_seed]
        ),
        "nominal_work_ratio_candidate_over_production": geo_mean_ci(work_ratios),
        "full_trials_ratio_candidate_over_production": geo_mean_ci(full_ratios),
        "wall_ratio_candidate_over_production": geo_mean_ci(wall_ratios),
        "selected_48_mean_delta_candidate_minus_production": mean_ci(
            [r["paired"]["selected_48_mean_delta"] for r in per_seed]
        ),
        "selected_rank_delta_candidate_minus_production": mean_ci(
            [float(r["paired"]["selected_rank_delta"]) for r in per_seed]
        ),
        "support_crossfit_utility_delta_candidate_minus_production": mean_ci(
            [r["paired"]["support_crossfit_utility_delta"] for r in per_seed]
        ),
        "selected_crossfit_utility_delta_candidate_minus_production": mean_ci(
            [r["paired"]["selected_crossfit_utility_delta"] for r in per_seed]
        ),
        "union_best_in_production_support": proportion_ci(prod_union, n),
        "union_best_in_candidate_support": proportion_ci(cand_union, n),
        "arithmetic_mean_nominal_work_ratio": statistics.mean(work_ratios),
        "arithmetic_mean_full_trials_ratio": statistics.mean(full_ratios),
        "arithmetic_mean_wall_ratio": statistics.mean(wall_ratios),
    }


def _ci_values_match(old: object, new: object) -> bool:
    if isinstance(old, dict) and isinstance(new, dict):
        skip = {"interval", "method", "successes"}
        keys = (set(old) | set(new)) - skip
        return all(
            _ci_values_match(old.get(k), new.get(k))
            for k in keys
        )
    if isinstance(old, float) and isinstance(new, float):
        return math.isclose(old, new, rel_tol=0, abs_tol=1e-15)
    return old == new


def rewrite_summary_from_existing() -> None:
    """Recompute proportion CIs from frozen per-seed rows. No SearchAgent, games, or seeds."""
    result = json.loads(OUT_JSON.read_text(encoding="utf-8"))
    old_summary = result["summary"]
    new_summary = summary_from_per_seed(result["per_seed"])
    wilson_keys = {"union_best_in_production_support", "union_best_in_candidate_support"}
    for key, old_val in old_summary.items():
        new_val = new_summary[key]
        if key in wilson_keys:
            if old_val["mean"] != new_val["mean"]:
                raise RuntimeError(f"point estimate changed for {key}")
            if old_val["n_seed_clusters"] != new_val["n_seed_clusters"]:
                raise RuntimeError(f"n changed for {key}")
            continue
        if not _ci_values_match(old_val, new_val):
            raise RuntimeError(f"summary drift on {key}: {old_val!r} vs {new_val!r}")
    verify = result["input_verification"]
    hash_paths = {
        "positions_sha256": POSITIONS,
        "positions_meta_sha256": POSITIONS_META,
        "source_freeze_sha256": FREEZE,
        "raw_diagnostic_sha256": RAW,
        "protocol_sha256": PROTOCOL,
    }
    for field, path in hash_paths.items():
        live = sha(path)
        recorded = verify[field]
        if live != recorded:
            raise RuntimeError(f"{path.name} hash {live} != recorded {recorded}")
    result["summary"] = new_summary
    result["verdict"] = verdict_from_summary(new_summary)
    result["limitations"] = limitations_text(verify)
    result["proportion_interval_method"] = (
        "two-sided_95_wilson (M948 convention) for binary "
        "support_contains_union_48_best summaries only; other intervals remain Student-t"
    )
    result["script_sha256"] = sha(Path(__file__).resolve())
    if result["verdict"]["candidate_8x12_plausible_for_fresh_prospective_comparison"]:
        raise RuntimeError("rewrite must preserve no-adoption / not-plausible verdict")
    OUT_JSON.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    write_markdown(result, OUT_MD)
    print(json.dumps({
        "status": LABEL,
        "rewrite": True,
        "new_games": False,
        "wrote": [str(OUT_JSON), str(OUT_MD)],
        "script_sha256": result["script_sha256"],
        "json_sha256": sha(OUT_JSON),
        "md_sha256": sha(OUT_MD),
        "union_best_in_production_support": new_summary["union_best_in_production_support"],
        "union_best_in_candidate_support": new_summary["union_best_in_candidate_support"],
        "verdict": result["verdict"],
        "engine_matches_m957_freeze": verify["engine_matches_m957_freeze"],
        "engine_source_hash_mismatches": verify["engine_source_hash_mismatches"],
    }, indent=2, sort_keys=True))


def analyze_positions(verify: dict) -> dict:
    import scrabble_native
    from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
    from scrabble_engine.moves import generate_plays
    from scrabble_engine.native_bridge import _ensure_trie

    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    pos_rows = [json.loads(line) for line in POSITIONS.read_text(encoding="utf-8").splitlines() if line]
    if len(pos_rows) != 20 or [int(r["seed"]) for r in pos_rows] != list(SEEDS):
        raise RuntimeError("position panel mismatch")
    module = getattr(scrabble_native, "scrabble_native", scrabble_native)
    extension = Path(module.__file__).resolve()
    per_seed = []
    started = time.perf_counter()
    for row in pos_rows:
        if "hidden_rack" in row or "opponent_rack" in row or "actual_hidden" in row:
            raise RuntimeError(f"seed {row['seed']} contains hidden-rack fields")
        view = restore(row, lexicon)
        _ensure_trie(view.lexicon)
        all_plays = generate_plays(view.board, view.rack, view.lexicon)
        if not all_plays:
            raise RuntimeError(f"seed {row['seed']} has no legal root moves")
        prod = run_arm(view, all_plays, PRODUCTION, int(row["seed"]))
        cand = run_arm(view, all_plays, CANDIDATE, int(row["seed"]))
        union_ids = list(prod["support_root_ids"])
        for rid in cand["support_root_ids"]:
            if rid not in union_ids:
                union_ids.append(rid)
        by_root = {root_id(move): move for move in all_plays}
        union_moves = [by_root[rid] for rid in union_ids]
        worlds, rng_states = sample_worlds(view, int(row["seed"]))
        world_info = verify_worlds(worlds, row["unseen"], int(row["opponent_rack_size"]))
        values = evaluate_union(view, union_moves, worlds, rng_states)
        means = [sum(v) / N_WORLDS for v in values]
        union_best = argmax_stable(means)
        prod_val = arm_value_block(prod, union_ids, means, values, union_best)
        cand_val = arm_value_block(cand, union_ids, means, values, union_best)
        nom_p = prod["nominal_work_support_times_trials"]
        nom_c = cand["nominal_work_support_times_trials"]
        full_p = prod["actual_completed_full_trials"]
        full_c = cand["actual_completed_full_trials"]
        wall_p = prod["decision_wall_ms"]
        wall_c = cand["decision_wall_ms"]
        record = {
            "seed": int(row["seed"]),
            "search_seed_both_arms": search_seed_for(int(row["seed"])),
            "legal_root_count": len(all_plays),
            "production": {**prod, **prod_val},
            "candidate": {**cand, **cand_val},
            "union_support_count": len(union_ids),
            "union_root_ids": union_ids,
            "union_48_best_root_id": union_ids[union_best],
            "union_48_best_mean": means[union_best],
            "worlds": world_info,
            "paired": {
                "nominal_work_ratio_candidate_over_production": (nom_c / nom_p) if nom_p else None,
                "full_trials_ratio_candidate_over_production": (full_c / full_p) if full_p else None,
                "wall_ratio_candidate_over_production": (wall_c / wall_p) if wall_p else None,
                "support_count_delta": cand["support_count"] - prod["support_count"],
                "selected_48_mean_delta": cand_val["selected_48_mean"] - prod_val["selected_48_mean"],
                "selected_rank_delta": cand_val["selected_union_rank"] - prod_val["selected_union_rank"],
                "support_crossfit_utility_delta": (
                    cand_val["support_crossfit_utility"] - prod_val["support_crossfit_utility"]
                ),
                "selected_crossfit_utility_delta": (
                    cand_val["selected_crossfit_utility"] - prod_val["selected_crossfit_utility"]
                ),
                "same_selected_move": prod["selected_root_id"] == cand["selected_root_id"],
            },
            "equal_work_this_position": nom_p == nom_c and full_p == full_c,
        }
        per_seed.append(record)
        print(json.dumps({
            "seed": record["seed"],
            "prod_support": prod["support_count"],
            "cand_support": cand["support_count"],
            "prod_full": full_p,
            "cand_full": full_c,
            "prod_wall_ms": wall_p,
            "cand_wall_ms": wall_c,
            "cap": [prod["cap_hit"], cand["cap_hit"]],
        }, sort_keys=True))
    summary = summary_from_per_seed(per_seed)
    decision = verdict_from_summary(summary)
    return {
        "experiment_id": "M-957",
        "analysis": ANALYSIS,
        "status": LABEL,
        "label": LABEL,
        "authoritative": False,
        "independent_confirmation": False,
        "promotion_authorized": False,
        "adoption_authorized": False,
        "default_change_authorized": False,
        "keep_revert_court": False,
        "new_games": False,
        "new_seed_reservation": False,
        "official_benchmark": False,
        "overwrote_m957_files": False,
        "protected_m957_files": list(PROTECTED_M957),
        "search_seed_policy": (
            "Both arms use search_seed = game_seed + 957000, matching M-957 production. "
            "A new SearchAgent is constructed per arm so RNG state does not leak. "
            "This pairs configuration, not independent sampling noise."
        ),
        "value_evaluation_reuse": (
            "SearchAgent selection uses each arm's own runtime trials on that arm's support. "
            "Holdout utilities reuse one shared 48-world native diagnostic on the union of "
            "both supports. SearchAgent trial values are not the 48-world matrix."
        ),
        "limitations": limitations_text(verify),
        "proportion_interval_method": (
            "two-sided_95_wilson (M948 convention) for binary "
            "support_contains_union_48_best summaries only; other intervals remain Student-t"
        ),
        "native_api": "diagnostic_legacy_depth2_trial_values",
        "native_call_semantics": "M948/M-957 pack_board_cells/_rack_counts/unseen/worlds/root_keys/rng_states/True",
        "crossfit_definition": (
            "Deterministic halves worlds[0:24] and worlds[24:48]. Among an arm's actual support "
            "(or the singleton selected move), choose the highest half-mean (lowest union index "
            "on ties) and score that choice on the complementary half; average the two directions."
        ),
        "input_verification": verify,
        "extension_path": str(extension),
        "extension_sha256": sha(extension),
        "script_sha256": sha(Path(__file__).resolve()),
        "platform": platform.platform(),
        "python": sys.version,
        "elapsed_seconds": time.perf_counter() - started,
        "summary": summary,
        "verdict": decision,
        "per_seed": per_seed,
    }


def write_markdown(result: dict, path: Path) -> None:
    s = result["summary"]
    v = result["verdict"]
    plausible = v["candidate_8x12_plausible_for_fresh_prospective_comparison"]

    def fmt_ci(obj, keys=("mean", "lower_95", "upper_95")):
        if obj.get("geometric_mean") is not None:
            return (
                f"{obj['geometric_mean']:.6g} "
                f"(95% t CI [{obj['lower_95']:.6g}, {obj['upper_95']:.6g}])"
            )
        lo, hi = obj.get("lower_95"), obj.get("upper_95")
        if lo is None:
            return f"{obj['mean']:.6g}"
        if obj.get("interval") == "two-sided_95_wilson":
            return f"{obj['mean']:.6g} (Wilson 95% CI [{lo:.6g}, {hi:.6g}])"
        return f"{obj['mean']:.6g} (95% t CI [{lo:.6g}, {hi:.6g}])"

    lines = [
        "# M-957 POST_HOC_DEVELOPMENT budget reshape (12×8 vs 8×12)",
        "",
        "**POST_HOC_DEVELOPMENT. Exploratory tuning data only. Not confirmation.**",
        "Does **not** authorize adoption, default change, keep/revert, or promotion.",
        "Does **not** overwrite preregistered M-957 artifacts.",
        "",
        "## Verdict",
        "",
        f"- 8×12 plausible for a **fresh** prospective comparison: **{plausible}**.",
        f"- Fail reasons: **{v['fail_reasons'] or 'none'}**.",
        f"- Equal-work proven: **{v['equal_work']}**.",
        "",
        "## Input hashes (verified before collection)",
        "",
        f"- positions.jsonl `{result['input_verification']['positions_sha256']}`",
        f"- positions.meta.json `{result['input_verification']['positions_meta_sha256']}`",
        f"- source_freeze.json `{result['input_verification']['source_freeze_sha256']}`",
        f"- raw_diagnostic.json `{result['input_verification']['raw_diagnostic_sha256']}`",
        f"- protocol `{result['input_verification']['protocol_sha256']}`",
        f"- lexicon `{result['input_verification']['lexicon_sha256']}`",
        f"- this script `{result['script_sha256']}`",
        f"- extension `{result['extension_sha256']}`",
        f"- M-957 engine freeze match: **{result['input_verification']['engine_matches_m957_freeze']}**",
        f"- engine mismatches: `{json.dumps(result['input_verification']['engine_source_hash_mismatches'], sort_keys=True)}`",
        "",
        "## SearchAgent seeds",
        "",
        result["search_seed_policy"],
        "Per-state seeds are `game_seed + 957000` for **both** arms.",
        "",
        "## Work and wall (candidate / production)",
        "",
        f"- Nominal work (`support_count × trials`) geometric ratio: **{fmt_ci(s['nominal_work_ratio_candidate_over_production'])}**.",
        f"- Actual completed full trials geometric ratio: **{fmt_ci(s['full_trials_ratio_candidate_over_production'])}**.",
        f"- Decision wall geometric ratio: **{fmt_ci(s['wall_ratio_candidate_over_production'])}**.",
        f"- Arithmetic mean ratios (nominal/full/wall): "
        f"{s['arithmetic_mean_nominal_work_ratio']:.6g} / "
        f"{s['arithmetic_mean_full_trials_ratio']:.6g} / "
        f"{s['arithmetic_mean_wall_ratio']:.6g}.",
        f"- Equal-work positions: **{s['equal_work_positions']}/20**. Proven overall: **{s['equal_work_proven']}**.",
        f"- Cap hits production/candidate: **{s['production_cap_hits']}/{s['candidate_cap_hits']}**. "
        f"Candidate fallback positions: **{s['candidate_fallback_positions']}**.",
        "",
        "## Holdout value on shared 48 worlds (union evaluator)",
        "",
        f"- Selected-move 48-world mean delta (8×12 − 12×8): **{fmt_ci(s['selected_48_mean_delta_candidate_minus_production'])}**.",
        f"- Selected-move union rank delta (8×12 − 12×8; lower is better): **{fmt_ci(s['selected_rank_delta_candidate_minus_production'])}**.",
        f"- Selected-move 24/24 cross-fit utility delta: **{fmt_ci(s['selected_crossfit_utility_delta_candidate_minus_production'])}**.",
        f"- Support 24/24 cross-fit utility delta: **{fmt_ci(s['support_crossfit_utility_delta_candidate_minus_production'])}**.",
        f"- Fraction of positions whose production support contains the union 48-world best: **{fmt_ci(s['union_best_in_production_support'])}**.",
        f"- Fraction whose 8×12 support contains the union 48-world best: **{fmt_ci(s['union_best_in_candidate_support'])}**.",
        f"- Support-count delta (8×12 − 12×8): **{fmt_ci(s['support_count_delta_candidate_minus_production'])}**.",
        f"- Same selected move: **{s['same_selected_move_count']}/20**.",
        "",
        "## Selection vs value-evaluation reuse",
        "",
        result["value_evaluation_reuse"],
        "",
        result["crossfit_definition"],
        "",
        "## Limitations",
        "",
        result["limitations"],
        "",
        "## Per-seed work/wall ratios",
        "",
        "| seed | search_seed | K12 | K8 | nom_p | nom_c | full_p | full_c | wall_p_ms | wall_c_ms | work_ratio | wall_ratio | cap_p | cap_c |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for r in result["per_seed"]:
        p, c, paired = r["production"], r["candidate"], r["paired"]
        lines.append(
            f"| {r['seed']} | {r['search_seed_both_arms']} | {p['support_count']} | {c['support_count']} | "
            f"{p['nominal_work_support_times_trials']} | {c['nominal_work_support_times_trials']} | "
            f"{p['actual_completed_full_trials']} | {c['actual_completed_full_trials']} | "
            f"{p['decision_wall_ms']:.1f} | {c['decision_wall_ms']:.1f} | "
            f"{paired['nominal_work_ratio_candidate_over_production']:.6g} | "
            f"{paired['wall_ratio_candidate_over_production']:.6g} | "
            f"{p['cap_hit']} | {c['cap_hit']} |"
        )
    lines += ["", "## Per-seed selected-move holdout", "",
              "| seed | prod_move | cand_move | prod_48 | cand_48 | prod_rank | cand_rank | union_best_in_p | union_best_in_c |",
              "| --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    for r in result["per_seed"]:
        p, c = r["production"], r["candidate"]
        lines.append(
            f"| {r['seed']} | {p['selected_notation']} | {c['selected_notation']} | "
            f"{p['selected_48_mean']:.4f} | {c['selected_48_mean']:.4f} | "
            f"{p['selected_union_rank']} | {c['selected_union_rank']} | "
            f"{p['support_contains_union_48_best']} | {c['support_contains_union_48_best']} |"
        )
    lines.append("")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def smoke() -> None:
    import scrabble_native
    from collections import Counter
    from scrabble_engine.board import Board
    from scrabble_engine.game import ENDGAME_DOUBLE, PublicView
    from scrabble_engine.lexicon import Lexicon
    from scrabble_engine.moves import generate_plays
    from scrabble_engine.native_bridge import _ensure_trie, _rack_counts, pack_board_cells
    from scrabble_engine.tiles import LETTERS, Tile

    lexicon = Lexicon(["AT", "TA", "ATE", "ETA", "RAT", "TAR", "ART", "AR", "ER", "RE"])
    rack = tuple(Tile(t) for t in "ATE")
    opponent = list("RAT")
    view = PublicView(
        board=Board(),
        rack=rack,
        unseen=Counter(opponent + list("ER")),
        opponent_rack_size=3,
        bag_count=2,
        scores=(0, 0),
        player=0,
        lexicon=lexicon,
        endgame_mode=ENDGAME_DOUBLE,
        consecutive_zeros=0,
    )
    plays = generate_plays(view.board, view.rack, lexicon)
    if not plays:
        raise RuntimeError("smoke: no plays")
    _ensure_trie(lexicon)
    support = plays[: min(3, len(plays))]
    worlds, rng_states = sample_worlds(view, seed=77, count=8)
    pool = [token for token, n in sorted(view.unseen.items()) for _ in range(int(n))]
    for world in worlds:
        if not world_without_replacement_ok(world, pool):
            raise RuntimeError("smoke: replacement")
    root_keys = [
        [(p.row, p.col, LETTERS.index(p.letter), bool(p.is_blank)) for p in move.placements]
        for move in support
    ]
    unseen = sorted((str(token), int(n)) for token, n in view.unseen.items() if n)
    values = scrabble_native.diagnostic_legacy_depth2_trial_values(
        pack_board_cells(view.board),
        _rack_counts(view.rack),
        unseen,
        worlds,
        root_keys,
        rng_states,
        True,
    )
    if len(values) != len(support) or any(len(row) != 8 for row in values):
        raise RuntimeError("smoke: native shape")
    if any(not math.isfinite(float(v)) for row in values for v in row):
        raise RuntimeError("smoke: non-finite")
    print(json.dumps({"smoke": "PASS", "support": len(support), "worlds": 8, "label": LABEL}))


def self_test() -> None:
    assert search_seed_for(20298795) == 20298795 + 957000
    assert search_seed_for(20298795) == search_seed_for(20298795)
    assert nominal_work(17, 8) == 136
    assert nominal_work(12, 12) == 144
    assert equal_work_proven([136], [136], [96], [96])
    assert not equal_work_proven([136], [144], [96], [96])
    assert not equal_work_proven([96], [96], [90], [96])
    pool = ["A", "A", "B", "C"]
    assert world_without_replacement_ok(["A", "B"], pool)
    assert not world_without_replacement_ok(["A", "A", "A"], pool)
    means = [1.0, 3.0, 3.0, 2.0]
    assert argmax_stable(means) == 1
    assert rank_descending(means, 1) == 1
    assert rank_descending(means, 2) == 1
    assert rank_descending(means, 3) == 3
    per = [[10.0] * 24 + [0.0] * 24, [0.0] * 24 + [10.0] * 24]
    cf = crossfit_choose_score(per, [0, 1])
    assert cf["choose_first24_index"] == 0
    assert cf["choose_second24_index"] == 1
    assert cf["mean_holdout_utility"] == 0.0
    cf_sel = crossfit_choose_score(per, [0])
    assert cf_sel["mean_holdout_utility"] == 5.0
    summary = {
        "equal_work_proven": False,
        "support_count_delta_candidate_minus_production": {"mean": -4.0},
        "union_best_in_production_support": {"mean": 1.0},
        "union_best_in_candidate_support": {"mean": 0.5},
        "nominal_work_ratio_candidate_over_production": {"geometric_mean": 1.2, "lower_95": 1.05, "upper_95": 1.4},
        "full_trials_ratio_candidate_over_production": {"geometric_mean": 1.1, "lower_95": 1.0, "upper_95": 1.2},
        "candidate_cap_hits": 1,
        "production_cap_hits": 0,
        "candidate_fallback_positions": 1,
        "selected_48_mean_delta_candidate_minus_production": {"mean": -2.0, "lower_95": -3.0, "upper_95": -1.0},
        "support_crossfit_utility_delta_candidate_minus_production": {"mean": -1.0, "lower_95": -2.0, "upper_95": -0.1},
    }
    v = verdict_from_summary(summary)
    assert v["candidate_8x12_plausible_for_fresh_prospective_comparison"] is False
    assert "support_loss" in v["fail_reasons"]
    assert "extra_work" in v["fail_reasons"]
    assert "cap_hits" in v["fail_reasons"]
    assert "weaker_holdout_value" in v["fail_reasons"]
    ok = {
        "equal_work_proven": False,
        "support_count_delta_candidate_minus_production": {"mean": 0.0},
        "union_best_in_production_support": {"mean": 1.0},
        "union_best_in_candidate_support": {"mean": 1.0},
        "nominal_work_ratio_candidate_over_production": {"geometric_mean": 0.95, "lower_95": 0.9, "upper_95": 1.0},
        "full_trials_ratio_candidate_over_production": {"geometric_mean": 0.95, "lower_95": 0.9, "upper_95": 1.0},
        "candidate_cap_hits": 0,
        "production_cap_hits": 0,
        "candidate_fallback_positions": 0,
        "selected_48_mean_delta_candidate_minus_production": {"mean": 0.2, "lower_95": -0.5, "upper_95": 0.9},
        "support_crossfit_utility_delta_candidate_minus_production": {"mean": 0.1, "lower_95": -0.4, "upper_95": 0.6},
    }
    v2 = verdict_from_summary(ok)
    assert v2["candidate_8x12_plausible_for_fresh_prospective_comparison"] is True
    assert v2["equal_work"] is False
    ci = mean_ci([1.0, 2.0, 3.0])
    assert ci["n_seed_clusters"] == 3 and ci["mean"] == 2.0
    geo = geo_mean_ci([1.0, 1.0, 1.0])
    assert abs(geo["geometric_mean"] - 1.0) < 1e-12
    w19 = proportion_ci(19, 20)
    assert w19["mean"] == 0.95
    assert w19["interval"] == "two-sided_95_wilson"
    assert 0.0 <= w19["lower_95"] < 0.95 < w19["upper_95"] <= 1.0
    w20 = proportion_ci(20, 20)
    assert w20["mean"] == 1.0
    assert 0.0 <= w20["lower_95"] < 1.0
    assert w20["upper_95"] <= 1.0
    freeze_lim = limitations_text(
        {"engine_matches_m957_freeze": True, "engine_source_hash_mismatches": {}}
    )
    assert "may differ from the M-957 freeze" not in freeze_lim
    assert "matched the M-957 freeze" in freeze_lim
    smoke()
    print(json.dumps({"self_test": "PASS", "label": LABEL, "script_sha256": sha(Path(__file__).resolve())}))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--verify-inputs", action="store_true")
    parser.add_argument("--rewrite-summary", action="store_true")
    parser.add_argument("--run", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return
    if args.rewrite_summary:
        rewrite_summary_from_existing()
        return
    verify = verify_inputs()
    print(json.dumps({"verify": {k: v for k, v in verify.items() if k != "engine_source_hash_mismatches"}, "engine_mismatches": verify["engine_source_hash_mismatches"]}, indent=2, sort_keys=True))
    if args.verify_inputs and not args.run:
        if not verify["ok"]:
            raise SystemExit(2)
        return
    if not args.run:
        parser.error("pass --self-test, --verify-inputs, --rewrite-summary, or --run")
    if not verify["ok"]:
        raise SystemExit("M-957 input hash verification failed: " + "; ".join(verify["errors"]))
    print(json.dumps({
        "label": LABEL,
        "script_sha256_frozen_before_run": verify["script_sha256"],
        "protocol_sha256": verify["protocol_sha256"],
        "engine_matches_m957_freeze": verify["engine_matches_m957_freeze"],
    }, sort_keys=True))
    result = analyze_positions(verify)
    if result["script_sha256"] != verify["script_sha256"]:
        raise RuntimeError("script hash changed during run")
    OUT_JSON.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    write_markdown(result, OUT_MD)
    print(json.dumps({
        "status": LABEL,
        "wrote": [str(OUT_JSON), str(OUT_MD)],
        "overwrote_m957_files": False,
        "script_sha256": result["script_sha256"],
        "verdict": result["verdict"],
        "summary_work": result["summary"]["nominal_work_ratio_candidate_over_production"],
        "summary_wall": result["summary"]["wall_ratio_candidate_over_production"],
        "summary_value": result["summary"]["selected_48_mean_delta_candidate_minus_production"],
        "elapsed_seconds": result["elapsed_seconds"],
    }, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
