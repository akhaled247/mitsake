"""Preregistered aggregate analysis for M505's four paired-seat segments."""

from __future__ import annotations

import json
import statistics
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
VAULT = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
SEGMENTS = [VAULT / f"M-505_s{i}_turns.jsonl" for i in range(1, 5)]
OUT_JSON = VAULT / "M-505_results.json"
OUT_MD = VAULT / "M-505_seat_assignment_confirmation_results.md"
T_CRIT_DF199 = 1.9719565443


def interval(values: list[float]) -> dict[str, float]:
    mean = statistics.mean(values)
    se = statistics.stdev(values) / (len(values) ** 0.5)
    return {"mean": mean, "se": se, "ci95": [mean - T_CRIT_DF199 * se, mean + T_CRIT_DF199 * se]}


def main() -> None:
    rows: list[dict] = []
    for path in SEGMENTS:
        rows.extend(json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line)
    grouped: dict[tuple[int, int], list[dict]] = defaultdict(list)
    for row in rows:
        if not str(row.get("experiment_id", "")).startswith("M-505"):
            raise ValueError("unexpected experiment id in M505 telemetry")
        grouped[(int(row["seed"]), int(row["game_index"]) % 2)].append(row)

    expected = {(seed, parity) for seed in range(20269178, 20269378) for parity in (0, 1)}
    if set(grouped) != expected:
        raise ValueError(f"coverage mismatch: missing={len(expected-set(grouped))}, extra={len(set(grouped)-expected)}")

    games: dict[tuple[int, int], dict] = {}
    for key, events in grouped.items():
        events.sort(key=lambda x: int(x["turn_index"]))
        last = events[-1]
        if not last.get("game_over"):
            raise ValueError(f"nonterminal game {key}")
        search_seat = int(last["search_seat"])
        if search_seat != key[1]:
            raise ValueError(f"seat parity mismatch for {key}")
        scores = last["scores_after"]
        spread = int(scores[search_seat]) - int(scores[1 - search_seat])
        games[key] = {"seed": key[0], "seat": search_seat, "spread": spread, "rows": len(events), "wall_seconds": sum(float(x["decision_elapsed_ms"]) for x in events) / 1000}

    pairs = []
    for seed in range(20269178, 20269378):
        a, b = games[(seed, 0)], games[(seed, 1)]
        pairs.append({"seed": seed, "spread_start": a["spread"], "spread_second": b["spread"], "delta_start_minus_second": a["spread"] - b["spread"], "pair_average": (a["spread"] + b["spread"]) / 2})

    deltas = [x["delta_start_minus_second"] for x in pairs]
    pair_average = [x["pair_average"] for x in pairs]
    start_spreads = [x["spread_start"] for x in pairs]
    second_spreads = [x["spread_second"] for x in pairs]
    wdl = Counter("W" if x["spread"] > 0 else "L" if x["spread"] < 0 else "D" for x in games.values())
    primary = interval(deltas)
    result = {
        "experiment_id": "M-505",
        "status": "COMPLETE_ANALYZED",
        "games": len(games),
        "pairs": len(pairs),
        "seed_range": [20269178, 20269377],
        "wins_draws_losses": [wdl["W"], wdl["D"], wdl["L"]],
        "primary_start_minus_second": primary,
        "seat_assignment_effect_supported": primary["ci95"][0] > 0,
        "pair_average_spread": interval(pair_average),
        "spread_start": interval(start_spreads),
        "spread_second": interval(second_spreads),
        "turn_rows": len(rows),
        "total_wall_seconds_from_turn_telemetry": sum(x["wall_seconds"] for x in games.values()),
        "pairs_detail": pairs,
        "games_detail": [{"seed": k[0], "seat": k[1], **games[k]} for k in sorted(games)],
    }
    OUT_JSON.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    status = "SUPPORTED in this cohort" if result["seat_assignment_effect_supported"] else "INCONCLUSIVE"
    ci = primary["ci95"]
    OUT_MD.write_text(
        "# M505 seat-assignment confirmation results\n\n"
        f"**{status}; no general strength or promotion inference.**\n\n"
        f"- Games/pairs: {len(games)}/{len(pairs)}\n- W/D/L: {wdl['W']}/{wdl['D']}/{wdl['L']}\n"
        f"- Primary start-minus-second delta: {primary['mean']:.2f}, SE {primary['se']:.2f}, paired t95 df=199 [{ci[0]:.2f}, {ci[1]:.2f}]\n"
        f"- Pair-average spread: {interval(pair_average)['mean']:.2f}, t95 [{interval(pair_average)['ci95'][0]:.2f}, {interval(pair_average)['ci95'][1]:.2f}]\n"
        f"- Starting-seat mean: {interval(start_spreads)['mean']:.2f}; second-seat mean: {interval(second_spreads)['mean']:.2f}\n"
        f"- Turn rows: {len(rows)}; summed decision wall time: {result['total_wall_seconds_from_turn_telemetry']:.1f}s\n\n"
        "This is the independent M505 seed block only. M500 and M504 are not pooled.\n",
        encoding="utf-8",
    )
    print(json.dumps({k: v for k, v in result.items() if k not in ("pairs_detail", "games_detail")}, indent=2))


if __name__ == "__main__":
    main()
