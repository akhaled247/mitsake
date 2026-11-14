"""M559: bounded common-completion sensitivity for the M558 partial game."""
from __future__ import annotations

import hashlib
import importlib.metadata
import itertools
import json
import math
import sys
import time
from pathlib import Path

import numpy as np
from scipy.optimize import linprog

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
sys.path.insert(0, str(ROOT / "mitsake" / "scripts"))
from m555_zero_sum_subgame_solver import solve_matrix

SOURCE = EXP / "M-558_exact_terminal_leaf_audit.json"
TREE = EXP / "M-556_scrabble_signaling_tree.json"
PREREG = EXP / "M-559_partial_spread_payoff_sensitivity_preregistration.md"
OUT = EXP / "M-559_partial_spread_payoff_sensitivity.json"
FREEZE = EXP / "M-559_implementation_freeze.json"
TILE_REMAINING = 12
MAX_TILE_POINTS = 10
MAX_WORD_TILES = 15
MAX_MULTIPLIER = 3
BINGO = 50
PER_PLAY_BOUND = 8 * MAX_WORD_TILES * MAX_TILE_POINTS * MAX_MULTIPLIER**2 + BINGO
SPREAD_RADIUS = TILE_REMAINING * PER_PLAY_BOUND + 2 * TILE_REMAINING * MAX_TILE_POINTS


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_freeze() -> None:
    solver_path = ROOT / "mitsake" / "scripts" / "m555_zero_sum_subgame_solver.py"
    script_path = Path(__file__).resolve()
    files = [PREREG, script_path, solver_path, SOURCE, TREE]
    freeze = {
        "experiment_id": "M-559",
        "status": "PRE_RUN_FREEZE",
        "files": [{"path": str(p.relative_to(ROOT)), "sha256": sha256(p), "bytes": p.stat().st_size} for p in files],
        "runtime": {
            "python": sys.version.split()[0],
            "numpy": importlib.metadata.version("numpy"),
            "scipy": importlib.metadata.version("scipy"),
            "random_seed": None,
            "randomness_used": False,
        },
    }
    FREEZE.write_text(json.dumps(freeze, indent=2) + "\n", encoding="utf-8")


def equilibrium_marginal_interval(a: np.ndarray, value: float, indicator: np.ndarray) -> tuple[float, float, float]:
    """Extrema of a row-policy feature over maximin-optimal row strategies."""
    n = a.shape[0]
    # Keep the optimality constraints at a small, preregistered numerical tolerance.
    aub = -a.T
    bub = np.full(a.shape[1], -value + 1e-8)
    aeq = np.ones((1, n))
    beq = np.array([1.0])
    bounds = [(0.0, None)] * n
    extrema: list[float] = []
    guarantee_values: list[float] = []
    for sign in (1.0, -1.0):
        res = linprog(sign * indicator, A_ub=aub, b_ub=bub,
                      A_eq=aeq, b_eq=beq, bounds=bounds, method="highs")
        if not res.success:
            raise RuntimeError(f"optimal-strategy feature LP failed: {res.message}")
        p = res.x
        if abs(float(p.sum()) - 1.0) > 1e-7 or p.min() < -1e-8:
            raise AssertionError("invalid probability vector in optimal-strategy LP")
        guarantee = float(np.min(p @ a))
        if guarantee < value - 2e-7:
            raise AssertionError(("strategy below game value", guarantee, value))
        extrema.append(float(indicator @ p))
        guarantee_values.append(guarantee)
    return extrema[0], extrema[1], min(guarantee_values)


