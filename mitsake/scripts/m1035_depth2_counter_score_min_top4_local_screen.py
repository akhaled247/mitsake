"""M-1035 local depth-2 counter_score_min_top4 vs score on 12×64 spread court (seedless)."""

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
PREREG = EXP / "M-1035_depth2_counter_score_min_top4_local_screen_preregistration.md"
JSON_OUT = EXP / "M-1035_profile.json"
MD_OUT = EXP / "M-1035_profile.md"
PROCESS_STATUS = EXP / "M-1035_process_status.json"
LEXICON_PATH = PACKAGE / "lexicons" / "nwl23.txt"

EXPERIMENT_ID = "M-1035"
CAP_MS = 6000.0
FIXTURE_SEEDS = tuple(103510007 + 10 * i for i in range(12))
SEARCH_RNG_XOR = 0x1035A000
HELD_OUT_RNG_XOR = 0x1035B000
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
    counter_min_activations = int(
        scrabble_native.last_counter_score_min_top4_activation_count()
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
        "counter_score_min_top4_activations": counter_min_activations,
        "selected_move": move,
    }


def geomean(values: list[float]) -> float:
    if not values:
        return float("nan")
    return math.exp(statistics.mean(math.log(v) for v in values if v > 0))


def write_md(summary: dict[str, Any], gates: dict[str, bool]) -> str:
    lines = [
        f"# {EXPERIMENT_ID} — depth-2 counter_score_min_top4 local screen",
        "",
        f"**Status:** {summary.get('status', 'UNKNOWN')}",
        "",
        summary.get("disclaimer", ""),
        "",
        "## Summary",
        "",
        f"- Positions: {summary.get('positions', 0)}",
        f"- counter_score_min_top4 activation positions (treatment): {summary.get('counter_score_min_activation_positions', 0)}",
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
    pyd = native_pyd_path()
    if pyd is None:
        errors.append("native pyd missing; run maturin develop --release")
    else:
        try:
            import scrabble_native

            _ = scrabble_native.last_counter_score_min_top4_activation_count
        except AttributeError:
            errors.append(
                "scrabble_native.last_counter_score_min_top4_activation_count missing"
            )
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
    errors = seed_exclusion_errors()
    if errors:
        raise SystemExit(f"seed exclusion failed: {errors}")

    wall_started = time.perf_counter()
    write_process_status(
        {
            "experiment_id": EXPERIMENT_ID,
            "phase": "execute_started",
            "fixture_seeds": list(FIXTURE_SEEDS),
            "positions_completed": 0,
            "wall_seconds": 0.0,
        }
    )

    from scrabble_engine.lexicon import get_cached_lexicon

    lex = get_cached_lexicon(str(LEXICON_PATH.resolve()))
    positions_out: list[dict[str, Any]] = []
    wall_ratios: list[float] = []
    cpu_ratios: list[float] = []
    regret_reductions: list[float] = []
    work_ok = True
    mechanism_ok = True

    for fixture_seed in FIXTURE_SEEDS:
        game = fixture_game(lex, fixture_seed)
        bag = len(game.bag)
        if bag < MIN_BAG_AT_DECISION:
            raise RuntimeError(f"fixture {fixture_seed} bag {bag} < {MIN_BAG_AT_DECISION}")
        search_seed = fixture_seed ^ SEARCH_RNG_XOR
        digest = position_digest(game)

        arms: dict[str, dict[str, Any]] = {}
        for label, inner in (
            ("control", "score"),
            ("treatment", "counter_score_min_top4"),
        ):
            first = run_arm(game, search_seed=search_seed, depth2_inner_eval=inner)
            second = run_arm(game, search_seed=search_seed, depth2_inner_eval=inner)
            if first["action_digest"] != second["action_digest"]:
                raise RuntimeError(
                    f"non-repeatable action fixture={fixture_seed} arm={label}"
                )
            arms[label] = first

        for arm in arms.values():
            if (
                arm["simulations"] != EXPECTED_SIMULATIONS
                or arm["depth2_trials_fallback_depth1"] != 0
                or arm["depth2_cap_hit"]
            ):
                work_ok = False

        control = arms["control"]
        treatment = arms["treatment"]
        if control["counter_score_min_top4_activations"] != 0:
            mechanism_ok = False

        control_regret, control_best = held_out_spread_regret(
            game, control["selected_move"], fixture_seed=fixture_seed
        )
        treatment_regret, treatment_best = held_out_spread_regret(
            game, treatment["selected_move"], fixture_seed=fixture_seed
        )
        regret_reduction = control_regret - treatment_regret
        regret_reductions.append(regret_reduction)

        wall_ratio = treatment["root_wall_seconds"] / max(
            control["root_wall_seconds"], 1e-9
        )
        cpu_ratio = treatment["root_cpu_seconds"] / max(
            control["root_cpu_seconds"], 1e-9
        )
        wall_ratios.append(wall_ratio)
        cpu_ratios.append(cpu_ratio)

        positions_out.append(
            {
                "fixture_seed": fixture_seed,
                "search_seed": search_seed,
                "position_digest": digest,
                "bag_count_at_decision": bag,
                "control_action_digest": control["action_digest"],
                "treatment_action_digest": treatment["action_digest"],
                "action_changed": control["action_digest"] != treatment["action_digest"],
                "control_move_legal": control["move_legal"],
                "treatment_move_legal": treatment["move_legal"],
                "control_root_wall_seconds": control["root_wall_seconds"],
                "treatment_root_wall_seconds": treatment["root_wall_seconds"],
                "control_root_cpu_seconds": control["root_cpu_seconds"],
                "treatment_root_cpu_seconds": treatment["root_cpu_seconds"],
                "root_wall_ratio": wall_ratio,
                "root_cpu_ratio": cpu_ratio,
                "control_held_out_spread_regret": control_regret,
                "treatment_held_out_spread_regret": treatment_regret,
                "held_out_spread_regret_reduction": regret_reduction,
                "held_out_best_spread_mean": control_best,
                "control_depth2_trials_full": control["depth2_trials_full"],
                "treatment_depth2_trials_full": treatment["depth2_trials_full"],
                "control_depth2_cap_hit": control["depth2_cap_hit"],
                "treatment_depth2_cap_hit": treatment["depth2_cap_hit"],
                "control_counter_score_min_top4_activations": control[
                    "counter_score_min_top4_activations"
                ],
                "treatment_counter_score_min_top4_activations": treatment[
                    "counter_score_min_top4_activations"
                ],
            }
        )
        write_process_status(
            {
                "experiment_id": EXPERIMENT_ID,
                "phase": "position_complete",
                "last_fixture_seed": fixture_seed,
                "positions_completed": len(positions_out),
                "positions_total": len(FIXTURE_SEEDS),
                "wall_seconds": time.perf_counter() - wall_started,
            }
        )

    action_changes = sum(1 for p in positions_out if p["action_changed"])
    counter_min_activation_positions = sum(
        1
        for p in positions_out
        if p["treatment_counter_score_min_top4_activations"] > 0
    )
    control_counter_min_zero = all(
        p["control_counter_score_min_top4_activations"] == 0 for p in positions_out
    )
    mean_regret_reduction = (
        statistics.mean(regret_reductions) if regret_reductions else float("nan")
    )
    geo_wall = geomean(wall_ratios)
    geo_cpu = geomean(cpu_ratios)
    worst_wall = max(wall_ratios) if wall_ratios else float("nan")

    gates = {
        "repeatable_actions_all_positions": True,
        "fixed_completed_work_all_arms": work_ok,
        "control_counter_score_min_zero_all_positions": control_counter_min_zero
        and mechanism_ok,
        "treatment_counter_score_min_activation_at_least_6_of_12": counter_min_activation_positions
        >= 6,
        "root_action_differs_at_least_3_of_12": action_changes >= 3,
        "mean_held_out_spread_regret_reduction_at_least_0p25": mean_regret_reduction
        >= 0.25,
        "wall_geomean_ratio_at_most_1p35": geo_wall <= 1.35,
        "wall_worst_ratio_at_most_2p0": worst_wall <= 2.0,
        "all_root_moves_legal": all(
            p["control_move_legal"] and p["treatment_move_legal"] for p in positions_out
        ),
    }
    gates["all_pass"] = all(gates.values())

    head, dirty = git_head_and_dirty()
    pyd = native_pyd_path()
    status = "GATES_PASSED" if gates["all_pass"] else "GATES_FAILED"
    payload = {
        "experiment_id": EXPERIMENT_ID,
        "status": status,
        "disclaimer": "local midbag development screen; held-out spread proxy; not Macondo strength",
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
            "expected_trials_full_per_arm": EXPECTED_TRIALS_FULL,
            **_court_kwargs(depth2_inner_eval="score"),
            "treatment_depth2_inner_eval": "counter_score_min_top4",
            "workers": 1,
        },
        "summary": {
            "positions": len(positions_out),
            "counter_score_min_activation_positions": counter_min_activation_positions,
            "action_change_count": action_changes,
            "mean_regret_reduction": mean_regret_reduction,
            "root_wall_geomean_ratio": geo_wall,
            "root_cpu_geomean_ratio": geo_cpu,
            "root_wall_worst_ratio": worst_wall,
        },
        "gates": gates,
        "positions": positions_out,
    }
    write_process_status(
        {
            "experiment_id": EXPERIMENT_ID,
            "phase": "execute_payload_ready",
            "status": status,
            "positions_completed": len(positions_out),
            "wall_seconds": time.perf_counter() - wall_started,
        }
    )
    return payload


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
        write_md(payload["summary"] | {"status": payload["status"]}, payload["gates"]),
        encoding="utf-8",
    )
    write_process_status(
        {
            "experiment_id": EXPERIMENT_ID,
            "phase": "execute_finished",
            "status": payload["status"],
            "profile_json": str(JSON_OUT.resolve()),
            "profile_md": str(MD_OUT.resolve()),
            "positions_completed": len(payload.get("positions", [])),
        }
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