"""M-1003 local depth-2 equity_select vs score screen (seedless)."""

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
PREREG = EXP / "M-1003_depth2_equity_select_local_screen_preregistration.md"
JSON_OUT = EXP / "M-1003_profile.json"
MD_OUT = EXP / "M-1003_profile.md"
LEXICON_PATH = PACKAGE / "lexicons" / "nwl23.txt"

EXPERIMENT_ID = "M-1003"
FIXTURE_SEEDS = tuple(100310007 + 10 * i for i in range(12))
SEARCH_RNG_XOR = 0x1003A000
GREEDY_PLIES = 4
MIN_BAG_AT_DECISION = 7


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
    for seed in FIXTURE_SEEDS:
        s = str(seed)
        if s.startswith("100110") or s.startswith("100210") or s.startswith("9981") or s.startswith("9971"):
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


def _agent_kwargs(*, depth2_inner_eval: str) -> dict[str, Any]:
    return {
        "candidates": 12,
        "trials": 64,
        "rollout_depth": 2,
        "rollout_depth_ms_cap": 6000.0,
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
        "opponent_rack_model": "uniform",
        "decision_trace": True,
    }


def static_equity_regret(view, move) -> tuple[float, float]:
    from scrabble_engine.evaluate import equity

    lex = view.lexicon.name
    best = float("-inf")
    trace = getattr(move, "_trace_pool", None)
    candidates = trace if trace is not None else [move]
    for cand in candidates:
        val = equity(view.board, view.rack, cand, lexicon_name=lex)
        if val > best:
            best = val
    selected = equity(view.board, view.rack, move, lexicon_name=lex)
    return best - selected, best


def run_arm(game, *, search_seed: int, depth2_inner_eval: str) -> dict[str, Any]:
    from scrabble_engine.agents import SearchAgent
    from scrabble_engine.evaluate import equity
    from scrabble_engine.moves import notation
    import copy

    os.environ["SCRABBLE_ENGINE"] = "rust"
    agent = SearchAgent(seed=search_seed, **_agent_kwargs(depth2_inner_eval=depth2_inner_eval))
    view = game.public_view(game.turn)
    proc_start = time.process_time()
    wall_start = time.perf_counter()
    move = agent.choose(view)
    wall = time.perf_counter() - wall_start
    cpu = time.process_time() - proc_start
    stats = agent.last_stats
    if stats is None:
        raise RuntimeError("missing SearchStats")
    clone = copy.deepcopy(game)
    try:
        clone.apply(move)
        legal = True
    except Exception:
        legal = False

    pool_equities: list[float] = []
    trace = agent.last_decision_trace
    if trace is not None:
        for cand in trace.candidates:
            pool_equities.append(cand.equity)
    if pool_equities:
        best_eq = max(pool_equities)
    else:
        best_eq = equity(view.board, view.rack, move, lexicon_name=view.lexicon.name)
    sel_eq = equity(view.board, view.rack, move, lexicon_name=view.lexicon.name)
    regret = best_eq - sel_eq

    return {
        "action_digest": action_digest(move),
        "move_notation": notation(view.board, move),
        "root_wall_seconds": wall,
        "root_cpu_seconds": cpu,
        "move_legal": legal,
        "static_equity_regret": regret,
        "pool_best_static_equity": best_eq,
        "selected_static_equity": sel_eq,
        "depth2_trials_full": int(getattr(stats, "depth2_trials_full", 0)),
        "simulations": int(getattr(stats, "simulations", 0)),
    }


def geomean(values: list[float]) -> float:
    if not values:
        return float("nan")
    return math.exp(statistics.mean(math.log(v) for v in values if v > 0))


