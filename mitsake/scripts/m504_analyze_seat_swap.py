"""Preregistered M504 paired seat-swap analysis over both telemetry segments."""

from __future__ import annotations

import json
import statistics
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
VAULT = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
FIRST = VAULT / "M-504_turns.jsonl"
SECOND = VAULT / "M-504_continuation_turns.jsonl"
OUT_JSON = VAULT / "M-504_results.json"
OUT_MD = VAULT / "M-504_seat_swap_diagnostic_results.md"
T_CRIT_DF99 = 1.9842169515


def interval(values: list[float]) -> dict[str, float]:
    mean = statistics.mean(values)
    se = statistics.stdev(values) / (len(values) ** 0.5)
    return {"mean": mean, "se": se, "ci95": [mean - T_CRIT_DF99 * se, mean + T_CRIT_DF99 * se]}


def main() -> None:
    rows: list[dict] = []
    for path in (FIRST, SECOND):
        rows.extend(json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line)

    grouped: dict[tuple[int, int], list[dict]] = defaultdict(list)
    for row in rows:
        if row.get("experiment_id") != "M-504":
            raise ValueError("unexpected experiment id in telemetry")
        grouped[(int(row["seed"]), int(row["game_index"]) % 2)].append(row)

    expected = {(seed, i) for seed in range(20269078, 20269178) for i in (0, 1)}
    if set(grouped) != expected:
        raise ValueError(f"game coverage mismatch: missing={len(expected-set(grouped))}, extra={len(set(grouped)-expected)}")

    games: dict[tuple[int, int], dict] = {}
    for key, events in grouped.items():
        events.sort(key=lambda x: int(x["turn_index"]))
        last = events[-1]
        if not last.get("game_over"):
            raise ValueError(f"nonterminal game {key}")
        seat = int(last["search_seat"])
        scores = last["scores_after"]
        spread = int(scores[seat]) - int(scores[1 - seat])
        games[key] = {"seed": key[0], "game_index": key[1], "search_seat": seat, "spread_search": spread, "terminal_events": len(events), "wall_seconds_from_turns": sum(float(x["decision_elapsed_ms"]) for x in events) / 1000.0}

    pair_rows = []
    for seed in range(20269078, 20269178):
        first_game = games[(seed, 0)]
        second_game = games[(seed, 1)]
        if first_game["search_seat"] != 0 or second_game["search_seat"] != 1:
            raise ValueError(f"seat assignment mismatch for seed {seed}")
        pair_rows.append({"seed": seed, "spread_search_starts": first_game["spread_search"], "spread_search_second": second_game["spread_search"], "seat_delta": first_game["spread_search"] - second_game["spread_search"], "pair_average": (first_game["spread_search"] + second_game["spread_search"]) / 2})

    deltas = [x["seat_delta"] for x in pair_rows]
    pair_avg = [x["pair_average"] for x in pair_rows]
    starts = [x["spread_search_starts"] for x in pair_rows]
    seconds = [x["spread_search_second"] for x in pair_rows]
    outcomes = Counter()
    for game in games.values():
        if game["spread_search"] > 0:
            outcomes["wins"] += 1
        elif game["spread_search"] < 0:
            outcomes["losses"] += 1
        else:
            outcomes["draws"] += 1

    result = {
        "experiment_id": "M-504",
        "status": "COMPLETE_ANALYZED",
        "games": len(games),
        "pairs": len(pair_rows),
        "seed_range": [20269078, 20269177],
        "wins_draws_losses": [outcomes["wins"], outcomes["draws"], outcomes["losses"]],
        "primary_seat_delta_starts_minus_second": interval(deltas),
        "seat_asymmetry_supported": interval(deltas)["ci95"][0] > 0,
        "pair_average_spread": interval(pair_avg),
        "spread_when_starting": interval(starts),
        "spread_when_second": interval(seconds),
        "total_turn_rows": len(rows),
        "total_wall_seconds_from_turn_telemetry": sum(x["wall_seconds_from_turns"] for x in games.values()),
        "games_detail": [games[k] for k in sorted(games)],
        "pairs_detail": pair_rows,
    }
    OUT_JSON.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    ci = result["primary_seat_delta_starts_minus_second"]["ci95"]
    status = "SUPPORTED in this cohort" if result["seat_asymmetry_supported"] else "INCONCLUSIVE"
    OUT_MD.write_text(
        "# M504 paired seat-swap diagnostic results\n\n"
        f"**{status}; no general strength or promotion inference.**\n\n"
        f"- Games/pairs: {result['games']}/{result['pairs']}\n"
        f"- W/D/L: {outcomes['wins']}/{outcomes['draws']}/{outcomes['losses']}\n"
        f"- Primary seat delta (start minus second): {interval(deltas)['mean']:.2f}, SE {interval(deltas)['se']:.2f}, paired t95 df=99 [{ci[0]:.2f}, {ci[1]:.2f}]\n"
        f"- Pair-average spread: {interval(pair_avg)['mean']:.2f}, t95 [{interval(pair_avg)['ci95'][0]:.2f}, {interval(pair_avg)['ci95'][1]:.2f}]\n"
        f"- Starting-seat spread: {interval(starts)['mean']:.2f}; second-seat spread: {interval(seconds)['mean']:.2f}\n"
        f"- Turn rows: {len(rows)}; summed observed decision time: {result['total_wall_seconds_from_turn_telemetry']:.1f}s\n\n"
        "This analysis uses only the preregistered seed block 20269078-20269177. The output JSON retains every game's terminal spread and every paired difference.\n",
        encoding="utf-8",
    )
    print(json.dumps({k: v for k, v in result.items() if k not in ("games_detail", "pairs_detail")}, indent=2))


if __name__ == "__main__":
    main()
