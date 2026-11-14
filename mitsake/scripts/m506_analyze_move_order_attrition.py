"""Post-collection analysis of M506 after one interrupted, retired seed pair.

The preregistered 200-pair gate is not complete. This script reports the 199
complete pairs with the correct df=198 interval as attrition-affected evidence.
It performs complete terminality/fingerprint checks before extracting scores.
"""

from __future__ import annotations

import json
import statistics
from collections import Counter, defaultdict
from pathlib import Path

from scipy.stats import t

ROOT = Path(__file__).resolve().parents[2]
VAULT = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
SEGMENTS = [
    (VAULT / "M-506_s1_turns.jsonl", range(20269378, 20269428)),
    (VAULT / "M-506_s2_turns.jsonl", range(20269428, 20269478)),
    (VAULT / "M-506_s3_turns.jsonl", range(20269478, 20269518)),
    (VAULT / "M-506_s3_cont1_turns.jsonl", range(20269519, 20269528)),
    (VAULT / "M-506_s4_turns.jsonl", range(20269528, 20269578)),
]
OUT_JSON = VAULT / "M-506_attrition_199_results.json"
OUT_MD = VAULT / "M-506_attrition_199_results.md"
FINGERPRINT_FIELDS = (
    "initial_search_rack_fingerprint",
    "initial_opponent_rack_fingerprint",
    "initial_remaining_bag_fingerprint",
)


def interval(values: list[float]) -> dict:
    mean = statistics.mean(values)
    se = statistics.stdev(values) / (len(values) ** 0.5)
    critical = float(t.ppf(0.975, len(values) - 1))
    return {"mean": mean, "se": se, "df": len(values) - 1,
            "ci95": [mean - critical * se, mean + critical * se]}


def welch_difference(a_mean: float, a_se: float, a_n: int, b_mean: float, b_se: float, b_n: int) -> dict:
    va, vb = a_se**2, b_se**2
    se = (va + vb) ** 0.5
    df = (va + vb) ** 2 / (va**2 / (a_n - 1) + vb**2 / (b_n - 1))
    difference = a_mean - b_mean
    critical = float(t.ppf(0.975, df))
    return {"mean": difference, "se": se, "df": df,
            "ci95": [difference - critical * se, difference + critical * se]}


