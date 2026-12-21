"""M-1015 phase-1: depth-2 stage timing profile for hotspot selection only."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import statistics
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

PACKAGE = Path(__file__).resolve().parents[1]
REPO = PACKAGE.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
PREREG = EXP / "M-1015_depth2_stage_hotspot_performance_preregistration.md"
JSON_OUT = EXP / "M-1015_profile.json"
MD_OUT = EXP / "M-1015_profile.md"
LEXICON_PATH = PACKAGE / "lexicons" / "nwl23.txt"

EXPERIMENT_ID = "M-1015"
PROFILE_SEEDS = tuple(101510007 + 10 * i for i in range(6))
SEARCH_RNG_XOR = 0x1015A000
GREEDY_PLIES = 4
MIN_BAG_AT_DECISION = 7

STAGE_FIELDS: dict[str, list[str]] = {
    "root_movegen": ["diagnostic_movegen_ms"],
    "ranking": ["diagnostic_ranking_ms"],
    "trial_setup": ["diagnostic_trial_setup_ms"],
    "trial_body": ["diagnostic_trial_body_ms"],
    "reply_generation": ["diagnostic_reply_generation_ms"],
    "our_response": ["diagnostic_our_response_ms"],
    "refill_draw": ["diagnostic_refill_draw_ms"],
    "cross_mask": ["diagnostic_cross_mask_ms"],
}

HYPOTHESIS_MAP = {
    "cross_mask": "reuse_cross_mask_buffer",
    "trial_body": "reuse_cross_mask_buffer",
    "inner_movegen": "incremental_cross_masks",
}


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def native_pyd_path() -> Path | None:
    site = PACKAGE / ".venv" / "Lib" / "site-packages" / "scrabble_native"
    matches = sorted(site.glob("scrabble_native*.pyd")) if site.is_dir() else []
    return matches[0] if matches else None


def git_head_and_dirty() -> tuple[str, bool]:
    head = subprocess.check_output(
        ["git", "rev-parse", "HEAD"], cwd=str(REPO), text=True
    ).strip()
    dirty = bool(
        subprocess.check_output(
            ["git", "status", "--porcelain"], cwd=str(REPO), text=True
        ).strip()
    )
    return head, dirty


def fixture_game(lexicon, seed: int):
    from scrabble_engine.agents import GreedyAgent
    from scrabble_engine.game import Game

    game = Game.new(lexicon, seed=seed)
    greedy = GreedyAgent()
    for _ in range(GREEDY_PLIES):
        game.apply(greedy.choose(game.public_view()))
    return game


def _court_kwargs() -> dict[str, Any]:
    return {
        "candidates": 12,
        "trials": 64,
        "rollout_depth": 2,
        "rollout_depth_ms_cap": 3_600_000.0,
        "exact_endgame": True,
        "exact_endgame_tile_threshold": 6,
        "candidate_pool": "equity_score_union",
        "depth2_inner_eval": "score",
        "depth2_objective": "spread",
        "reply_eval": "max_score",
        "rollout_utility": "legacy",
        "depth2_transition": "legacy",
        "reject_score_sacrifice_override": True,
        "search_depth2_allocator": "uniform",
    }


def stage_ms(stats, key: str) -> float:
    total = 0.0
    for field in STAGE_FIELDS[key]:
        total += float(getattr(stats, field, 0.0) or 0.0)
    return total


def run_profile_decision(game, *, search_seed: int) -> dict[str, Any]:
    from scrabble_engine.agents import SearchAgent

    os.environ["SCRABBLE_ENGINE"] = "rust"
    agent = SearchAgent(seed=search_seed, **_court_kwargs())
    agent.diagnostic_depth2_stage_timing = True
    view = game.public_view(game.turn)
    wall_start = time.perf_counter()
    agent.choose(view)
    wall_ms = (time.perf_counter() - wall_start) * 1000.0
    stats = agent.last_stats
    if stats is None:
        raise RuntimeError("missing SearchStats")

    wall_attr = float(getattr(stats, "full_decision_wall_ms", 0.0) or 0.0)
    if wall_attr <= 0:
        wall_attr = wall_ms

    buckets = {key: stage_ms(stats, key) for key in STAGE_FIELDS}
    buckets["inner_movegen"] = buckets["reply_generation"] + buckets["our_response"]
    shares = {
        key: (ms / wall_attr if wall_attr > 0 else 0.0) for key, ms in buckets.items()
    }
    return {
        "wall_ms": wall_attr,
        "buckets_ms": buckets,
        "bucket_shares": shares,
        "simulations": int(stats.simulations),
        "depth2_trials_full": int(getattr(stats, "depth2_trials_full", 0)),
        "depth2_cap_hit": bool(getattr(stats, "depth2_cap_hit", False)),
    }


def select_hotspot(rows: list[dict[str, Any]]) -> tuple[str, dict[str, float]]:
    keys = list(STAGE_FIELDS.keys()) + ["inner_movegen"]
    medians: dict[str, float] = {}
    for key in keys:
        medians[key] = statistics.median(r["bucket_shares"][key] for r in rows)
    hotspot = max(medians, key=medians.get)
    return hotspot, medians


def validate_only() -> dict[str, Any]:
    errors: list[str] = []
    if native_pyd_path() is None:
        errors.append("native pyd missing; run maturin develop --release")
    if not LEXICON_PATH.is_file():
        errors.append(f"missing lexicon: {LEXICON_PATH}")
    if not PREREG.is_file():
        errors.append(f"missing prereg: {PREREG}")
    head, dirty = git_head_and_dirty()
    return {
        "experiment_id": EXPERIMENT_ID,
        "phase": "profile_selection",
        "validate_only": True,
        "integrity_ready": not errors,
        "errors": errors,
        "git_head": head,
        "git_dirty": dirty,
        "profile_seeds": list(PROFILE_SEEDS),
        "prereg_sha256": sha256_file(PREREG) if PREREG.is_file() else None,
    }


def execute() -> dict[str, Any]:
    from scrabble_engine.lexicon import get_cached_lexicon

    lex = get_cached_lexicon(str(LEXICON_PATH.resolve()))
    positions: list[dict[str, Any]] = []
    for fixture_seed in PROFILE_SEEDS:
        game = fixture_game(lex, fixture_seed)
        if len(game.bag) < MIN_BAG_AT_DECISION:
            raise SystemExit(f"bag too small at fixture {fixture_seed}")
        search_seed = fixture_seed ^ SEARCH_RNG_XOR
        obs = run_profile_decision(game, search_seed=search_seed)
        positions.append({"fixture_seed": fixture_seed, "search_seed": search_seed, **obs})

    hotspot, median_shares = select_hotspot(positions)
    hypothesis = HYPOTHESIS_MAP.get(hotspot)
    if hypothesis is None:
        selected = "NO_CANDIDATE"
        treatment_kwargs: dict[str, Any] = {}
    elif hypothesis == "reuse_cross_mask_buffer":
        selected = "reuse_cross_mask_buffer"
        treatment_kwargs = {"search_depth2_reuse_cross_mask_buffer": True}
    else:
        selected = "incremental_cross_masks"
        treatment_kwargs = {"incremental_cross_masks": True}

    head, dirty = git_head_and_dirty()
    summary = {
        "experiment_id": EXPERIMENT_ID,
        "phase": "profile_selection",
        "disclaimer": "Hotspot identification only; no behavior or strength inference.",
        "hotspot_bucket": hotspot,
        "median_bucket_shares": median_shares,
        "selected_hypothesis": selected,
        "treatment_kwargs": treatment_kwargs,
        "profile_positions": positions,
        "git_head": head,
        "git_dirty": dirty,
        "platform": platform.platform(),
        "native_pyd_sha256": sha256_file(native_pyd_path()) if native_pyd_path() else None,
        "prereg_sha256": sha256_file(PREREG),
    }
    JSON_OUT.parent.mkdir(parents=True, exist_ok=True)
    JSON_OUT.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    md = [
        f"# {EXPERIMENT_ID} — stage profile (selection only)",
        "",
        f"**Hotspot bucket:** `{hotspot}`",
        f"**Selected hypothesis:** `{selected}`",
        "",
        "## Median bucket shares",
        "",
    ]
    for key, val in sorted(median_shares.items(), key=lambda kv: -kv[1]):
        md.append(f"- `{key}`: {val:.4f}")
    md.append("")
    MD_OUT.write_text("\n".join(md) + "\n", encoding="utf-8")
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--validate-only", action="store_true")
    parser.add_argument("--execute", action="store_true")
    args = parser.parse_args()
    if args.validate_only:
        print(json.dumps(validate_only(), indent=2))
        return
    if args.execute:
        print(json.dumps(execute(), indent=2))
        return
    parser.error("specify --validate-only or --execute")


if __name__ == "__main__":
    if str(PACKAGE) not in sys.path:
        sys.path.insert(0, str(PACKAGE))
    main()