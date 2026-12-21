"""M-1015 phase-2: held-out serial depth-2 performance screen."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import platform
import random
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
PROFILE_JSON = EXP / "M-1015_profile.json"
JSON_OUT = EXP / "M-1015_performance.json"
MD_OUT = EXP / "M-1015_performance.md"
LEXICON_PATH = PACKAGE / "lexicons" / "nwl23.txt"

EXPERIMENT_ID = "M-1015"
HELD_OUT_SEEDS = tuple(101610007 + 10 * i for i in range(12))
SEARCH_RNG_XOR = 0x1016B000
GREEDY_PLIES = 4
MIN_BAG_AT_DECISION = 7
EXPECTED_SIMULATIONS = 768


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


def _base_court() -> dict[str, Any]:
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


def action_digest(move) -> str:
    return hashlib.sha256(repr(move).encode("utf-8")).hexdigest()


def load_frozen_hypothesis() -> dict[str, Any]:
    if not PROFILE_JSON.is_file():
        raise SystemExit(f"missing profile artifact: {PROFILE_JSON}")
    payload = json.loads(PROFILE_JSON.read_text(encoding="utf-8"))
    selected = payload.get("selected_hypothesis")
    if selected == "NO_CANDIDATE":
        raise SystemExit("profile selected NO_CANDIDATE; held-out execute not authorized")
    treatment = dict(payload.get("treatment_kwargs") or {})
    if not treatment:
        raise SystemExit("profile missing treatment_kwargs")
    return {
        "selected_hypothesis": selected,
        "hotspot_bucket": payload.get("hotspot_bucket"),
        "treatment_kwargs": treatment,
        "profile_sha256": sha256_file(PROFILE_JSON),
    }


def run_arm(game, *, search_seed: int, treatment_kwargs: dict[str, Any]) -> dict[str, Any]:
    from scrabble_engine.agents import SearchAgent

    os.environ["SCRABBLE_ENGINE"] = "rust"
    agent = SearchAgent(seed=search_seed, **_base_court(), **treatment_kwargs)
    view = game.public_view(game.turn)
    proc_start = time.process_time()
    wall_start = time.perf_counter()
    move = agent.choose(view)
    wall = time.perf_counter() - wall_start
    cpu = time.process_time() - proc_start
    stats = agent.last_stats
    if stats is None:
        raise RuntimeError("missing SearchStats")
    return {
        "action_digest": action_digest(move),
        "root_wall_seconds": wall,
        "root_cpu_seconds": cpu,
        "simulations": int(stats.simulations),
        "depth2_trials_full": int(getattr(stats, "depth2_trials_full", 0)),
        "depth2_trials_fallback_depth1": int(
            getattr(stats, "depth2_trials_fallback_depth1", 0)
        ),
        "depth2_cap_hit": bool(getattr(stats, "depth2_cap_hit", False)),
    }


def geomean(values: list[float]) -> float:
    return math.exp(statistics.mean(math.log(v) for v in values if v > 0))


def bootstrap_ci_ratio(ratios: list[float], *, reps: int = 4000) -> tuple[float, float]:
    if not ratios:
        return float("nan"), float("nan")
    rng = random.Random(1015)
    n = len(ratios)
    samples = []
    for _ in range(reps):
        draw = [ratios[rng.randrange(n)] for _ in range(n)]
        samples.append(geomean(draw))
    samples.sort()
    lo = samples[int(0.025 * reps)]
    hi = samples[int(0.975 * reps) - 1]
    return lo, hi


def validate_only() -> dict[str, Any]:
    errors: list[str] = []
    if native_pyd_path() is None:
        errors.append("native pyd missing")
    if not PROFILE_JSON.is_file():
        errors.append("missing M-1015_profile.json; run stage profile first")
    else:
        try:
            load_frozen_hypothesis()
        except SystemExit as exc:
            errors.append(str(exc))
    for seed in HELD_OUT_SEEDS:
        s = str(seed)
        if s.startswith("101510") or s.startswith("101410"):
            errors.append(f"forbidden seed overlap: {seed}")
    head, dirty = git_head_and_dirty()
    return {
        "experiment_id": EXPERIMENT_ID,
        "phase": "held_out_performance",
        "validate_only": True,
        "integrity_ready": not errors,
        "errors": errors,
        "git_head": head,
        "git_dirty": dirty,
        "held_out_seeds": list(HELD_OUT_SEEDS),
    }


def execute() -> dict[str, Any]:
    frozen = load_frozen_hypothesis()
    treatment_kwargs = frozen["treatment_kwargs"]
    from scrabble_engine.lexicon import get_cached_lexicon

    lex = get_cached_lexicon(str(LEXICON_PATH.resolve()))
    positions: list[dict[str, Any]] = []
    wall_ratios: list[float] = []
    cpu_ratios: list[float] = []
    parity_ok = True
    work_ok = True

    for fixture_seed in HELD_OUT_SEEDS:
        game = fixture_game(lex, fixture_seed)
        if len(game.bag) < MIN_BAG_AT_DECISION:
            raise SystemExit(f"bag too small at {fixture_seed}")
        search_seed = fixture_seed ^ SEARCH_RNG_XOR
        control_a = run_arm(game, search_seed=search_seed, treatment_kwargs={})
        control_b = run_arm(game, search_seed=search_seed, treatment_kwargs={})
        treat_a = run_arm(game, search_seed=search_seed, treatment_kwargs=treatment_kwargs)
        treat_b = run_arm(game, search_seed=search_seed, treatment_kwargs=treatment_kwargs)
        if control_a["action_digest"] != control_b["action_digest"]:
            parity_ok = False
        if treat_a["action_digest"] != treat_b["action_digest"]:
            parity_ok = False
        for arm in (control_a, control_b, treat_a, treat_b):
            if arm["simulations"] != EXPECTED_SIMULATIONS:
                work_ok = False
            if arm["depth2_trials_fallback_depth1"] != 0 or arm["depth2_cap_hit"]:
                work_ok = False
        wall_ratio = treat_a["root_wall_seconds"] / control_a["root_wall_seconds"]
        cpu_ratio = treat_a["root_cpu_seconds"] / control_a["root_cpu_seconds"]
        wall_ratios.append(wall_ratio)
        cpu_ratios.append(cpu_ratio)
        positions.append(
            {
                "fixture_seed": fixture_seed,
                "search_seed": search_seed,
                "control": control_a,
                "treatment": treat_a,
                "wall_ratio": wall_ratio,
                "cpu_ratio": cpu_ratio,
                "action_match_control_treatment": control_a["action_digest"]
                == treat_a["action_digest"],
            }
        )

    wall_geo = geomean(wall_ratios)
    cpu_geo = geomean(cpu_ratios)
    wall_worst = max(wall_ratios)
    ci_lo, ci_hi = bootstrap_ci_ratio(wall_ratios)
    gates = {
        "repeatable_actions_all_arms": parity_ok,
        "fixed_completed_work_all_arms": work_ok,
        "wall_geomean_at_most_0p95": wall_geo <= 0.95,
        "wall_ci_upper_below_1": ci_hi < 1.0,
        "wall_worst_at_most_1p25": wall_worst <= 1.25,
    }
    gates["all_pass"] = all(gates.values())
    status = "GATES_PASSED" if gates["all_pass"] else "GATES_FAILED"
    head, dirty = git_head_and_dirty()
    summary = {
        "experiment_id": EXPERIMENT_ID,
        "phase": "held_out_performance",
        "status": status,
        "frozen_hypothesis": frozen,
        "positions": positions,
        "root_wall_geomean_ratio": wall_geo,
        "root_wall_worst_ratio": wall_worst,
        "root_wall_geomean_ci95": [ci_lo, ci_hi],
        "root_cpu_geomean_ratio": cpu_geo,
        "gates": gates,
        "git_head": head,
        "git_dirty": dirty,
        "platform": platform.platform(),
        "native_pyd_sha256": sha256_file(native_pyd_path()) if native_pyd_path() else None,
    }
    JSON_OUT.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    MD_OUT.write_text(
        "\n".join(
            [
                f"# {EXPERIMENT_ID} — held-out performance",
                "",
                f"**Status:** {status}",
                f"**Hypothesis:** {frozen['selected_hypothesis']}",
                f"**Wall geomean:** {wall_geo:.4f} (95% CI [{ci_lo:.4f}, {ci_hi:.4f}])",
                f"**Wall worst:** {wall_worst:.4f}",
                f"**CPU geomean:** {cpu_geo:.4f}",
                "",
            ]
        )
        + "\n",
        encoding="utf-8",
    )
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