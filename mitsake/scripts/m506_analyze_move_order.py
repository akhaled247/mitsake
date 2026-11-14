"""Frozen aggregate analysis for M506's four rack-held seat-swap segments."""

from __future__ import annotations

import json
import statistics
from collections import Counter, defaultdict
from pathlib import Path

from scipy.stats import t

ROOT = Path(__file__).resolve().parents[2]
VAULT = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
SEGMENTS = [VAULT / f"M-506_s{i}_turns.jsonl" for i in range(1, 5)]
OUT_JSON = VAULT / "M-506_results.json"
OUT_MD = VAULT / "M-506_move_order_results.md"
FIRST_SEED = 20269378
PAIR_COUNT = 200


def interval(values: list[float]) -> dict[str, float | list[float]]:
    mean = statistics.mean(values)
    se = statistics.stdev(values) / (len(values) ** 0.5)
    critical = float(t.ppf(0.975, len(values) - 1))
    return {"mean": mean, "se": se, "ci95": [mean - critical * se, mean + critical * se]}


def welch_difference(a_mean: float, a_se: float, a_n: int, b_mean: float, b_se: float, b_n: int) -> dict:
    variance_a, variance_b = a_se**2, b_se**2
    se = (variance_a + variance_b) ** 0.5
    df = (variance_a + variance_b) ** 2 / (variance_a**2 / (a_n - 1) + variance_b**2 / (b_n - 1))
    critical = float(t.ppf(0.975, df))
    difference = a_mean - b_mean
    return {"mean": difference, "se": se, "df": df, "ci95": [difference - critical * se, difference + critical * se]}


