"""M-1020 local screen: symmetric transpose-orbit root dedup on 12x64 @ 1200ms."""

from __future__ import annotations

import argparse
import copy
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
PREREG = EXP / "M-1020_depth2_symmetric_root_12x64_1200ms_local_screen_preregistration.md"
JSON_OUT = EXP / "M-1020_profile.json"
MD_OUT = EXP / "M-1020_profile.md"
LEXICON_PATH = PACKAGE / "lexicons" / "nwl23.txt"

EXPERIMENT_ID = "M-1020"
FIXTURE_SEEDS = tuple(102010007 + 10 * i for i in range(12))
SEARCH_RNG_XOR = 0x1020A000
HELD_OUT_RNG_XOR = 0x1020B000
HELD_OUT_WORLDS = 32
GREEDY_PLIES = 0
MS_CAP = 1200.0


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
    forbidden_prefixes = (
        "100110",
        "100210",
        "100310",
        "100410",
        "100510",
        "100610",
        "100710",
        "100810",
        "100910",
        "101010",
        "101110",
        "101210",
        "101310",
        "101410",
        "101510",
        "101610",
        "101710",
        "101810",
        "101910",
        "9981",
        "9971",
    )
    for seed in FIXTURE_SEEDS:
        s = str(seed)
        if any(s.startswith(prefix) for prefix in forbidden_prefixes):
            errors.append(f"forbidden prior cohort seed: {seed}")
    return errors


def fixture_game(lexicon, seed: int):
    from scrabble_engine.game import Game

    game = Game.new(lexicon, seed=seed)
    if GREEDY_PLIES:
        from scrabble_engine.agents import GreedyAgent

        greedy = GreedyAgent()
        for _ in range(GREEDY_PLIES):
            game.apply(greedy.choose(game.public_view()))
    return game


def is_empty_opening(game) -> bool:
    view = game.public_view()
    if GREEDY_PLIES != 0:
        return False
    if view.scores != (0, 0) or view.player != 0:
        return False
    return all(tile is None for row in view.board.grid for tile in row)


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


