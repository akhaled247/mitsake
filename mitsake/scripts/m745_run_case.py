"""Execute one isolated M745 synthetic case and emit one JSON record."""
from __future__ import annotations

import json
import sys
import time

from scrabble_engine.m742_subgame import compile_game, solve
from scrabble_engine.m745_double_oracle import solve_restricted_double_oracle
from scrabble_engine.m745_double_oracle import _edge_count
from scrabble_engine.m745_fixtures import make_case


def main() -> None:
    index = int(sys.argv[1])
    root = make_case(index)
    started = time.perf_counter()
    baseline = solve(root)
    baseline_seconds = time.perf_counter() - started
    full = compile_game(root)
    baseline_edge_expansions = 2 * _edge_count(root)
    treatment = solve_restricted_double_oracle(root)
    print(json.dumps({
        "index": index,
        "stratum": "sparse" if index < 60 else "dense_noisy",
        "baseline_value": baseline["value"],
        "treatment_value": treatment["value"],
        "value_abs_error": abs(baseline["value"] - treatment["value"]),
        "exploitability_gap": treatment["exploitability_gap"],
        "iterations": treatment["iterations"],
        "full_terminal_paths": full.terminal_paths,
        "full_matrix_shape": list(full.payoff.shape),
        "full_matrix_entries": int(full.payoff.size),
        "restricted_matrix_shape": treatment["restricted_matrix_shape"],
        "restricted_matrix_entries": treatment["restricted_matrix_entries"],
        "peak_restricted_matrix_entries": treatment["peak_restricted_matrix_entries"],
        "terminal_path_traversals": treatment["terminal_path_traversals"],
        "baseline_edge_expansions": baseline_edge_expansions,
        "treatment_edge_expansions": treatment["edge_expansions"],
        "edge_expansion_ratio": treatment["edge_expansions"] / baseline_edge_expansions,
        "baseline_seconds": baseline_seconds,
        "treatment_seconds": treatment["elapsed_seconds"],
    }, sort_keys=True))


if __name__ == "__main__":
    main()