def main() -> None:
    rows: list[dict] = []
    for path in SEGMENTS:
        rows.extend(json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line)
    grouped: dict[tuple[int, int], list[dict]] = defaultdict(list)
    for row in rows:
        if not str(row.get("experiment_id", "")).startswith("M-506"):
            raise ValueError("unexpected experiment id in M506 telemetry")
        grouped[(int(row["seed"]), int(row["game_index"]) % 2)].append(row)

    expected = {(seed, parity) for seed in range(FIRST_SEED, FIRST_SEED + PAIR_COUNT) for parity in (0, 1)}
    if set(grouped) != expected:
        raise ValueError(f"coverage mismatch: missing={len(expected-set(grouped))}, extra={len(set(grouped)-expected)}")

    games: dict[tuple[int, int], dict] = {}
    fingerprint_fields = (
        "initial_search_rack_fingerprint",
        "initial_opponent_rack_fingerprint",
        "initial_remaining_bag_fingerprint",
    )
    for key, events in grouped.items():
        events.sort(key=lambda row: int(row["turn_index"]))
        last = events[-1]
        if not last.get("game_over"):
            raise ValueError(f"nonterminal game {key}")
        if int(last["search_seat"]) != key[1]:
            raise ValueError(f"seat parity mismatch for {key}")
        if any(not all(row.get(field) for field in fingerprint_fields) for row in events):
            raise ValueError(f"missing rack/bag fingerprint telemetry for {key}")
        fingerprints = {field: last[field] for field in fingerprint_fields}
        scores = last["scores_after"]
        spread = int(scores[key[1]]) - int(scores[1 - key[1]])
        games[key] = {
            "seed": key[0], "seat": key[1], "spread": spread,
            "rows": len(events), "fingerprints": fingerprints,
            "wall_seconds": sum(float(row["decision_elapsed_ms"]) for row in events) / 1000,
        }

    pairs = []
    for seed in range(FIRST_SEED, FIRST_SEED + PAIR_COUNT):
        first, second = games[(seed, 0)], games[(seed, 1)]
        if first["fingerprints"] != second["fingerprints"]:
            raise ValueError(f"agent rack or ordered bag changed across seat swap for seed {seed}")
        pairs.append({
            "seed": seed,
            "spread_start": first["spread"],
            "spread_second": second["spread"],
            "delta_start_minus_second": first["spread"] - second["spread"],
            "pair_average": (first["spread"] + second["spread"]) / 2,
            "fingerprints": first["fingerprints"],
        })

    deltas = [pair["delta_start_minus_second"] for pair in pairs]
    pair_averages = [pair["pair_average"] for pair in pairs]
    first_spreads = [pair["spread_start"] for pair in pairs]
    second_spreads = [pair["spread_second"] for pair in pairs]
    primary = interval(deltas)
    prior = json.loads((VAULT / "M-505_results.json").read_text(encoding="utf-8"))["primary_start_minus_second"]
    rack_component = welch_difference(prior["mean"], prior["se"], 200, primary["mean"], primary["se"], PAIR_COUNT)
    wdl = Counter("W" if game["spread"] > 0 else "L" if game["spread"] < 0 else "D" for game in games.values())
    result = {
        "experiment_id": "M-506", "status": "COMPLETE_ANALYZED",
        "games": len(games), "pairs": len(pairs),
        "seed_range": [FIRST_SEED, FIRST_SEED + PAIR_COUNT - 1],
        "wins_draws_losses": [wdl["W"], wdl["D"], wdl["L"]],
        "fingerprint_audit": "PASS: both agent-rack and ordered-bag SHA-256 fingerprints match in every pair",
        "primary_move_order": primary,
        "move_order_benefit_supported": primary["ci95"][0] > 0,
        "descriptive_M505_minus_M506_rack_assignment_component": rack_component,
        "pair_average_spread": interval(pair_averages),
        "spread_start": interval(first_spreads),
        "spread_second": interval(second_spreads),
        "turn_rows": len(rows),
        "total_wall_seconds_from_turn_telemetry": sum(game["wall_seconds"] for game in games.values()),
        "pairs_detail": pairs,
        "games_detail": [{"seed": key[0], "seat": key[1], **games[key]} for key in sorted(games)],
    }
    OUT_JSON.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    status = "SUPPORTED in this conditional cohort" if result["move_order_benefit_supported"] else "INCONCLUSIVE"
    ci = primary["ci95"]
    rack_ci = rack_component["ci95"]
    OUT_MD.write_text(
        "# M506 move-order results\n\n"
        f"**{status}; no general strength or promotion inference.**\n\n"
        f"- Games/pairs: {len(games)}/{len(pairs)}; W/D/L: {wdl['W']}/{wdl['D']}/{wdl['L']}\n"
        f"- Rack and ordered-bag fingerprints: PASS for all pairs\n"
        f"- Primary held-rack start-minus-second spread: {primary['mean']:.2f}, SE {primary['se']:.2f}, paired t95 df=199 [{ci[0]:.2f}, {ci[1]:.2f}]\n"
        f"- Descriptive M505-minus-M506 rack-assignment component: {rack_component['mean']:.2f}, Welch df={rack_component['df']:.1f}, 95% CI [{rack_ci[0]:.2f}, {rack_ci[1]:.2f}]\n"
        f"- Pair-average spread: {interval(pair_averages)['mean']:.2f}, 95% CI [{interval(pair_averages)['ci95'][0]:.2f}, {interval(pair_averages)['ci95'][1]:.2f}]\n"
        f"- Start/second means: {interval(first_spreads)['mean']:.2f}/{interval(second_spreads)['mean']:.2f}\n"
        f"- Turn rows: {len(rows)}; summed decision wall time: {result['total_wall_seconds_from_turn_telemetry']:.1f}s\n\n"
        "This diagnostic holds each agent's opening rack fixed while changing the starting seat. The rack-assignment contrast is descriptive and uses independent seed cohorts; it is not pooled with M505.\n",
        encoding="utf-8",
    )
    print(json.dumps({key: value for key, value in result.items() if key not in ("pairs_detail", "games_detail")}, indent=2))


if __name__ == "__main__":
    main()
