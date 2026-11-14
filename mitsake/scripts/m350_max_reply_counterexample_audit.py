"""Audit max-score/max-equity reply regret on archived Macondo replies."""
from __future__ import annotations

import argparse
import json
import random
import statistics
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scrabble_engine import native_bridge
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.rules import Placement, score_placements
from scrabble_engine.tiles import Tile, LETTERS
from scripts.m310_candidate_audit import _actual_key, _board, _public_unseen, _rack, _with_zero_streaks
from scripts.m314_live_reply_likelihood import _played_counts, _raw_score, _reply_seed, _sample_conditional_rack


def eligible_rows(trace: Path):
    games = defaultdict(list)
    with trace.open(encoding="utf-8") as handle:
        for line in handle:
            row = json.loads(line)
            games[(int(row["seed"]), int(row["game_index"]))].append(row)
    selected, exclusions = [], []
    scheduled = 0
    for game_key, rows in sorted(games.items()):
        rows = _with_zero_streaks(sorted(rows, key=lambda r: int(r["turn_index"])))
        for index, row in enumerate(rows):
            if row.get("agent_id") != "macondo-simming" or index == 0 or rows[index - 1].get("agent_id") != "search":
                continue
            scheduled += 1
            if row.get("move_kind") != "play":
                exclusions.append({"seed": game_key[0], "game_index": game_key[1], "turn_index": int(row["turn_index"]), "reason": "non_play_action"})
                continue
            if index + 1 >= len(rows) or rows[index + 1].get("agent_id") != "search":
                exclusions.append({"seed": game_key[0], "game_index": game_key[1], "turn_index": int(row["turn_index"]), "reason": "no_following_search_rack"})
                continue
            selected.append((row, rows[index + 1]))
    return selected, exclusions, scheduled


def game_bootstrap_ci(game_values: list[float], seed: int, samples: int = 5000):
    if not game_values:
        return None
    rng = random.Random(seed)
    means = []
    for _ in range(samples):
        means.append(statistics.mean(rng.choices(game_values, k=len(game_values))))
    means.sort()
    return [means[int(.025 * samples)], means[min(samples - 1, int(.975 * samples))]]


def phase_bin(bag: int):
    if bag > 60:
        return "61+"
    if bag > 30:
        return "31-60"
    if bag > 14:
        return "15-30"
    return "0-14"


def margin_bin(margin: int):
    if margin <= -31:
        return "trailing_31+"
    if margin < 0:
        return "trailing_1_30"
    if margin <= 30:
        return "leading_0_30"
    return "leading_31+"


