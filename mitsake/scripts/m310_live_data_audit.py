"""Validate and summarize the preregistered M-310 live observation."""

from __future__ import annotations

import argparse
import json
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
try:
    from scripts.m309_live_loss_audit import k_is_valid_search_rack, load_source, wilson_ci
except ModuleNotFoundError:
    from m309_live_loss_audit import k_is_valid_search_rack, load_source, wilson_ci

from scrabble_engine.tiles import DISTRIBUTION


def _unseen_count(row: dict) -> int:
    counts = Counter(DISTRIBUTION)
    for board_row in row["board_before"]:
        for token in board_row:
            if token != ".":
                counts["?"] -= int(token.islower())
                counts[token.upper()] -= int(token.isupper())
    for token in row["acting_rack_before"]:
        key = "?" if token == "?" else token.upper()
        counts[key] -= 1
    if any(value < 0 for value in counts.values()):
        raise ValueError(f"public tile accounting underflow at seed={row['seed']} turn={row['turn_index']}")
    return sum(counts.values())


def _t_interval(values: list[float]) -> list[float] | None:
    if not values:
        return None
    mean = statistics.mean(values)
    if len(values) < 2:
        return [mean, mean]
    critical = {
        1: 12.706, 2: 4.303, 3: 3.182, 4: 2.776, 5: 2.571,
        6: 2.447, 7: 2.365, 8: 2.306, 9: 2.262, 10: 2.228,
        11: 2.201, 12: 2.179, 13: 2.160, 14: 2.145, 15: 2.131,
        16: 2.120, 17: 2.110, 18: 2.101, 19: 2.093, 20: 2.086,
        21: 2.080, 22: 2.074, 23: 2.069, 24: 2.064, 25: 2.060,
        26: 2.056, 27: 2.052, 28: 2.048, 29: 2.045, 30: 2.042,
    }.get(len(values) - 1, 1.96)
    half = critical * statistics.stdev(values) / len(values) ** 0.5
    return [mean - half, mean + half]


def audit(panel_path: Path, trace_path: Path, experiment_id: str) -> dict:
    panel, valid, excluded, raw_count = load_source(
        experiment_id, panel_path.resolve(), trace_path.resolve(), allow_search_rack=True
    )
    games = []
    total_search_turns = 0
    unseen_checked = 0
    privacy_violations = []
    for (seed, game_index), rows in valid.items():
        replies = []
        for index, row in enumerate(rows):
            if row["agent_id"] == "search":
                total_search_turns += 1
                if not k_is_valid_search_rack(row):
                    privacy_violations.append({"seed": seed, "turn_index": index, "reason": "invalid own-rack field"})
                    continue
                expected = int(row["bag_count_before"]) + int(row["rack_sizes_before"][1 - row["search_seat"]])
                observed = _unseen_count(row)
                if observed != expected:
                    privacy_violations.append({"seed": seed, "turn_index": index, "reason": "public unseen count mismatch", "expected": expected, "observed": observed})
                else:
                    unseen_checked += 1
            elif index > 0 and rows[index - 1]["agent_id"] == "search":
                replies.append(row)
        games.append(
            {
                "seed": seed,
                "game_index": game_index,
                "final_spread": rows[-1]["spread_search_after"],
                "reply_scores": [row["move_score"] for row in replies],
                "lead_erased": any(row["spread_search_before"] > 0 and row["spread_search_after"] <= 0 for row in replies),
                "reply_ge70": any(row["move_score"] >= 70 for row in replies),
                "adjacent_reply_sum_ge100": any(
                    replies[i]["move_score"] + replies[i + 1]["move_score"] >= 100
                    for i in range(len(replies) - 1)
                ),
                "bag_bin_reply_scores": {
                    name: [row["move_score"] for row in replies if name == _bag_bin(row["bag_count_before"])]
                    for name in ("61+", "31-60", "15-30", "0-14")
                },
            }
        )
    spreads = [game["final_spread"] for game in games]
    score_rate = (
        sum(1.0 if value > 0 else 0.5 if value == 0 else 0.0 for value in spreads) / len(spreads)
        if spreads
        else None
    )
    summary = {}
    for field, name in (
        ("lead_erased", "games_with_lead_erased_reply"),
        ("reply_ge70", "games_with_70plus_reply"),
        ("adjacent_reply_sum_ge100", "games_with_adjacent_reply_sum_100plus"),
    ):
        successes = sum(bool(game[field]) for game in games)
        summary[name] = {"successes": successes, "games": len(games), "rate": successes / len(games) if games else None, "wilson_95_ci": wilson_ci(successes, len(games))}
    summary.update(
        {
            "scheduled_games": panel.get("scheduled_games"),
            "completed_valid_games": len(games),
            "excluded_games": excluded,
            "trace_rows": raw_count,
            "valid_search_turns": total_search_turns,
            "unseen_multiset_checks_passed": unseen_checked,
            "privacy_violations": privacy_violations,
            "final_spread_mean": statistics.mean(spreads) if spreads else None,
            "final_spread_t_95_ci": _t_interval(spreads),
            "score_rate": score_rate,
            "game_losses": sum(value < 0 for value in spreads),
            "reply_score_count": sum(len(game["reply_scores"]) for game in games),
            "reply_scores": [score for game in games for score in game["reply_scores"]],
            "reply_scores_by_bag_bin": {
                name: [score for game in games for score in game["bag_bin_reply_scores"][name]]
                for name in ("61+", "31-60", "15-30", "0-14")
            },
            "games": games,
        }
    )
    return {"schema_version": 1, "experiment_id": experiment_id, "integrity_pass": not excluded and not privacy_violations, "summary": summary}


def _bag_bin(bag: int) -> str:
    return "61+" if bag >= 61 else "31-60" if bag >= 31 else "15-30" if bag >= 15 else "0-14"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--panel-json", type=Path, required=True)
    parser.add_argument("--turn-jsonl", type=Path, required=True)
    parser.add_argument("--experiment-id", default="M-310")
    parser.add_argument("--output-json", type=Path, required=True)
    args = parser.parse_args(argv)
    result = audit(args.panel_json, args.turn_jsonl, args.experiment_id)
    args.output_json.parent.mkdir(parents=True, exist_ok=True)
    args.output_json.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in result.items() if key != "summary"}, indent=2))
    print(json.dumps({key: value for key, value in result["summary"].items() if key not in ("games", "reply_scores", "reply_scores_by_bag_bin")}, indent=2))
    return 0 if result["integrity_pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
