"""M-1036 local depth-2 opp_bingo_threat_max_top4 vs score on 12×64 spread court (seedless)."""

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
PREREG = EXP / "M-1036_depth2_opp_bingo_threat_max_top4_local_screen_preregistration.md"
JSON_OUT = EXP / "M-1036_profile.json"
MD_OUT = EXP / "M-1036_profile.md"
PROCESS_STATUS = EXP / "M-1036_process_status.json"
LEXICON_PATH = PACKAGE / "lexicons" / "nwl23.txt"

EXPERIMENT_ID = "M-1036"
CAP_MS = 3_600_000.0
FIXTURE_SEEDS = tuple(103610007 + 10 * i for i in range(12))
SEARCH_RNG_XOR = 0x1036A000
HELD_OUT_RNG_XOR = 0x1036B000
HELD_OUT_WORLDS = 32
GREEDY_PLIES = 4
MIN_BAG_AT_DECISION = 7
EXPECTED_TRIALS_FULL = 768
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


def seed_exclusion_errors() -> list[str]:
    errors: list[str] = []
    forbidden_prefixes = tuple(
        str(p)
        for p in (
            100110,
            100210,
            100310,
            100410,
            100510,
            100610,
            100710,
            100810,
            100910,
            101010,
            101110,
            101210,
            101310,
            101410,
            101510,
            101610,
            101710,
            101810,
            101910,
            102010,
            102110,
            102210,
            102310,
            102410,
            102510,
            102610,
            102710,
            102810,
            102910,
            103010,
            103110,
            103210,
            103310,
            103410,
            103510,
            9981,
            9971,
        )
    )
    for seed in FIXTURE_SEEDS:
        s = str(seed)
        if any(s.startswith(prefix) for prefix in forbidden_prefixes):
            errors.append(f"forbidden prior cohort seed: {seed}")
    return errors


def fixture_game(lexicon, seed: int):
    from scrabble_engine.agents import GreedyAgent
    from scrabble_engine.game import Game

    game = Game.new(lexicon, seed=seed)
    greedy = GreedyAgent()
    for _ in range(GREEDY_PLIES):
        game.apply(greedy.choose(game.public_view()))
    return game


def position_digest(game) -> str:
    view = game.public_view()
    payload = json.dumps(
        {
            "board": view.board.render(),
            "rack": "".join(t.letter for t in view.rack),
            "bag": view.bag_count,
            "scores": view.scores,
            "player": view.player,
        },
        sort_keys=True,
    )
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()[:16]


def action_digest(move) -> str:
    return hashlib.sha256(repr(move).encode("utf-8")).hexdigest()


def _court_kwargs(*, depth2_inner_eval: str) -> dict[str, Any]:
    return {
        "candidates": 12,
        "trials": 64,
        "rollout_depth": 2,
        "rollout_depth_ms_cap": CAP_MS,
        "exact_endgame": True,
        "exact_endgame_tile_threshold": 6,
        "candidate_pool": "equity_score_union",
        "depth2_inner_eval": depth2_inner_eval,
        "depth2_objective": "spread",
        "reply_eval": "max_score",
        "rollout_utility": "legacy",
        "depth2_transition": "legacy",
        "reject_score_sacrifice_override": True,
        "search_depth2_allocator": "uniform",
        "pair_trial_samples": False,
        "search_native_partial_opponent_rack": False,
        "opponent_rack_model": "uniform",
    }


def refill_seed(fixture_seed: int, rack_index: int, candidate_index: int) -> int:
    payload = f"{EXPERIMENT_ID}:{fixture_seed}:{rack_index}:{candidate_index}".encode(
        "ascii"
    )
    return int.from_bytes(hashlib.sha256(payload).digest()[:8], "little", signed=False)


def held_out_spread_regret(game, selected_move, *, fixture_seed: int) -> tuple[float, float]:
    from scrabble_engine.agents import _rank_search_candidates, diagnostic_shared_trial_racks
    from scrabble_engine.moves import generate_plays
    from scrabble_engine.native_bridge import native_diagnostic_depth2_trial_value

    view = game.public_view(game.turn)
    plays = generate_plays(view.board, view.rack, view.lexicon)
    ranked = _rank_search_candidates(
        plays, view, candidates=12, candidate_pool="equity_score_union"
    )
    if not ranked:
        raise RuntimeError("empty candidate pool")
    racks = diagnostic_shared_trial_racks(
        dict(view.unseen),
        view.opponent_rack_size,
        HELD_OUT_WORLDS,
        fixture_seed ^ HELD_OUT_RNG_XOR,
    )
    means: list[float] = []
    digests = [action_digest(mv) for mv in ranked]
    sel_digest = action_digest(selected_move)
    try:
        sel_index = digests.index(sel_digest)
    except ValueError as exc:
        raise RuntimeError("selected move not in ranked pool") from exc

    for cand_index, move in enumerate(ranked):
        values: list[float] = []
        for rack_index, rack in enumerate(racks):
            seed = refill_seed(fixture_seed, rack_index, cand_index)
            val = native_diagnostic_depth2_trial_value(
                view, move, rack, seed=seed, transition="legacy"
            )
            if not math.isfinite(val):
                raise RuntimeError("non-finite held-out depth-2 utility")
            values.append(val)
        means.append(statistics.mean(values))

    best_mean = max(means)
    selected_mean = means[sel_index]
    return best_mean - selected_mean, best_mean


