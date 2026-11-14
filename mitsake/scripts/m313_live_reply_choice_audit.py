"""Audit whether M-310 live replies support public-only response-choice modeling."""

from __future__ import annotations

import argparse
import hashlib
import json
import random
import re
import statistics
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scrabble_engine.game import PublicView
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import generate_plays
from scrabble_engine.native_bridge import native_rank_search_candidates
from scrabble_engine.rules import Placement, score_placements
from scrabble_engine.tiles import Tile
from scripts.m310_candidate_audit import _actual_key, _board, _placements_key, _public_unseen, _rack, _with_zero_streaks


def _played_counter(key) -> Counter:
    counts = Counter()
    for _, _, letter, is_blank in key:
        counts["?" if is_blank else letter] += 1
    return counts


def _raw_notation_score(row: dict) -> int:
    match = re.search(r"\s(-?\d+)$", str(row["move_notation"]))
    if match is None:
        raise ValueError("move notation has no trailing raw score")
    return int(match.group(1))


def _position_seed(seed: int, turn_index: int) -> int:
    value = f"M313:{seed}:{turn_index}".encode("ascii")
    return int.from_bytes(hashlib.sha256(value).digest()[:8], "little")


def _sample_rack(pool: Counter, played: Counter, rack_size: int, rng: random.Random) -> tuple[Tile, ...]:
    remainder = pool.copy()
    for token, amount in played.items():
        remainder[token] -= amount
        if remainder[token] < 0:
            raise ValueError("played tiles are not contained in the public unseen multiset")
        if remainder[token] == 0:
            del remainder[token]
    missing = rack_size - sum(played.values())
    if missing < 0 or sum(remainder.values()) < missing:
        raise ValueError("cannot complete an opponent rack containing the observed play")
    tiles = [token for token, count in sorted(remainder.items()) for _ in range(count)]
    sampled = list(played.elements()) + rng.sample(tiles, missing)
    return tuple(Tile("?", True) if token == "?" else Tile(token) for token in sampled)


def _reply_record(row: dict, own_rack_row: dict, rng: random.Random, lexicon, worlds: int) -> dict:
    key = _actual_key(row)
    if row["move_kind"] != "play" or not key:
        raise ValueError("reply is not a tile placement")
    board = _board(row["board_before"])
    placements = [Placement(r, c, letter, blank) for r, c, letter, blank in key]
    scored = score_placements(board, placements, lexicon)
    raw_score = _raw_notation_score(row)
    if scored.score != raw_score:
        raise ValueError(f"raw board score {scored.score} != notation score {raw_score}")
    if int(row["scores_after"][int(row["player"])]) - int(row["scores_before"][int(row["player"])]) != int(row["move_score"]):
        raise ValueError("telemetry move_score differs from public score delta")

    own_rack = _rack(own_rack_row["acting_rack_before"])
    pool = _public_unseen(row["board_before"], own_rack)
    hidden_size = int(row["rack_sizes_before"][int(row["player"])])
    expected = int(row["bag_count_before"]) + hidden_size
    if sum(pool.values()) != expected:
        raise ValueError(f"public unseen size {sum(pool.values())} != bag+rack {expected}")
    played = _played_counter(key)
    # The hypothetical actor's unseen multiset is recomputed for each rack.
    ranks = []
    actual_in_top12 = 0
    for _ in range(worlds):
        rack = _sample_rack(pool, played, hidden_size, rng)
        unseen = _public_unseen(row["board_before"], rack)
        view = PublicView(
            board=board.copy(),
            rack=rack,
            unseen=unseen,
            opponent_rack_size=len(own_rack),
            bag_count=int(row["bag_count_before"]),
            scores=tuple(int(score) for score in row["scores_before"]),
            player=int(row["player"]),
            lexicon=lexicon,
            endgame_mode="wespa_double",
            consecutive_zeros=int(row["consecutive_zeros_before"]),
        )
        generated = generate_plays(board, rack, lexicon)
        legal_actual = next((move for move in generated if _placements_key(move) == key), None)
        if legal_actual is None:
            raise ValueError("observed reply is illegal under a public-consistent rack hypothesis")
        if legal_actual.score != raw_score:
            raise ValueError("generated actual reply score differs from live notation")
        candidates = native_rank_search_candidates(
            view, candidates=12, candidate_pool="equity_score_union"
        )[:12]
        rank = next((index for index, move in enumerate(candidates, start=1) if _placements_key(move) == key), None)
        ranks.append(rank)
        actual_in_top12 += rank is not None
    return {
        "seed": int(row["seed"]),
        "game_index": int(row["game_index"]),
        "turn_index": int(row["turn_index"]),
        "bag_bin": "61+" if row["bag_count_before"] >= 61 else "31-60" if row["bag_count_before"] >= 31 else "15-30" if row["bag_count_before"] >= 15 else "0-14",
        "bag_count": int(row["bag_count_before"]),
        "move_notation": row["move_notation"],
        "raw_score": raw_score,
        "telemetry_score_delta": int(row["move_score"]),
        "sampled_worlds": worlds,
        "ranks": ranks,
        "top12_worlds": actual_in_top12,
        "rank_median": statistics.median(rank for rank in ranks if rank is not None) if any(rank is not None for rank in ranks) else None,
    }


