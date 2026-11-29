"""Synthetic information-set MCTS witness; isolated from the production agent."""
from __future__ import annotations

import json
import math
import random
import time
from dataclasses import dataclass
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
RESULT = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments" / "M-838_results.json"
SIMULATIONS = 10_000
REPLICATES = 32
UCB_C = math.sqrt(2.0)


@dataclass(frozen=True)
class GameSpec:
    name: str
    probability_h1: float
    reveal_h: bool
    exit_value: float = 0.25


SPECS = (
    GameSpec("ambiguous_balanced", 0.5, False),
    GameSpec("ambiguous_skewed", 0.75, False),
    GameSpec("revealed_balanced", 0.5, True),
)


def exact_shared_values(spec: GameSpec) -> dict[str, float]:
    p = spec.probability_h1
    guess_value = max(2.0 * p - 1.0, 1.0 - 2.0 * p)
    if spec.reveal_h:
        guess_value = 1.0
    return {"EXIT": spec.exit_value, "CONTINUE": guess_value}


def _select_ucb(counts: dict[str, int], totals: dict[str, float], parent_n: int) -> str:
    for action in ("EXIT", "CONTINUE") if "EXIT" in counts else ("0", "1"):
        if counts[action] == 0:
            return action
    log_parent = math.log(max(parent_n, 1))
    return max(counts, key=lambda a: (
        totals[a] / counts[a] + UCB_C * math.sqrt(log_parent / counts[a]),
        -(("EXIT", "CONTINUE").index(a) if a in ("EXIT", "CONTINUE") else ("0", "1").index(a)),
    ))


def run_search(spec: GameSpec, *, seed: int, simulations: int = SIMULATIONS,
               determinize: bool = False) -> dict:
    if simulations < 2 or not 0.0 <= spec.probability_h1 <= 1.0:
        raise ValueError("invalid simulation count or hidden-state prior")
    rng = random.Random(seed)
    root_n = {"EXIT": 0, "CONTINUE": 0}
    root_w = {"EXIT": 0.0, "CONTINUE": 0.0}
    info_n: dict[object, dict[str, int]] = {}
    info_w: dict[object, dict[str, float]] = {}
    for _ in range(simulations):
        hidden = int(rng.random() < spec.probability_h1)
        root_action = _select_ucb(root_n, root_w, sum(root_n.values()))
        if root_action == "EXIT":
            reward = spec.exit_value
        else:
            info_key = ("guess", hidden if spec.reveal_h or determinize else None)
            counts = info_n.setdefault(info_key, {"0": 0, "1": 0})
            totals = info_w.setdefault(info_key, {"0": 0.0, "1": 0.0})
            guess = _select_ucb(counts, totals, sum(counts.values()))
            reward = 1.0 if int(guess) == hidden else -1.0
            counts[guess] += 1
            totals[guess] += reward
        root_n[root_action] += 1
        root_w[root_action] += reward
    root_means = {action: root_w[action] / root_n[action] if root_n[action] else float("nan")
                  for action in root_n}
    action_order = ("EXIT", "CONTINUE")
    selected = max(action_order, key=lambda a: (root_means[a], -action_order.index(a)))
    return {
        "selected_action": selected,
        "root_visits": root_n,
        "root_mean_values": root_means,
        "information_node_keys": [list(key) for key in sorted(info_n, key=str)],
        "information_node_visits": {str(key): value for key, value in info_n.items()},
        "finite": all(math.isfinite(value) for value in root_means.values()),
    }


def _summary(spec: GameSpec, determinize: bool) -> dict:
    exact = exact_shared_values(spec)
    optimal = max(("EXIT", "CONTINUE"), key=lambda a: (exact[a], -("EXIT", "CONTINUE").index(a)))
    rows = []
    for replicate in range(REPLICATES):
        seed = 8380000 + (0 if determinize else 1000) + replicate
        rows.append(run_search(spec, seed=seed, determinize=determinize))
    hits = sum(row["selected_action"] == optimal for row in rows)
    return {
        "condition": spec.name,
        "algorithm": "determinization" if determinize else "ismcts_shared_information_nodes",
        "exact_shared_values": exact,
        "exact_optimal_action": optimal,
        "replicates": REPLICATES,
        "simulations_per_replicate": SIMULATIONS,
        "correct_action_count": hits,
        "correct_action_rate": hits / REPLICATES,
        "information_node_key_counts": sorted({len(row["information_node_keys"]) for row in rows}),
        "all_values_finite": all(row["finite"] for row in rows),
        "replicate_rows": rows,
    }


def main() -> None:
    if RESULT.exists():
        raise FileExistsError("M838 output exists; refusing to rerun frozen synthetic seeds")
    started = time.perf_counter()
    rows = []
    for spec in SPECS:
        rows.append(_summary(spec, determinize=False))
    rows.append(_summary(SPECS[0], determinize=True))
    lookup = {(row["condition"], row["algorithm"]): row for row in rows}
    gates = {
        "balanced_ismcts_ge_30_of_32": lookup[("ambiguous_balanced", "ismcts_shared_information_nodes")]["correct_action_count"] >= 30,
        "balanced_determinization_ge_30_of_32": lookup[("ambiguous_balanced", "determinization")]["correct_action_count"] >= 30,
        "skewed_ismcts_ge_30_of_32": lookup[("ambiguous_skewed", "ismcts_shared_information_nodes")]["correct_action_count"] >= 30,
        "revealed_ismcts_ge_30_of_32": lookup[("revealed_balanced", "ismcts_shared_information_nodes")]["correct_action_count"] >= 30,
        "finite_values": all(row["all_values_finite"] for row in rows),
        "ambiguous_ismcts_single_guess_node": lookup[("ambiguous_balanced", "ismcts_shared_information_nodes")]["information_node_key_counts"] == [1],
        "determinization_separates_hidden_nodes": lookup[("ambiguous_balanced", "determinization")]["information_node_key_counts"] == [2],
    }
    output = {
        "experiment_id": "M-838",
        "status": "COMPLETED_SYNTHETIC",
        "rows": rows,
        "gates": gates,
        "all_gates_pass": all(gates.values()),
        "elapsed_seconds": time.perf_counter() - started,
        "interpretation": "Synthetic information-set strategy-fusion diagnostic only; no Scrabble strength inference.",
    }
    RESULT.write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": output["status"], "gates": gates,
                      "all_gates_pass": output["all_gates_pass"],
                      "elapsed_seconds": output["elapsed_seconds"]}, indent=2))


if __name__ == "__main__":
    main()
