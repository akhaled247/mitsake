"""Exploratory M653 replay of a game-level budget ledger on M649 timings."""

from __future__ import annotations

import json
import statistics
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))

from scrabble_engine.game_search_budget import GameSearchBudget


VAULT = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
INPUTS = (
    VAULT / "M-649_control_panel.jsonl",
    VAULT / "M-649_treatment_panel.jsonl",
)
OUTPUT = VAULT / "M-653_game_budget_replay.json"
BASE_MS = 1200.0
HARD_CAP_MS = 6000.0


def load_search_decisions(paths: tuple[Path, ...]) -> dict[str, list[dict]]:
    games: dict[str, list[dict]] = defaultdict(list)
    for path in paths:
        with path.open(encoding="utf-8") as stream:
            for line_number, line in enumerate(stream, 1):
                row = json.loads(line)
                if int(row["player"]) != int(row["search_seat"]):
                    continue
                if row.get("agent_id") != "search":
                    raise ValueError(
                        f"unexpected search-seat agent in {path.name}:{line_number}"
                    )
                key = f"{path.stem}:{row['seed']}:{row['game_index']}"
                games[key].append(row)
    return games


def replay(rows: list[dict]) -> dict:
    rows.sort(key=lambda row: int(row["turn_index"]))
    ledger = GameSearchBudget(BASE_MS, HARD_CAP_MS)
    requested_caps: list[float] = []
    actual_times: list[float] = []
    zero_caps = 0
    over_cap = 0
    max_overrun = 0.0
    consecutive_zero = 0
    max_consecutive_zero = 0
    for row in rows:
        ticket = ledger.begin_decision()
        elapsed = float(row["decision_elapsed_ms"])
        requested_caps.append(ticket.cap_ms)
        actual_times.append(elapsed)
        zero_caps += int(ticket.cap_ms <= 0.0)
        consecutive_zero = consecutive_zero + 1 if ticket.cap_ms <= 0.0 else 0
        max_consecutive_zero = max(max_consecutive_zero, consecutive_zero)
        overrun = max(0.0, elapsed - ticket.cap_ms)
        over_cap += int(overrun > 0.0)
        max_overrun = max(max_overrun, overrun)
        ledger.finish_decision(elapsed)
    ledger.assert_conserved()
    return {
        "decisions": ledger.decisions,
        "credited_ms": round(ledger.decisions * BASE_MS, 6),
        "charged_full_decision_wall_ms": round(ledger.charged_ms, 6),
        "final_bank_ms": round(ledger.balance_ms, 6),
        "mean_requested_cap_ms": round(statistics.mean(requested_caps), 6),
        "median_observed_decision_wall_ms": round(statistics.median(actual_times), 6),
        "zero_cap_decisions": zero_caps,
        "max_consecutive_zero_cap_decisions": max_consecutive_zero,
        "observed_wall_above_requested_cap_decisions": over_cap,
        "maximum_observed_wall_over_requested_cap_ms": round(max_overrun, 6),
        "max_requested_cap_ms": round(max(requested_caps), 6),
        "accounting_conserved": True,
    }


def main() -> None:
    games = load_search_decisions(INPUTS)
    if len(games) != 20:
        raise RuntimeError(f"expected 20 frozen M649 games, found {len(games)}")
    results = {key: replay(rows) for key, rows in sorted(games.items())}
    payload = {
        "experiment_id": "M-653",
        "scope": "exploratory resource replay only; no outcome or strength analysis",
        "inputs": [str(path.relative_to(ROOT)) for path in INPUTS],
        "per_turn_credit_ms": BASE_MS,
        "hard_per_turn_cap_ms": HARD_CAP_MS,
        "charged_interval": "full recorded decision_elapsed_ms for the search player's turns",
        "games": results,
    }
    OUTPUT.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    decisions = [result["decisions"] for result in results.values()]
    print(json.dumps({
        "output": str(OUTPUT.relative_to(ROOT)),
        "games": len(results),
        "decisions": sum(decisions),
        "total_zero_cap_decisions": sum(r["zero_cap_decisions"] for r in results.values()),
        "games_with_zero_cap": sum(r["zero_cap_decisions"] > 0 for r in results.values()),
        "max_consecutive_zero_cap": max(
            r["max_consecutive_zero_cap_decisions"] for r in results.values()
        ),
        "games_with_wall_over_cap": sum(
            r["observed_wall_above_requested_cap_decisions"] > 0
            for r in results.values()
        ),
        "max_wall_over_cap_ms": max(
            r["maximum_observed_wall_over_requested_cap_ms"]
            for r in results.values()
        ),
        "accounting_conserved_all_games": all(
            r["accounting_conserved"] for r in results.values()
        ),
    }, indent=2))


if __name__ == "__main__":
    main()
