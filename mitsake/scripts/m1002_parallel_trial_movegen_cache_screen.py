"""M-1002 parallel trial movegen context cache screen (seedless, local)."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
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
PREREG = EXP / "M-1002_parallel_trial_movegen_context_cache_preregistration.md"
JSON_OUT = EXP / "M-1002_profile.json"
MD_OUT = EXP / "M-1002_profile.md"
LEXICON_PATH = PACKAGE / "lexicons" / "nwl23.txt"

EXPERIMENT_ID = "M-1002"
FIXTURE_SEEDS = tuple(100210007 + 10 * i for i in range(12))
SEARCH_RNG_XOR = 0x1002B000
GREEDY_PLIES = 4
MIN_BAG_AT_DECISION = 7
ALTERNATING_SAMPLES = 8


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


def seed_exclusion_errors() -> list[str]:
    errors: list[str] = []
    forbidden_prefixes = ("9941", "9931", "9971", "9981", "100110")
    for seed in FIXTURE_SEEDS:
        s = str(seed)
        for prefix in forbidden_prefixes:
            if s.startswith(prefix):
                errors.append(f"forbidden cohort seed: {seed}")
    return errors


def fixture_game(lexicon, seed: int):
    from scrabble_engine.agents import GreedyAgent
    from scrabble_engine.game import Game

    game = Game.new(lexicon, seed=seed)
    greedy = GreedyAgent()
    for _ in range(GREEDY_PLIES):
        game.apply(greedy.choose(game.public_view()))
    return game


def action_digest(move) -> str:
    return hashlib.sha256(repr(move).encode("utf-8")).hexdigest()


def _agent_kwargs(*, parallel_cache: bool) -> dict[str, Any]:
    return {
        "candidates": 12,
        "trials": 8,
        "rollout_depth": 2,
        "rollout_depth_ms_cap": 2500.0,
        "exact_endgame": True,
        "exact_endgame_tile_threshold": 6,
        "candidate_pool": "equity_score_union",
        "depth2_inner_eval": "score",
        "reply_eval": "max_score",
        "rollout_utility": "legacy",
        "depth2_transition": "legacy",
        "search_parallel_rollouts": True,
        "search_parallel_root_policy": "legacy_fixed",
        "search_depth2_allocator": "uniform",
        "search_parallel_trial_movegen_context_cache": parallel_cache,
    }


def run_decision(
    game, *, search_seed: int, parallel_cache: bool, verify_legal: bool = False
) -> dict[str, Any]:
    from scrabble_engine.agents import SearchAgent
    from scrabble_engine.moves import notation
    import copy

    os.environ["SCRABBLE_ENGINE"] = "rust"
    agent = SearchAgent(seed=search_seed, **_agent_kwargs(parallel_cache=parallel_cache))
    view = game.public_view(game.turn)
    wall_start = time.perf_counter()
    move = agent.choose(view)
    wall = time.perf_counter() - wall_start
    stats = agent.last_stats
    if stats is None:
        raise RuntimeError("missing SearchStats")
    legal = True
    if verify_legal:
        clone = copy.deepcopy(game)
        try:
            clone.apply(move)
        except Exception:
            legal = False
    return {
        "action_digest": action_digest(move),
        "move_notation": notation(view.board, move),
        "root_wall_seconds": wall,
        "move_legal": legal,
        "depth2_trials_full": int(stats.depth2_trials_full),
        "depth2_trials_fallback": int(stats.depth2_trials_fallback_depth1),
        "depth2_cap_hit": bool(stats.depth2_cap_hit),
        "parallel_worker_jobs": list(stats.parallel_worker_jobs),
    }


def median(values: list[float]) -> float:
    return statistics.median(values) if values else float("nan")


def percentile(values: list[float], p: float) -> float:
    if not values:
        return float("nan")
    ordered = sorted(values)
    idx = (len(ordered) - 1) * p
    lo = int(math.floor(idx))
    hi = int(math.ceil(idx))
    if lo == hi:
        return ordered[lo]
    frac = idx - lo
    return ordered[lo] * (1 - frac) + ordered[hi] * frac


def write_md(summary: dict[str, Any], gates: dict[str, bool]) -> str:
    lines = [
        f"# {EXPERIMENT_ID} — parallel trial movegen context cache",
        "",
        f"**Status:** {summary.get('status', 'UNKNOWN')}",
        "",
        summary.get("disclaimer", ""),
        "",
        "## Summary",
        "",
        f"- Positions: {summary.get('positions', 0)}",
        f"- Median-of-position-medians wall ratio: {summary.get('median_of_position_medians')}",
        f"- Pooled control p90 (s): {summary.get('control_p90_seconds')}",
        f"- Pooled treatment p90 (s): {summary.get('treatment_p90_seconds')}",
        f"- P90 relative slowdown: {summary.get('p90_relative_slowdown')}",
        f"- Parity pairs: {summary.get('parity_pairs', 0)}",
        "",
        "## Gates",
        "",
    ]
    for key, val in gates.items():
        lines.append(f"- `{key}`: {val}")
    lines.append(f"- `all_pass`: {gates.get('all_pass', False)}")
    return "\n".join(lines) + "\n"


def validate_only() -> dict[str, Any]:
    errors = seed_exclusion_errors()
    pyd = native_pyd_path()
    if pyd is None:
        errors.append("native pyd missing; run maturin develop --release")
    if not LEXICON_PATH.is_file():
        errors.append(f"missing lexicon: {LEXICON_PATH}")
    if not PREREG.is_file():
        errors.append(f"missing prereg: {PREREG}")
    head, dirty = git_head_and_dirty()
    return {
        "experiment_id": EXPERIMENT_ID,
        "validate_only": True,
        "integrity_ready": not errors,
        "errors": errors,
        "git_head": head,
        "git_dirty": dirty,
        "fixture_seeds": list(FIXTURE_SEEDS),
        "prereg_sha256": sha256_file(PREREG) if PREREG.is_file() else None,
    }


def execute() -> dict[str, Any]:
    errors = seed_exclusion_errors()
    if errors:
        raise SystemExit(f"seed exclusion failed: {errors}")

    from scrabble_engine.lexicon import get_cached_lexicon

    lex = get_cached_lexicon(str(LEXICON_PATH.resolve()))
    positions_out: list[dict[str, Any]] = []
    position_medians: list[float] = []
    control_walls: list[float] = []
    treatment_walls: list[float] = []
    parity_pairs = 0
    parity_ok = True

    for fixture_seed in FIXTURE_SEEDS:
        game = fixture_game(lex, fixture_seed)
        bag = len(game.bag)
        if bag < MIN_BAG_AT_DECISION:
            raise RuntimeError(f"fixture {fixture_seed} bag {bag} < {MIN_BAG_AT_DECISION}")
        search_seed = fixture_seed ^ SEARCH_RNG_XOR

        run_decision(game, search_seed=search_seed, parallel_cache=False)

        ctrl_samples: list[float] = []
        treat_samples: list[float] = []
        pairs: list[dict[str, Any]] = []
        for sample_index in range(ALTERNATING_SAMPLES):
            verify = sample_index == 0
            control = run_decision(
                game, search_seed=search_seed, parallel_cache=False, verify_legal=verify
            )
            treatment = run_decision(
                game, search_seed=search_seed, parallel_cache=True, verify_legal=verify
            )
            ctrl_samples.append(control["root_wall_seconds"])
            treat_samples.append(treatment["root_wall_seconds"])
            pair_ok = (
                control["action_digest"] == treatment["action_digest"]
                and control["move_notation"] == treatment["move_notation"]
                and control["depth2_trials_full"] == treatment["depth2_trials_full"]
                and control["depth2_trials_fallback"] == treatment["depth2_trials_fallback"]
                and control["depth2_cap_hit"] == treatment["depth2_cap_hit"]
                and control["move_legal"]
                and treatment["move_legal"]
            )
            parity_pairs += 1
            if not pair_ok:
                parity_ok = False
            pairs.append(
                {
                    "control_wall_seconds": control["root_wall_seconds"],
                    "treatment_wall_seconds": treatment["root_wall_seconds"],
                    "ratio": treatment["root_wall_seconds"]
                    / max(control["root_wall_seconds"], 1e-9),
                    "parity_ok": pair_ok,
                    "move_notation": control["move_notation"],
                }
            )

        ratios = [t / max(c, 1e-9) for c, t in zip(ctrl_samples, treat_samples)]
        pos_median = median(ratios)
        position_medians.append(pos_median)
        control_walls.extend(ctrl_samples)
        treatment_walls.extend(treat_samples)
        positions_out.append(
            {
                "fixture_seed": fixture_seed,
                "search_seed": search_seed,
                "bag_count_at_decision": bag,
                "position_median_wall_ratio": pos_median,
                "samples": pairs,
            }
        )

    med_of_meds = median(position_medians)
    c_p90 = percentile(control_walls, 0.90)
    t_p90 = percentile(treatment_walls, 0.90)
    p90_rel = (t_p90 - c_p90) / max(c_p90, 1e-9)

    gates = {
        "parity_all_pairs": parity_ok,
        "median_of_medians_at_most_0p95": med_of_meds <= 0.95,
        "p90_at_most_5pct_slower": p90_rel <= 0.05,
        "all_pass": False,
    }
    gates["all_pass"] = all(gates[k] for k in gates if k != "all_pass")

    status = "GATES_PASSED" if gates["all_pass"] else "GATES_FAILED"
    head, dirty = git_head_and_dirty()
    pyd = native_pyd_path()
    summary = {
        "experiment_id": EXPERIMENT_ID,
        "status": status,
        "disclaimer": "local parallel throughput screen; not Macondo strength",
        "host": platform.platform(),
        "git_head": head,
        "git_dirty": dirty,
        "native_pyd_sha256": sha256_file(pyd) if pyd else None,
        "positions": len(positions_out),
        "median_of_position_medians": med_of_meds,
        "control_p90_seconds": c_p90,
        "treatment_p90_seconds": t_p90,
        "p90_relative_slowdown": p90_rel,
        "parity_pairs": parity_pairs,
    }

    payload = {
        **summary,
        "court": _agent_kwargs(parallel_cache=True),
        "fixture_seeds": list(FIXTURE_SEEDS),
        "search_rng_xor": SEARCH_RNG_XOR,
        "alternating_samples": ALTERNATING_SAMPLES,
        "gates": gates,
        "positions_detail": positions_out,
    }

    JSON_OUT.parent.mkdir(parents=True, exist_ok=True)
    JSON_OUT.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    MD_OUT.write_text(write_md(summary, gates), encoding="utf-8")
    return payload


def main(argv: list[str] | None = None) -> int:
    if str(PACKAGE) not in sys.path:
        sys.path.insert(0, str(PACKAGE))

    parser = argparse.ArgumentParser()
    parser.add_argument("--validate-only", action="store_true")
    parser.add_argument("--execute", action="store_true")
    args = parser.parse_args(argv)
    if args.validate_only:
        print(json.dumps(validate_only(), indent=2))
        return 0
    if args.execute:
        print(json.dumps(execute(), indent=2))
        return 0
    parser.error("specify --validate-only or --execute")
    return 2


if __name__ == "__main__":
    sys.exit(main())