def run_arm(game, *, search_seed: int, depth2_inner_eval: str) -> dict[str, Any]:
    from scrabble_engine.agents import SearchAgent
    from scrabble_engine.moves import notation
    import copy
    import scrabble_native

    os.environ["SCRABBLE_ENGINE"] = "rust"
    agent = SearchAgent(
        seed=search_seed, **_court_kwargs(depth2_inner_eval=depth2_inner_eval)
    )
    view = game.public_view(game.turn)
    proc_start = time.process_time()
    wall_start = time.perf_counter()
    move = agent.choose(view)
    wall = time.perf_counter() - wall_start
    cpu = time.process_time() - proc_start
    # Native search resets this counter at each depth-2 choose entry.
    threat_activations = int(
        scrabble_native.last_opp_bingo_threat_max_top4_activation_count()
    )
    stats = agent.last_stats
    if stats is None:
        raise RuntimeError("missing SearchStats")

    clone = copy.deepcopy(game)
    try:
        clone.apply(move)
        legal = True
    except Exception:
        legal = False

    trials_full = int(getattr(stats, "depth2_trials_full", 0))
    trials_fallback = int(getattr(stats, "depth2_trials_fallback_depth1", 0))
    cap_hit = bool(getattr(stats, "depth2_cap_hit", False))
    simulations = int(getattr(stats, "simulations", 0))

    return {
        "action_digest": action_digest(move),
        "move_notation": notation(view.board, move),
        "root_wall_seconds": wall,
        "root_cpu_seconds": cpu,
        "move_legal": legal,
        "depth2_trials_full": trials_full,
        "depth2_trials_fallback_depth1": trials_fallback,
        "depth2_cap_hit": cap_hit,
        "simulations": simulations,
        "depth2_inner_eval": depth2_inner_eval,
        "opp_bingo_threat_max_top4_activations": threat_activations,
        "selected_move": move,
    }


def geomean(values: list[float]) -> float:
    if not values:
        return float("nan")
    return math.exp(statistics.mean(math.log(v) for v in values if v > 0))


def write_md(summary: dict[str, Any], gates: dict[str, bool]) -> str:
    lines = [
        f"# {EXPERIMENT_ID} — depth-2 opp_bingo_threat_max_top4 local screen",
        "",
        f"**Status:** {summary.get('status', 'UNKNOWN')}",
        "",
        summary.get("disclaimer", ""),
        "",
        "## Summary",
        "",
        f"- Positions: {summary.get('positions', 0)}",
        f"- opp_bingo_threat_max_top4 activation positions (treatment): {summary.get('opp_bingo_threat_max_activation_positions', 0)}",
        f"- Action changes: {summary.get('action_change_count', 0)}",
        f"- Mean held-out spread regret reduction: {summary.get('mean_regret_reduction')}",
        f"- Root wall geomean ratio: {summary.get('root_wall_geomean_ratio')}",
        f"- Root CPU geomean ratio: {summary.get('root_cpu_geomean_ratio')}",
        f"- Root wall worst ratio: {summary.get('root_wall_worst_ratio')}",
        "",
        "## Gates",
        "",
    ]
    for key, val in gates.items():
        lines.append(f"- `{key}`: {val}")
    lines.append(f"- `all_pass`: {gates.get('all_pass', False)}")
    return "\n".join(lines) + "\n"


def write_process_status(payload: dict[str, Any]) -> None:
    PROCESS_STATUS.parent.mkdir(parents=True, exist_ok=True)
    PROCESS_STATUS.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


def validate_only() -> dict[str, Any]:
    errors = seed_exclusion_errors()
    errors.append("M-1036 retired before execute; fixture cohort permanently retired")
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
        "lexicon_sha256": sha256_file(LEXICON_PATH) if LEXICON_PATH.is_file() else None,
        "prereg_sha256": sha256_file(PREREG) if PREREG.is_file() else None,
    }


def execute() -> dict[str, Any]:
    raise SystemExit("M-1036 retired before execute; fixture cohort permanently retired")

def main(argv: list[str] | None = None) -> int:
    if str(PACKAGE) not in sys.path:
        sys.path.insert(0, str(PACKAGE))

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--validate-only", action="store_true")
    parser.add_argument("--execute", action="store_true")
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args(argv)

    if args.validate_only:
        result = validate_only()
        print(json.dumps(result, indent=2))
        return 1

    if not args.execute:
        print("refusing: pass --validate-only or --execute", file=sys.stderr)
        return 2

    print("refusing: M-1036 retired before execute; fixture cohort permanently retired", file=sys.stderr)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
