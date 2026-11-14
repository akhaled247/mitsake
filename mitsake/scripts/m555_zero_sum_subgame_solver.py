"""M555: frozen feasibility study for small zero-sum matrix subgames."""
from __future__ import annotations

import itertools
import json
import time
from pathlib import Path

import numpy as np
from scipy.optimize import linprog


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments" / "M-555_zero_sum_subgame_solver.json"


def solve_matrix(payoff: list[list[float]]) -> dict:
    """Return row maximin and column minimax LP solutions, independently."""
    a = np.asarray(payoff, dtype=float)
    if a.ndim != 2 or min(a.shape) < 1 or not np.isfinite(a).all():
        raise ValueError("payoff must be a finite, nonempty rectangular matrix")
    rows, cols = a.shape

    # Row LP: maximize v subject to A.T p >= v and sum(p)=1.
    c_row = np.zeros(rows + 1)
    c_row[-1] = -1.0
    aub_row = np.column_stack((-a.T, np.ones(cols)))
    row_result = linprog(
        c_row,
        A_ub=aub_row,
        b_ub=np.zeros(cols),
        A_eq=[[*([1.0] * rows), 0.0]],
        b_eq=[1.0],
        bounds=[(0.0, None)] * rows + [(None, None)],
        method="highs",
    )
    if not row_result.success:
        raise RuntimeError(f"row LP failed: {row_result.message}")

    # Column LP: minimize w subject to A q <= w and sum(q)=1.
    c_col = np.zeros(cols + 1)
    c_col[-1] = 1.0
    aub_col = np.column_stack((a, -np.ones(rows)))
    col_result = linprog(
        c_col,
        A_ub=aub_col,
        b_ub=np.zeros(rows),
        A_eq=[[*([1.0] * cols), 0.0]],
        b_eq=[1.0],
        bounds=[(0.0, None)] * cols + [(None, None)],
        method="highs",
    )
    if not col_result.success:
        raise RuntimeError(f"column LP failed: {col_result.message}")

    p = row_result.x[:rows]
    q = col_result.x[:cols]
    row_value = float(np.min(p @ a))
    col_value = float(np.max(a @ q))
    return {
        "row_strategy": p.tolist(),
        "column_strategy": q.tolist(),
        "row_lp_value": float(row_result.x[-1]),
        "column_lp_value": float(col_result.x[-1]),
        "row_guarantee": row_value,
        "column_cap": col_value,
        "duality_gap": col_value - row_value,
        "shape": [rows, cols],
    }


def support_oracle(payoff: list[list[float]], tol: float = 1e-8) -> float:
    """Independent small-game oracle by enumerating equal-size supports."""
    a = np.asarray(payoff, dtype=float)
    m, n = a.shape
    for k in range(1, min(m, n) + 1):
        for rs in itertools.combinations(range(m), k):
            for cs in itertools.combinations(range(n), k):
                sub = a[np.ix_(rs, cs)]
                # Solve A.T p = v and sum(p)=1.
                mat_p = np.block([
                    [sub.T, -np.ones((k, 1))],
                    [np.ones((1, k)), np.zeros((1, 1))],
                ])
                rhs = np.r_[np.zeros(k), 1.0]
                # Solve A q = v and sum(q)=1.
                mat_q = np.block([
                    [sub, -np.ones((k, 1))],
                    [np.ones((1, k)), np.zeros((1, 1))],
                ])
                try:
                    xp = np.linalg.solve(mat_p, rhs)
                    xq = np.linalg.solve(mat_q, rhs)
                except np.linalg.LinAlgError:
                    continue
                p, vp = xp[:k], xp[-1]
                q, vq = xq[:k], xq[-1]
                if min(p.min(), q.min()) < -tol or abs(vp - vq) > tol:
                    continue
                full_p = np.zeros(m)
                full_q = np.zeros(n)
                full_p[list(rs)] = p
                full_q[list(cs)] = q
                guarantee = float(np.min(full_p @ a))
                cap = float(np.max(a @ full_q))
                if abs(guarantee - cap) <= tol and abs(guarantee - vp) <= tol:
                    return (guarantee + cap) / 2.0
    raise ValueError("no nondegenerate equal-size support found")