def audit(trace_path: Path, output_path: Path, lexicon_path: str, worlds: int, wall_cap_seconds: float) -> dict:
    games: dict[tuple[int, int], list[dict]] = defaultdict(list)
    with trace_path.open("r", encoding="utf-8") as handle:
        for line in handle:
            row = json.loads(line)
            games[(int(row["seed"]), int(row["game_index"]))].append(row)
    lexicon = get_cached_lexicon(lexicon_path)
    records, exclusions = [], []
    started = time.perf_counter()
    scheduled = 0
    cap_reached = False
    for game_key, rows in games.items():
        rows = _with_zero_streaks(sorted(rows, key=lambda item: int(item["turn_index"])))
        for index, row in enumerate(rows):
            if row.get("agent_id") != "macondo-simming" or index == 0 or rows[index - 1].get("agent_id") != "search":
                continue
            scheduled += 1
            if index + 1 >= len(rows) or rows[index + 1].get("agent_id") != "search":
                exclusions.append({"seed": game_key[0], "turn_index": int(row["turn_index"]), "reason": "no_following_search_rack"})
                continue
            if time.perf_counter() - started >= wall_cap_seconds:
                cap_reached = True
                break
            try:
                records.append(_reply_record(
                    row,
                    rows[index + 1],
                    random.Random(_position_seed(int(row["seed"]), int(row["turn_index"]))),
                    lexicon,
                    worlds,
                ))
            except Exception as exc:
                exclusions.append({"seed": game_key[0], "turn_index": int(row["turn_index"]), "reason": f"{type(exc).__name__}: {exc}"})
        if cap_reached:
            break

    by_game: dict[tuple[int, int], list[dict]] = defaultdict(list)
    for item in records:
        by_game[(item["seed"], item["game_index"])].append(item)
    game_summaries = []
    for (seed, game_index), group in by_game.items():
        ranks = [rank for item in group for rank in item["ranks"] if rank is not None]
        game_summaries.append({
            "seed": seed,
            "game_index": game_index,
            "replies": len(group),
            "ranked_worlds": len(ranks),
            "top12_rate": sum(item["top12_worlds"] for item in group) / (worlds * len(group)),
            "mean_rank": statistics.mean(ranks) if ranks else None,
        })
    valid_worlds = sum(len(item["ranks"]) for item in records)
    top12_worlds = sum(item["top12_worlds"] for item in records)
    report = {
        "schema_version": 1,
        "experiment_id": "M-313",
        "purpose": "Live reply-choice feasibility; not a strength estimate",
        "trace_path": str(trace_path),
        "worlds_per_reply": worlds,
        "scheduled_replies": scheduled,
        "evaluated_replies": len(records),
        "represented_games": len(by_game),
        "valid_worlds": valid_worlds,
        "top12_worlds": top12_worlds,
        "top12_rate": top12_worlds / valid_worlds if valid_worlds else None,
        "cap_reached": cap_reached,
        "wall_seconds": time.perf_counter() - started,
        "exclusions": exclusions,
        "game_summaries": game_summaries,
        "replies": records,
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--turn-jsonl", type=Path, required=True)
    parser.add_argument("--output-json", type=Path, required=True)
    parser.add_argument("--lexicon", default=str(default_lexicon_path()))
    parser.add_argument("--worlds", type=int, default=8)
    parser.add_argument("--wall-cap-seconds", type=float, default=7200.0)
    args = parser.parse_args()
    result = audit(args.turn_jsonl, args.output_json, args.lexicon, args.worlds, args.wall_cap_seconds)
    print(json.dumps({key: value for key, value in result.items() if key not in ("replies", "game_summaries")}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