def write_md(summary: dict[str, Any], gates: dict[str, bool]) -> str:
    lines = [
        f"# {EXPERIMENT_ID} — depth-2 equity_select local screen",
        "",
        f"**Status:** {summary.get('status', 'UNKNOWN')}",
        "",
        summary.get("disclaimer", ""),
        "",
        "## Summary",
        "",
        f"- Positions: {summary.get('positions', 0)}",
        f"- Action changes: {summary.get('action_change_count', 0)}",
        f"- Mean paired regret reduction (control−treatment): {summary.get('mean_regret_reduction')}",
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
    wall_ratios: list[float] = []
    cpu_ratios: list[float] = []
    regret_reductions: list[float] = []

    for fixture_seed in FIXTURE_SEEDS:
        game = fixture_game(lex, fixture_seed)
        bag = len(game.bag)
        if bag < MIN_BAG_AT_DECISION:
            raise RuntimeError(f"fixture {fixture_seed} bag {bag} < {MIN_BAG_AT_DECISION}")
        search_seed = fixture_seed ^ SEARCH_RNG_XOR
        digest = position_digest(game)

        arms: dict[str, dict[str, Any]] = {}
        for inner in ("score", "equity_select"):
            first = run_arm(game, search_seed=search_seed, depth2_inner_eval=inner)
            second = run_arm(game, search_seed=search_seed, depth2_inner_eval=inner)
            if first["action_digest"] != second["action_digest"]:
                raise RuntimeError(f"non-repeatable action fixture={fixture_seed} arm={inner}")
            arms[inner] = first

        control = arms["score"]
        treatment = arms["equity_select"]
        ratio = treatment["root_wall_seconds"] / max(control["root_wall_seconds"], 1e-9)
        cpu_ratio = treatment["root_cpu_seconds"] / max(control["root_cpu_seconds"], 1e-9)
        wall_ratios.append(ratio)
        cpu_ratios.append(cpu_ratio)
        regret_reductions.append(
            control["static_equity_regret"] - treatment["static_equity_regret"]
        )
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
                "root_wall_ratio": ratio,
                "control_static_equity_regret": control["static_equity_regret"],
                "treatment_static_equity_regret": treatment["static_equity_regret"],
                "paired_regret_reduction": regret_reductions[-1],
                "control_depth2_trials_full": control["depth2_trials_full"],
                "treatment_depth2_trials_full": treatment["depth2_trials_full"],
                "control_simulations": control["simulations"],
                "treatment_simulations": treatment["simulations"],
            }
        )

    action_changes = sum(1 for p in positions_out if p["action_changed"])
    geo = geomean(wall_ratios)
    worst = max(wall_ratios) if wall_ratios else float("nan")
    mean_regret_reduction = statistics.mean(regret_reductions) if regret_reductions else float("nan")

    gates = {
        "repeatable_actions_all_positions": True,
        "root_action_differs_at_least_3_of_12": action_changes >= 3,
        "mean_regret_reduction_at_least_0p25": mean_regret_reduction >= 0.25,
        "wall_geomean_ratio_at_most_1p35": geo <= 1.35,
        "wall_worst_ratio_at_most_2p0": worst <= 2.0,
        "all_root_moves_legal": all(
            p["control_move_legal"] and p["treatment_move_legal"] for p in positions_out
        ),
        "matched_depth2_trials_full_per_position": all(
            p["control_depth2_trials_full"] == p["treatment_depth2_trials_full"]
            for p in positions_out
        ),
        "simulations_768_per_arm": all(
            p["control_simulations"] == 768 and p["treatment_simulations"] == 768
            for p in positions_out
        ),
    }
    gates["all_pass"] = all(gates.values())

    head, dirty = git_head_and_dirty()
    pyd = native_pyd_path()
    status = "GATES_PASSED" if gates["all_pass"] else "GATES_FAILED"
    payload = {
        "experiment_id": EXPERIMENT_ID,
        "status": status,
        "disclaimer": "local midbag proxy; static-equity regret vs traced union pool; not Macondo strength",
        "host": platform.platform(),
        "lexicon_path": str(LEXICON_PATH.resolve()),
        "worktree_head": head,
        "worktree_dirty": dirty,
        "isolated_native_pyd_sha256": sha256_file(pyd) if pyd else None,
        "court": {
            "greedy_plies": GREEDY_PLIES,
            "fixture_seeds": list(FIXTURE_SEEDS),
            "search_rng_xor": SEARCH_RNG_XOR,
            **_agent_kwargs(depth2_inner_eval="score"),
            "workers": 1,
        },
        "summary": {
            "positions": len(positions_out),
            "action_change_count": action_changes,
            "mean_regret_reduction": mean_regret_reduction,
            "root_wall_geomean_ratio": geo,
            "root_wall_worst_ratio": worst,
            "root_cpu_geomean_ratio": geomean(cpu_ratios),
        },
        "gates": gates,
        "positions": positions_out,
    }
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
    print(json.dumps(payload["summary"] | {"status": payload["status"], "gates": payload["gates"]}, indent=2))
    return 0 if payload["gates"]["all_pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())