def main() -> None:
    grouped: dict[tuple[int, int], list[dict]] = defaultdict(list)
    retired_events: list[dict] = []
    row_count = 0
    expected_seeds: set[int] = set()
    for path, seeds in SEGMENTS:
        expected_seeds.update(seeds)
        for line in path.read_text(encoding="utf-8").splitlines():
            if not line:
                continue
            row_count += 1
            row = json.loads(line)
            if not str(row.get("experiment_id", "")).startswith("M-506"):
                raise ValueError(f"unexpected experiment id in {path.name}")
            key = (int(row["seed"]), int(row["game_index"]) % 2)
            if key[0] == 20269518:
                retired_events.append(row)
            else:
                grouped[key].append(row)

    expected = {(seed, seat) for seed in expected_seeds for seat in (0, 1)}
    if set(grouped) != expected or len(expected_seeds) != 199:
        raise ValueError(f"complete-pair coverage mismatch: got {len(grouped)} games for {len(expected_seeds)} seeds")
    if not retired_events:
        raise ValueError("retired interrupted seed telemetry is missing")
    retired_events.sort(key=lambda row: int(row["turn_index"]))
    if retired_events[-1].get("game_over"):
        raise ValueError("retired game unexpectedly terminal; review interruption record")

    # Validate every game and pair before the first score is read.
    for key, events in grouped.items():
        events.sort(key=lambda row: int(row["turn_index"]))
        last = events[-1]
        if not last.get("game_over"):
            raise ValueError(f"nonterminal game in retained sample: {key}")
        if int(last["search_seat"]) != key[1]:
            raise ValueError(f"seat parity mismatch for {key}")
        for field in FINGERPRINT_FIELDS:
            value = last.get(field)
            if not value or any(row.get(field) != value for row in events):
                raise ValueError(f"missing or inconsistent {field} for {key}")
    for seed in sorted(expected_seeds):
        a = grouped[(seed, 0)][-1]
        b = grouped[(seed, 1)][-1]
        if any(a[field] != b[field] for field in FINGERPRINT_FIELDS):
            raise ValueError(f"rack/bag fingerprint mismatch for seed {seed}")

    games = {}
    for key, events in grouped.items():
        last = events[-1]
        seat = int(last["search_seat"])
        scores = last["scores_after"]
        games[key] = {
            "seed": key[0], "seat": seat,
            "spread": int(scores[seat]) - int(scores[1 - seat]),
            "turn_rows": len(events),
            "decision_wall_seconds": sum(float(row["decision_elapsed_ms"]) for row in events) / 1000,
        }
    pairs = []
    for seed in sorted(expected_seeds):
        first, second = games[(seed, 0)], games[(seed, 1)]
        pairs.append({"seed": seed, "spread_start": first["spread"],
                      "spread_second": second["spread"],
                      "delta_start_minus_second": first["spread"] - second["spread"],
                      "pair_average": (first["spread"] + second["spread"]) / 2})
    deltas = [pair["delta_start_minus_second"] for pair in pairs]
    pair_averages = [pair["pair_average"] for pair in pairs]
    start_spreads = [pair["spread_start"] for pair in pairs]
    second_spreads = [pair["spread_second"] for pair in pairs]
    primary = interval(deltas)
    m505 = json.loads((VAULT / "M-505_results.json").read_text(encoding="utf-8"))["primary_start_minus_second"]
    decomposition = welch_difference(m505["mean"], m505["se"], 200, primary["mean"], primary["se"], len(pairs))
    wdl = Counter("W" if game["spread"] > 0 else "L" if game["spread"] < 0 else "D" for game in games.values())
    wall = 0.0
    for name in ("M-506_s1_results.json", "M-506_s2_results.json",
                 "M-506_s3_cont1_results.json", "M-506_s4_results.json"):
        report = json.loads((VAULT / name).read_text(encoding="utf-8"))
        wall += float(report["total_wall_seconds"])
    interrupted_path = VAULT / "M-506_s3_turns.jsonl"
    interrupted_stat = interrupted_path.stat()
    interrupted_wall_estimate = interrupted_stat.st_mtime - interrupted_stat.st_ctime
    aggregate_wall_estimate = wall + interrupted_wall_estimate
    result = {
        "experiment_id": "M-506", "analysis": "ATTRITION_AFFECTED_199_PAIR_DIAGNOSTIC",
        "preregistered_200_pair_gate_completed": False,
        "protocol_deviation": "Seed 20269518 had one incomplete game after collection process disappearance; pair retired, no retry or replacement; 199 complete pairs retained.",
        "games": len(games), "pairs": len(pairs), "retired_seed_pairs": [20269518],
        "wins_draws_losses": [wdl["W"], wdl["D"], wdl["L"]],
        "turn_rows_in_retained_games": sum(len(events) for events in grouped.values()),
        "all_retained_games_terminal": True,
        "all_199_pair_fingerprints_match": True,
        "retired_interrupted_game_turn_rows": len(retired_events),
        "retired_interrupted_game_terminal": False,
        "completed_run_reported_wall_seconds": wall,
        "interrupted_segment_wall_seconds_estimate_from_file_times": interrupted_wall_estimate,
        "aggregate_wall_seconds_estimate": aggregate_wall_estimate,
        "aggregate_14400_second_cap_satisfied_by_observed_wall_estimate": aggregate_wall_estimate <= 14400,
        "primary_move_order_df198": primary,
        "positive_conditional_move_order_interval": primary["ci95"][0] > 0,
        "descriptive_M505_minus_M506_rack_assignment_component": decomposition,
        "pair_average_spread": interval(pair_averages),
        "spread_start": interval(start_spreads),
        "spread_second": interval(second_spreads),
        "pairs_detail": pairs,
        "games_detail": [{"seed": key[0], "seat": key[1], **games[key]} for key in sorted(games)],
    }
    OUT_JSON.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    ci = primary["ci95"]
    dec_ci = decomposition["ci95"]
    OUT_MD.write_text(
        "# M506 attrition-affected 199-pair analysis\n\n"
        "**The preregistered 200-pair confirmation gate was not completed.** This is a transparent attrition-affected diagnostic; it does not establish the registered confirmation or general playing strength.\n\n"
        f"- Retained games/pairs: {len(games)}/{len(pairs)}; W/D/L: {wdl['W']}/{wdl['D']}/{wdl['L']}\n"
        f"- Retired pair: seed 20269518 (one incomplete game); no retry or replacement\n"
        f"- Outcome-blind integrity checks: all 398 retained games terminal; 199/199 rack and ordered-bag fingerprint pairs matched\n"
        f"- Conditional held-rack start-minus-second spread: {primary['mean']:.2f}, SE {primary['se']:.2f}, t95 df=198 [{ci[0]:.2f}, {ci[1]:.2f}]\n"
        f"- Descriptive M505-minus-M506 component: {decomposition['mean']:.2f}, Welch df={decomposition['df']:.1f}, 95% CI [{dec_ci[0]:.2f}, {dec_ci[1]:.2f}]\n"
        f"- Pair-average spread: {interval(pair_averages)['mean']:.2f}, 95% CI [{interval(pair_averages)['ci95'][0]:.2f}, {interval(pair_averages)['ci95'][1]:.2f}]\n"
        f"- Wall time: completed-run reports {wall:.1f}s plus interrupted segment filesystem interval {interrupted_wall_estimate:.1f}s, estimated aggregate {aggregate_wall_estimate:.1f}s / 14,400s cap\n"
        f"- Retained telemetry rows: {result['turn_rows_in_retained_games']}\n\n"
        "The single interrupted game is preserved in `M-506_s3_turns.jsonl` and excluded from score analysis. The 200-pair gate and promotion status remain unchanged.\n",
        encoding="utf-8",
    )
    print(json.dumps({key: value for key, value in result.items() if key not in ("pairs_detail", "games_detail")}, indent=2))


if __name__ == "__main__":
    main()