def main() -> None:
    started = time.perf_counter()
    fixtures = [
        {
            "name": "M554_signaling",
            "matrix": [[0, -1], [-1, 1]],
            "value": -1 / 3,
            "strategy": [2 / 3, 1 / 3],
        },
        {
            "name": "matching_pennies",
            "matrix": [[1, -1], [-1, 1]],
            "value": 0,
            "strategy": [0.5, 0.5],
        },
        {
            "name": "rock_paper_scissors",
            "matrix": [[0, -1, 1], [1, 0, -1], [-1, 1, 0]],
            "value": 0,
            "strategy": [1 / 3, 1 / 3, 1 / 3],
        },
        {
            "name": "dominated_row",
            "matrix": [[1, 1], [0, 0], [2, 2]],
            "value": 2,
            "strategy": [0, 0, 1],
        },
        {
            "name": "rectangular_known_value",
            "matrix": [[0, 2, 1], [2, 0, 1]],
            "value": 1,
            "strategy": [0.5, 0.5],
        },
    ]
    fixture_results = []
    for fixture in fixtures:
        result = solve_matrix(fixture["matrix"])
        p = np.asarray(result["row_strategy"])
        if abs(result["row_guarantee"] - fixture["value"]) > 1e-8:
            raise AssertionError((fixture["name"], "value", result))
        if abs(result["duality_gap"]) > 1e-8:
            raise AssertionError((fixture["name"], "gap", result))
        if fixture["name"] in {"M554_signaling", "matching_pennies", "rock_paper_scissors"}:
            if not np.allclose(p, fixture["strategy"], atol=1e-8):
                raise AssertionError((fixture["name"], "strategy", result))
        if fixture["name"] == "M554_signaling":
            if abs(p[0] - 2 / 3) > 1e-9:
                raise AssertionError(("M554 root probability", result))
        fixture_results.append({"name": fixture["name"], **result})

    rng = np.random.default_rng(555)
    random_results = []
    for idx in range(100):
        m = int(rng.integers(2, 7))
        n = int(rng.integers(2, 6))
        matrix = rng.integers(-9, 10, size=(m, n)).tolist()
        result = solve_matrix(matrix)
        p = np.asarray(result["row_strategy"])
        q = np.asarray(result["column_strategy"])
        if abs(p.sum() - 1) > 1e-8 or abs(q.sum() - 1) > 1e-8:
            raise AssertionError((idx, "probability mass", result))
        if p.min() < -1e-8 or q.min() < -1e-8:
            raise AssertionError((idx, "negative probability", result))
        if not np.isfinite([result["row_guarantee"], result["column_cap"]]).all():
            raise AssertionError((idx, "nonfinite value", result))
        if result["duality_gap"] < -1e-8 or result["duality_gap"] > 1e-8:
            raise AssertionError((idx, "duality gap", result))
        oracle_value = None
        if m <= 4 and n <= 4:
            try:
                oracle_value = support_oracle(matrix)
            except ValueError:  # degenerate / unequal support; LP duality remains the oracle
                pass
            if oracle_value is not None and abs(oracle_value - result["row_guarantee"]) > 1e-8:
                raise AssertionError((idx, "support oracle mismatch", result, oracle_value))
        random_results.append({
            "index": idx,
            "shape": [m, n],
            "row_guarantee": result["row_guarantee"],
            "column_cap": result["column_cap"],
            "duality_gap": result["duality_gap"],
            "support_oracle_value": oracle_value,
        })

    output = {
        "experiment_id": "M-555",
        "status": "PASS_MATRIX_SUBGAME_SOLVER_FEASIBILITY",
        "solver": "independent row-maximin and column-minimax scipy HiGHS LPs",
        "fixtures_passed": len(fixture_results),
        "seed": 555,
        "random_games_passed": len(random_results),
        "random_games_support_oracle_checked": sum(x["support_oracle_value"] is not None for x in random_results),
        "max_duality_gap": max(x["duality_gap"] for x in random_results),
        "elapsed_seconds": time.perf_counter() - started,
        "fixtures": fixture_results,
        "random_games": random_results,
        "interpretation": "matrix-game primitive only; no Scrabble subgame compilation or playing-strength evidence",
    }
    OUT.write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in output.items() if k != "random_games"}, indent=2))


if __name__ == "__main__":
    main()