def summarize(rows):
    by_game = defaultdict(list)
    for row in rows:
        by_game[(row["seed"], row["game_index"])].append(row)
    game_metrics = {}
    for key, values in by_game.items():
        game_metrics[key] = {
            metric: statistics.mean(item[metric] for item in values)
            for metric in ("mean_score_regret", "mean_static_equity_regret", "actual_is_max_score_fraction",
                           "actual_is_max_equity_fraction", "exact_max_score_action_fraction",
                           "exact_max_equity_action_fraction", "max_score_equity_action_agreement")
        }
    result = {"game_count": len(by_game), "reply_count": len(rows)}
    for metric, seed in (("mean_score_regret", 35001), ("mean_static_equity_regret", 35002),
                         ("actual_is_max_score_fraction", 35003), ("actual_is_max_equity_fraction", 35004),
                         ("exact_max_score_action_fraction", 35005), ("exact_max_equity_action_fraction", 35006),
                         ("max_score_equity_action_agreement", 35007)):
        game_values = [values[metric] for values in game_metrics.values()]
        result[metric] = statistics.mean(game_values) if game_values else None
        result[f"{metric}_game_bootstrap_ci95"] = game_bootstrap_ci(game_values, seed)
    return result, game_metrics


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--turn-jsonl", type=Path, required=True)
    parser.add_argument("--output-json", type=Path, required=True)
    parser.add_argument("--lexicon", default=str(default_lexicon_path()))
    args = parser.parse_args()
    import scrabble_native

    lexicon = get_cached_lexicon(args.lexicon)
    native_bridge._ensure_trie(lexicon)
    selected, exclusions, scheduled = eligible_rows(args.turn_jsonl)
    rows_out, errors = [], []
    started = time.perf_counter()
    for reply_index, (row, next_search) in enumerate(selected):
        key = f"{row['seed']}:{row['game_index']}:{row['turn_index']}"
        try:
            placements_key = _actual_key(row)
            if not placements_key:
                raise ValueError("actual play has no placements")
            board = _board(row["board_before"])
            notation_score = _raw_score(row)
            placements = [Placement(r, c, letter, blank) for r, c, letter, blank in placements_key]
            scored_actual = score_placements(board, placements, lexicon)
            if scored_actual.score != notation_score or int(row["move_score"]) != notation_score:
                raise ValueError("live notation score differs from independently scored actual play")
            player = int(row["player"])
            search_seat = int(next_search["player"])
            if search_seat != int(row["search_seat"]):
                raise ValueError("next search player does not match recorded Mitsake seat")
            scores = row["scores_before"]
            margin = int(scores[search_seat]) - int(scores[1 - search_seat])
            own_rack = _rack(next_search["acting_rack_before"])
            pool = _public_unseen(row["board_before"], own_rack)
            expected = int(row["bag_count_before"]) + int(row["rack_sizes_before"][player])
            if sum(pool.values()) != expected:
                raise ValueError(f"public unseen count {sum(pool.values())} != bag+rack {expected}")
            required = _played_counts(placements_key)
            rack_size = int(row["rack_sizes_before"][player])
            rng = random.Random(_reply_seed(int(row["seed"]), int(row["turn_index"])))
            world_metrics = []
            prefix = str(row["move_notation"]).split(" ", 1)[0]
            horizontal = not (len(prefix) >= 2 and prefix[0].isalpha() and prefix[1].isdigit())
            native_placements = [(r, c, LETTERS.index(letter), blank) for r, c, letter, blank in placements_key]
            for world_index in range(16):
                rack = _sample_conditional_rack(pool, required, rack_size, rng)
                max_score = native_bridge.native_best_play(board, rack, lexicon)
                max_equity = native_bridge.native_best_play_static_equity(board, rack, lexicon)
                counts = native_bridge._rack_counts(rack)
                actual_equity = scrabble_native.play_equity(
                    native_bridge.pack_board_cells(board), counts, native_placements, horizontal
                )
                if actual_equity is None:
                    raise ValueError(f"actual move illegal in conditional rack world {world_index}")
                if max_score.best is None or max_equity.best is None:
                    raise ValueError("play row produced no legal best reply")
                if max_score.best.score < notation_score:
                    raise ValueError("actual move score exceeds legal maximum")
                actual_action = placements_key
                score_action = tuple(sorted((p.row, p.col, p.letter, p.is_blank) for p in max_score.best.placements))
                equity_action = tuple(sorted((p.row, p.col, p.letter, p.is_blank) for p in max_equity.best.placements))
                equity_placements = [(p.row, p.col, LETTERS.index(p.letter), p.is_blank) for p in max_equity.best.placements]
                best_equity_value = scrabble_native.play_equity(
                    native_bridge.pack_board_cells(board), counts, equity_placements, max_equity.best.direction == "H"
                )
                if best_equity_value is None:
                    raise ValueError("static-equity best reply failed independent equity evaluation")
                world_metrics.append({
                    "score_regret": float(max_score.best.score - notation_score),
                    "static_equity_regret": float(best_equity_value - actual_equity),
                    "actual_is_max_score": max_score.best.score == notation_score,
                    "actual_is_max_equity": actual_equity >= best_equity_value - 1e-9,
                    "exact_max_score_action": score_action == actual_action,
                    "exact_max_equity_action": equity_action == actual_action,
                    "max_score_equity_action_agreement": score_action == equity_action,
                })
            rows_out.append({
                "seed": int(row["seed"]), "game_index": int(row["game_index"]),
                "turn_index": int(row["turn_index"]), "bag_count": int(row["bag_count_before"]),
                "phase_bin": phase_bin(int(row["bag_count_before"])), "spread_margin": margin,
                "margin_bin": margin_bin(margin), "actual_score": notation_score, "worlds": len(world_metrics),
                "mean_score_regret": statistics.mean(x["score_regret"] for x in world_metrics),
                "mean_static_equity_regret": statistics.mean(x["static_equity_regret"] for x in world_metrics),
                "actual_is_max_score_fraction": statistics.mean(x["actual_is_max_score"] for x in world_metrics),
                "actual_is_max_equity_fraction": statistics.mean(x["actual_is_max_equity"] for x in world_metrics),
                "exact_max_score_action_fraction": statistics.mean(x["exact_max_score_action"] for x in world_metrics),
                "exact_max_equity_action_fraction": statistics.mean(x["exact_max_equity_action"] for x in world_metrics),
                "max_score_equity_action_agreement": statistics.mean(x["max_score_equity_action_agreement"] for x in world_metrics),
            })
        except Exception as exc:
            errors.append({"key": key, "error": f"{type(exc).__name__}: {exc}"})
        if (reply_index + 1) % 25 == 0:
            print(f"replies {reply_index + 1}/{len(selected)} complete={len(rows_out)} errors={len(errors)}", flush=True)

    all_games = {(int(row["seed"]), int(row["game_index"])) for row, _ in selected}
    complete = len(rows_out) == 218 and len(selected) == 218 and len(all_games) == 20 and not errors and all(row["worlds"] == 16 for row in rows_out)
    summary, game_metrics = summarize(rows_out)
    strata = {}
    for field in ("phase_bin", "margin_bin"):
        groups = defaultdict(list)
        for row in rows_out:
            groups[row[field]].append(row)
        strata[field] = {name: summarize(values)[0] for name, values in sorted(groups.items())}
    result = {
        "schema_version": 1, "experiment_id": "M-350",
        "purpose": "descriptive public-rack max-reply model counterexample audit; not model fit or strength evidence",
        "trace": str(args.turn_jsonl), "scheduled_replies": scheduled,
        "evaluated_replies": len(rows_out), "expected_replies": 218, "represented_games": len(all_games),
        "worlds_per_reply": 16, "complete": complete, "errors": errors, "exclusions": exclusions,
        "overall_wall_seconds": time.perf_counter() - started, "summary": summary,
        "strata": strata, "game_means": {f"{seed}:{game}": value for (seed, game), value in game_metrics.items()},
        "replies": rows_out,
    }
    args.output_json.parent.mkdir(parents=True, exist_ok=True)
    args.output_json.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k not in ("strata", "game_means", "replies")}, indent=2))
    return 0 if complete else 1


if __name__ == "__main__":
    raise SystemExit(main())