def main() -> None:
    started = time.perf_counter()
    write_freeze()
    source = json.loads(SOURCE.read_text(encoding="utf-8"))
    tree = json.loads(TREE.read_text(encoding="utf-8"))
    prereg_hash = sha256(PREREG)
    states = source["states"]
    if len(states) != 96 or source["states_reconstructed"] != 96:
        raise AssertionError("M558 must contain the frozen 96 states")

    tree_lookup = {}
    for world in tree["rack_worlds_detail"]:
        rack = world["root_rack"]
        for action in world["root_actions"]:
            for draw in action["draws"]:
                for reply in draw["replies"]:
                    key = (rack, action["move"], draw["draw"], reply["reply"].split()[0])
                    tree_lookup[key] = reply
    if len(tree_lookup) != 96:
        raise AssertionError(("M556 branch count", len(tree_lookup)))

    by_key = {}
    unknown_bounds = []
    for s in states:
        key = (s["root_rack"], s["root_action"], s["root_draw"], s["opponent_reply"])
        if key in by_key:
            raise AssertionError(("duplicate M558 key", key))
        if key not in tree_lookup:
            raise AssertionError(("missing M556 key", key))
        prior = tree_lookup[key]
        remaining_tiles = len(prior["root_rack_after"]) + len(prior["opponent_rack_after"])
        if remaining_tiles != TILE_REMAINING or prior["remaining_bag_count"] != 0:
            raise AssertionError(("bound invariant", key, remaining_tiles, prior["remaining_bag_count"]))
        if len(s["root_rack_before_continuation"]) != len(prior["root_rack_after"]):
            raise AssertionError(("root rack mismatch", key))
        current_spread = s["scores_before_root_continuation"][0] - s["scores_before_root_continuation"][1]
        if s["terminal_leaves"]:
            payoff = max(leaf["root_final_spread"] for leaf in s["terminal_leaves"])
            kind = "best_exact_immediate_go_out"
        else:
            payoff = None
            kind = "unknown_nonterminal"
            unknown_bounds.append((current_spread - SPREAD_RADIUS, current_spread + SPREAD_RADIUS))
        by_key[key] = {
            "probability": float(s["draw_probability"]),
            "payoff": payoff,
            "kind": kind,
            "current_spread": current_spread,
        }
    if len(by_key) != 96 or sum(v["kind"] == "best_exact_immediate_go_out" for v in by_key.values()) != 24:
        raise AssertionError("M558 mapping/terminal count mismatch")
    if len(unknown_bounds) != 72:
        raise AssertionError(("unknown leaf count", len(unknown_bounds)))

    types = sorted({s["root_rack"] for s in states})
    type_labels = {s["root_rack"]: s["rack_type"] for s in states}
    if len(types) != 12 or sum(type_labels[r] == "M" for r in types) != 6 or sum(type_labels[r] == "D" for r in types) != 6:
        raise AssertionError(("rack type coverage", types, type_labels))
    # The root observes its exact rack, so its contingent plan has one action per rack world.
    row_policies = list(itertools.product((0, 1), repeat=len(types)))
    col_policies = list(itertools.product(("N2", "14B"), repeat=2))
    rows = len(row_policies)
    scenarios = {
        "lower": min(lo for lo, _ in unknown_bounds),
        "midpoint": (min(lo for lo, _ in unknown_bounds) + max(hi for _, hi in unknown_bounds)) / 2.0,
        "upper": max(hi for _, hi in unknown_bounds),
    }
    results = {}
    for scenario, unknown_payoff in scenarios.items():
        a = np.zeros((rows, len(col_policies)), dtype=float)
        for i, row_policy in enumerate(row_policies):
            selected_action_by_type = {rack: ("8K" if bit == 0 else "H11") for rack, bit in zip(types, row_policy)}
            for j, col_policy in enumerate(col_policies):
                response_by_action = {"8K": col_policy[0], "H11": col_policy[1]}
                expected = 0.0
                for s in states:
                    rack = s["root_rack"]
                    action = selected_action_by_type[rack]
                    if s["root_action"] != action:
                        continue
                    if s["opponent_reply"] != response_by_action[action]:
                        continue
                    key = (s["root_rack"], s["root_action"], s["root_draw"], s["opponent_reply"])
                    branch = by_key[key]
                    payoff = branch["payoff"] if branch["payoff"] is not None else unknown_payoff
                    expected += (1.0 / 12.0) * branch["probability"] * payoff
                a[i, j] = expected

        game = solve_matrix(a.tolist())
        p = np.asarray(game["row_strategy"])
        q = np.asarray(game["column_strategy"])
        if abs(p.sum() - 1) > 1e-8 or abs(q.sum() - 1) > 1e-8 or p.min() < -1e-8 or q.min() < -1e-8:
            raise AssertionError((scenario, "strategy feasibility"))
        if game["duality_gap"] < -1e-8 or game["duality_gap"] > 1e-7:
            raise AssertionError((scenario, "duality gap", game["duality_gap"]))

        marginal_intervals = {}
        for idx, t in enumerate(types):
            feature = np.asarray([float(policy[idx] == 1) for policy in row_policies])
            low, high, guarantee = equilibrium_marginal_interval(a, game["row_lp_value"], feature)
            marginal_intervals[t] = {
                "source_rack_class": type_labels[t],
                "h11_probability_min": low,
                "h11_probability_max": high,
                "interval_width": high - low,
                "min_guarantee": guarantee,
            }
        results[scenario] = {
            "common_unknown_spread": unknown_payoff,
            "matrix_shape": list(a.shape),
            "row_guarantee": game["row_guarantee"],
            "column_cap": game["column_cap"],
            "duality_gap": game["duality_gap"],
            "row_strategy_mass": float(p.sum()),
            "column_strategy_mass": float(q.sum()),
            "rack_type_marginal_intervals": marginal_intervals,
        }

    separation = {}
    max_separation = 0.0
    for t in types:
        intervals = {name: result["rack_type_marginal_intervals"][t] for name, result in results.items()}
        distances = []
        for left, right in itertools.combinations(scenarios, 2):
            x, y = intervals[left], intervals[right]
            gap = max(0.0, x["h11_probability_min"] - y["h11_probability_max"],
                      y["h11_probability_min"] - x["h11_probability_max"])
            distances.append({"scenarios": [left, right], "interval_separation": gap})
            max_separation = max(max_separation, gap)
        separation[t] = {"intervals": intervals, "pairwise": distances}

    output = {
        "experiment_id": "M-559",
        "status": "PASS_BOUNDED_COMMON_COMPLETION_SENSITIVITY",
        "interpretation": "reduced partial-game diagnostic only; common-completion sensitivity does not establish arbitrary branchwise robustness or playing strength",
        "frozen_preregistration_sha256": prereg_hash,
        "input_sha256": {str(SOURCE.relative_to(ROOT)): sha256(SOURCE), str(TREE.relative_to(ROOT)): sha256(TREE)},
        "bound": {
            "remaining_tiles_verified_each_branch": TILE_REMAINING,
            "nonterminal_leaves": len(unknown_bounds),
            "per_play_score_bound": PER_PLAY_BOUND,
            "future_score_bound_per_player": TILE_REMAINING * PER_PLAY_BOUND,
            "endgame_spread_adjustment_bound": 2 * TILE_REMAINING * MAX_TILE_POINTS,
            "spread_radius": SPREAD_RADIUS,
            "unknown_leaf_interval_min": min(lo for lo, _ in unknown_bounds),
            "unknown_leaf_interval_max": max(hi for _, hi in unknown_bounds),
            "derivation": "12 tiles remain; <=12 scoring plays; each <= one main word plus seven cross-words (each <=15*10*3*3) and 50 bingo; endgame adjustment <=2*12*10",
        },
        "scenario_results": results,
        "type_interval_comparisons": separation,
        "max_separated_distance": max_separation,
        "material_sensitivity_at_0_05": max_separation >= 0.05,
        "elapsed_seconds": time.perf_counter() - started,
        "solver": "frozen M555 independent row-maximin and column-minimax scipy HiGHS LPs; additional LP extrema over all optimal row strategies",
    }
    OUT.write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()