def _court_kwargs(*, symmetric: bool) -> dict[str, Any]:
    return {
        "candidates": 12,
        "trials": 64,
        "rollout_depth": 2,
        "rollout_depth_ms_cap": MS_CAP,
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
        "pair_trial_samples": False,
        "search_native_partial_opponent_rack": False,
        "opponent_rack_model": "uniform",
        "search_depth2_symmetric_root_support": symmetric,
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


def run_arm(game, *, search_seed: int, symmetric: bool) -> dict[str, Any]:
    from scrabble_engine.agents import SearchAgent
    from scrabble_engine.moves import notation
    import scrabble_native

    os.environ["SCRABBLE_ENGINE"] = "rust"
    os.environ["MITSAKE_SEARCH_PARALLEL_WORKERS"] = "1"
    agent = SearchAgent(seed=search_seed, **_court_kwargs(symmetric=symmetric))
    view = game.public_view(game.turn)
    proc_start = time.process_time()
    wall_start = time.perf_counter()
    move = agent.choose(view)
    wall = time.perf_counter() - wall_start
    cpu = time.process_time() - proc_start
    sym_board = bool(scrabble_native.last_symmetric_root_support_board())
    orbits_removed = int(scrabble_native.last_symmetric_root_support_orbits_removed())

    stats = agent.last_stats
    if stats is None:
        raise RuntimeError("missing SearchStats")

    clone = copy.deepcopy(game)
    try:
        clone.apply(move)
        legal = True
    except Exception:
        legal = False

    return {
        "action_digest": action_digest(move),
        "move_notation": notation(view.board, move),
        "root_wall_seconds": wall,
        "root_cpu_seconds": cpu,
        "move_legal": legal,
        "depth2_trials_full": int(getattr(stats, "depth2_trials_full", 0)),
        "depth2_trials_fallback_depth1": int(
            getattr(stats, "depth2_trials_fallback_depth1", 0)
        ),
        "depth2_cap_hit": bool(getattr(stats, "depth2_cap_hit", False)),
        "simulations": int(stats.simulations),
        "symmetric_board": sym_board,
        "orbits_removed": orbits_removed,
        "symmetric_root_support": symmetric,
        "selected_move": move,
    }


def geomean(values: list[float]) -> float:
    if not values:
        return float("nan")
    return math.exp(statistics.mean(math.log(v) for v in values if v > 0))


def write_md(summary: dict[str, Any], gates: dict[str, bool]) -> str:
    lines = [
        f"# {EXPERIMENT_ID} — symmetric root dedup 12x64 @ 1200ms local screen",
        "",
        f"**Status:** {summary.get('status', 'UNKNOWN')}",
        "",
        summary.get("disclaimer", ""),
        "",
        "## Summary",
        "",
        f"- Symmetric-board positions (treatment): {summary.get('symmetric_board_positions', 0)}",
        f"- Positions with orbits removed: {summary.get('orbits_removed_positions', 0)}",
        f"- Action changes: {summary.get('action_change_count', 0)}",
        f"- Mean held-out spread regret reduction: {summary.get('mean_regret_reduction')}",
        f"- Root wall geomean ratio: {summary.get('root_wall_geomean_ratio')}",
        f"- Root wall worst ratio: {summary.get('root_wall_worst_ratio')}",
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
    if GREEDY_PLIES != 0:
        errors.append(f"GREEDY_PLIES must be 0 for symmetric opening fixtures, got {GREEDY_PLIES}")
    pyd = native_pyd_path()
    if pyd is None:
        errors.append("native pyd missing; run maturin develop --release")
    else:
        try:
            import scrabble_native

            _ = scrabble_native.last_symmetric_root_support_board
            _ = scrabble_native.last_symmetric_root_support_orbits_removed
        except AttributeError:
            errors.append("missing symmetric root support telemetry on scrabble_native")
    if not LEXICON_PATH.is_file():
        errors.append(f"missing lexicon: {LEXICON_PATH}")
    if not PREREG.is_file():
        errors.append(f"missing prereg: {PREREG}")
    if LEXICON_PATH.is_file() and not errors:
        try:
            from scrabble_engine.lexicon import get_cached_lexicon

            lex = get_cached_lexicon(str(LEXICON_PATH.resolve()))
            for seed in FIXTURE_SEEDS:
                game = fixture_game(lex, seed)
                if not is_empty_opening(game):
                    errors.append(f"fixture {seed} is not a zero-ply empty opening")
        except Exception as exc:  # noqa: BLE001 — preflight surfaces import/runtime faults
            errors.append(f"opening fixture check failed: {exc}")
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
    errors = seed_exclusion_errors()
    if errors:
        raise SystemExit(f"seed exclusion failed: {errors}")

    from scrabble_engine.lexicon import get_cached_lexicon

    lex = get_cached_lexicon(str(LEXICON_PATH.resolve()))
    positions_out: list[dict[str, Any]] = []
    wall_ratios: list[float] = []
    regret_reductions: list[float] = []
    repeat_ok = True
    legal_ok = True

    for fixture_seed in FIXTURE_SEEDS:
        game = fixture_game(lex, fixture_seed)
        if not is_empty_opening(game):
            raise RuntimeError(f"fixture {fixture_seed} is not a zero-ply empty opening")
        search_seed = fixture_seed ^ SEARCH_RNG_XOR
        digest = position_digest(game)

        arms: dict[str, dict[str, Any]] = {}
        for label, symmetric in (("control", False), ("treatment", True)):
            a = run_arm(game, search_seed=search_seed, symmetric=symmetric)
            b = run_arm(game, search_seed=search_seed, symmetric=symmetric)
            if a["action_digest"] != b["action_digest"]:
                repeat_ok = False
            arms[label] = a
            if not a["move_legal"]:
                legal_ok = False

        control = arms["control"]
        treatment = arms["treatment"]
        ctrl_regret, _ = held_out_spread_regret(
            game, control["selected_move"], fixture_seed=fixture_seed
        )
        treat_regret, _ = held_out_spread_regret(
            game, treatment["selected_move"], fixture_seed=fixture_seed
        )
        regret_reductions.append(ctrl_regret - treat_regret)

        wall_ratio = treatment["root_wall_seconds"] / control["root_wall_seconds"]
        wall_ratios.append(wall_ratio)

        positions_out.append(
            {
                "fixture_seed": fixture_seed,
                "opening_zero_ply": True,
                "search_seed": search_seed,
                "position_digest": digest,
                "control": {k: v for k, v in control.items() if k != "selected_move"},
                "treatment": {k: v for k, v in treatment.items() if k != "selected_move"},
                "held_out_regret_control": ctrl_regret,
                "held_out_regret_treatment": treat_regret,
                "held_out_regret_reduction": ctrl_regret - treat_regret,
                "wall_ratio": wall_ratio,
                "action_match_control_treatment": control["action_digest"]
                == treatment["action_digest"],
            }
        )

    action_changes = sum(
        1 for p in positions_out if not p["action_match_control_treatment"]
    )
    symmetric_board_positions = sum(
        1 for p in positions_out if p["treatment"]["symmetric_board"]
    )
    orbits_removed_positions = sum(
        1
        for p in positions_out
        if p["treatment"]["symmetric_board"] and p["treatment"]["orbits_removed"] > 0
    )
    mean_regret_reduction = (
        statistics.mean(regret_reductions) if regret_reductions else float("nan")
    )
    geo_wall = geomean(wall_ratios)
    worst_wall = max(wall_ratios) if wall_ratios else float("nan")

    opening_ok = all(p.get("opening_zero_ply") for p in positions_out)
    gates = {
        "opening_zero_ply_all_positions": opening_ok,
        "repeatable_actions_all_positions": repeat_ok,
        "all_root_moves_legal": legal_ok,
        "symmetric_board_all_12_positions": symmetric_board_positions == 12,
        "orbits_removed_at_least_10_of_12": orbits_removed_positions >= 10,
        "root_action_differs_at_least_3_of_12": action_changes >= 3,
        "mean_held_out_spread_regret_reduction_at_least_0p25": mean_regret_reduction
        >= 0.25,
        "wall_geomean_ratio_at_most_1p35": geo_wall <= 1.35,
        "wall_worst_ratio_at_most_2p0": worst_wall <= 2.0,
    }
    gates["all_pass"] = all(gates.values())

    head, dirty = git_head_and_dirty()
    pyd = native_pyd_path()
    status = "GATES_PASSED" if gates["all_pass"] else "GATES_FAILED"
    return {
        "experiment_id": EXPERIMENT_ID,
        "status": status,
        "disclaimer": "local zero-ply opening screen under 1200ms cap; held-out spread proxy; not Macondo strength",
        "host": platform.platform(),
        "lexicon_path": str(LEXICON_PATH.resolve()),
        "lexicon_sha256": sha256_file(LEXICON_PATH),
        "worktree_head": head,
        "worktree_dirty": dirty,
        "isolated_native_pyd_sha256": sha256_file(pyd) if pyd else None,
        "court": {
            "greedy_plies": GREEDY_PLIES,
            "fixture_seeds": list(FIXTURE_SEEDS),
            "search_rng_xor": SEARCH_RNG_XOR,
            "held_out_rng_xor": HELD_OUT_RNG_XOR,
            "held_out_worlds": HELD_OUT_WORLDS,
            "rollout_depth_ms_cap": MS_CAP,
            **_court_kwargs(symmetric=False),
            "treatment_search_depth2_symmetric_root_support": True,
        },
        "summary": {
            "positions": len(positions_out),
            "symmetric_board_positions": symmetric_board_positions,
            "orbits_removed_positions": orbits_removed_positions,
            "action_change_count": action_changes,
            "mean_regret_reduction": mean_regret_reduction,
            "root_wall_geomean_ratio": geo_wall,
            "root_wall_worst_ratio": worst_wall,
        },
        "gates": gates,
        "positions": positions_out,
    }


def main(argv: list[str] | None = None) -> int:
    if str(PACKAGE) not in sys.path:
        sys.path.insert(0, str(PACKAGE))

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--validate-only", action="store_true")
    parser.add_argument("--execute", action="store_true")
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args(argv)

    if args.validate_only:
        print(json.dumps(validate_only(), indent=2))
        return 0

    if not args.execute:
        print("refusing: pass --validate-only or --execute", file=sys.stderr)
        return 2

    if JSON_OUT.exists() and not args.overwrite:
        print(f"refusing to overwrite {JSON_OUT}", file=sys.stderr)
        return 2

    payload = execute()
    JSON_OUT.parent.mkdir(parents=True, exist_ok=True)
    JSON_OUT.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    MD_OUT.write_text(
        write_md(
            payload["summary"] | {"status": payload["status"], "disclaimer": payload["disclaimer"]},
            payload["gates"],
        ),
        encoding="utf-8",
    )
    print(
        json.dumps(
            payload["summary"] | {"status": payload["status"], "gates": payload["gates"]},
            indent=2,
        )
    )
    return 0 if payload["gates"]["all_pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())