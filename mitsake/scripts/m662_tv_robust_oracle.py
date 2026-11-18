"""Compare the M662 exact TV-ball optimizer with an independent LP oracle."""

from __future__ import annotations

import argparse
import json
import random
import sys
import time
from pathlib import Path

from scipy.optimize import linprog

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from scrabble_engine.opponent_model_choice import score_root_actions_tv_robust


def lp_lower_value(payoffs: tuple[float, ...], prior: tuple[float, ...], delta: float) -> float:
    """Minimize utility over q in the TV ball using q and abs-deviation vars."""
    from scipy.optimize import linprog

    count = len(prior)
    # Variables are q[0:count], deviation[0:count].
    objective = list(payoffs) + [0.0] * count
    upper_rows: list[list[float]] = []
    upper_rhs: list[float] = []
    for index, probability in enumerate(prior):
        row = [0.0] * (2 * count)
        row[index] = 1.0
        row[count + index] = -1.0
        upper_rows.append(row)
        upper_rhs.append(probability)

        row = [0.0] * (2 * count)
        row[index] = -1.0
        row[count + index] = -1.0
        upper_rows.append(row)
        upper_rhs.append(-probability)

    row = [0.0] * (2 * count)
    row[count:] = [1.0] * count
    upper_rows.append(row)
    upper_rhs.append(2.0 * delta)

    equality = [[1.0] * count + [0.0] * count]
    result = linprog(
        objective,
        A_ub=upper_rows,
        b_ub=upper_rhs,
        A_eq=equality,
        b_eq=[1.0],
        bounds=[(0.0, 1.0)] * count + [(0.0, None)] * count,
        method="highs",
    )
    if not result.success:
        raise RuntimeError(f"LP oracle failed: {result.message}")
    return float(result.fun)


def run(timeout_seconds: float) -> dict[str, object]:
    rng = random.Random(662001)
    deadline = time.monotonic() + timeout_seconds
    radii = (0.0, 0.10, 0.25, 0.50, 1.0)
    comparisons = 0
    max_error = 0.0
    max_case: dict[str, object] | None = None
    first_row_errors: list[float] = []
    table_count = 120

    for table_index in range(table_count):
        if time.monotonic() >= deadline:
            raise TimeoutError(f"M662 oracle exceeded {timeout_seconds:.1f}s hard cap")
        model_count = rng.randint(2, 5)
        action_count = 6
        raw_weights = tuple(rng.randint(1, 20) for _ in range(model_count))
        weight_total = sum(raw_weights)
        prior = tuple(weight / weight_total for weight in raw_weights)
        table = tuple(
            tuple(float(rng.randint(-200, 200)) for _ in range(model_count))
            for _ in range(action_count)
        )

        for delta in radii:
            _, scores = score_root_actions_tv_robust(
                table, model_weights=raw_weights, delta=delta
            )
            for action_index, payoffs in enumerate(table):
                expected = lp_lower_value(payoffs, prior, delta)
                error = abs(scores[action_index] - expected)
                comparisons += 1
                if action_index == 0:
                    first_row_errors.append(error)
                if error > max_error:
                    max_error = error
                    max_case = {
                        "table": table_index,
                        "delta": delta,
                        "action": action_index,
                        "raw_weights": raw_weights,
                        "payoffs": payoffs,
                        "implementation": scores[action_index],
                        "lp": expected,
                    }

    return {
        "experiment": "M662",
        "seed": 662001,
        "tables": table_count,
        "radii": radii,
        "comparison_count": comparisons,
        "max_abs_error": max_error,
        "max_error_case": max_case,
        "mean_first_action_error": sum(first_row_errors) / len(first_row_errors),
        "passed": comparisons == 3600 and max_error <= 1e-7,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--timeout-seconds", type=float, default=300.0)
    args = parser.parse_args()
    start = time.perf_counter()
    result = run(args.timeout_seconds)
    elapsed = time.perf_counter() - start
    result["elapsed_seconds"] = elapsed
    result["timeout_seconds"] = args.timeout_seconds
    result["within_timeout"] = elapsed <= args.timeout_seconds
    result["passed"] = bool(result["passed"] and result["within_timeout"])
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
