"""M1230: score-only audit of recorded non-bingo choices when bingo existed."""
from __future__ import annotations

import hashlib
import json
import random
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
EXP = Path(__file__).resolve().parent
TRACE = EXP / "M1089_magpie_progress.jsonl"
OUT = EXP / "M1230_magpie_bingo_score_tradeoff_results.json"
sys.path.insert(0, str(ROOT / "mitsake"))

from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.m692_public_data import deserialize_view
from scrabble_engine.macondo_move import parse_macondo_play_line
from scrabble_engine.moves import generate_plays


def view_from(raw: dict, lexicon):
    return deserialize_view({
        "board": raw["board"], "rack": raw["rack"], "unseen": raw["unseen"],
        "opponent_rack_size": int(raw["opponent_rack_size"]),
        "bag_count": int(raw["bag_count"]), "scores": raw["scores"],
        "player": int(raw["player"]), "endgame_mode": raw["endgame_mode"],
        "consecutive_zeros": int(raw["consecutive_zeros"]),
    }, lexicon)


def percentile(values: list[float], q: float) -> float:
    values = sorted(values)
    at = (len(values) - 1) * q
    lo = int(at)
    hi = min(lo + 1, len(values) - 1)
    return values[lo] + (values[hi] - values[lo]) * (at - lo)


def summary(rows: list[dict], seed: int) -> dict:
    opportunities = [row for row in rows if row["available"]]
    skipped_plays = [row for row in opportunities if row["nonbingo_play"]]
    higher_or_equal = sum(row["chosen_minus_best_bingo"] >= 0 for row in skipped_plays)
    clusters: dict[int, list[dict]] = defaultdict(list)
    for row in rows:
        clusters[row["cluster"]].append(row)
    ids = sorted(clusters)
    rng = random.Random(seed)
    rates = []
    for _ in range(20_000):
        sample = [row for _ in ids for row in clusters[rng.choice(ids)]] if ids else []
        skipped = [row for row in sample if row["available"] and row["nonbingo_play"]]
        if skipped:
            rates.append(sum(row["chosen_minus_best_bingo"] >= 0 for row in skipped) / len(skipped))
    return {
        "bingo_opportunities": len(opportunities),
        "bingo_selected": sum(row["selected"] for row in opportunities),
        "nonbingo_play_skips": len(skipped_plays),
        "pass_or_exchange_skips": sum(row["available"] and not row["selected"] and not row["nonbingo_play"] for row in rows),
        "nonbingo_score_at_least_best_bingo": higher_or_equal,
        "rate_nonbingo_score_at_least_best_bingo": higher_or_equal / len(skipped_plays) if skipped_plays else None,
        "rate_cluster_bootstrap_95": [percentile(rates, q) for q in (0.025, 0.975)] if rates else None,
        "mean_chosen_minus_best_bingo_score": (
            sum(row["chosen_minus_best_bingo"] for row in skipped_plays) / len(skipped_plays)
            if skipped_plays else None
        ),
        "median_chosen_minus_best_bingo_score": (
            percentile([row["chosen_minus_best_bingo"] for row in skipped_plays], 0.5)
            if skipped_plays else None
        ),
        "clusters_with_nonbingo_play_skips": len(ids),
    }


def bootstrap_win_loss_delta(rows: list[dict], seed: int) -> list[float]:
    grouped: dict[int, list[dict]] = defaultdict(list)
    for row in rows:
        grouped[row["cluster"]].append(row)
    ids = sorted(grouped)
    rng = random.Random(seed)
    deltas = []
    for _ in range(20_000):
        sample = [row for _ in ids for row in grouped[rng.choice(ids)]] if ids else []
        rates = {}
        for outcome in ("magpie_win", "magpie_loss"):
            subset = [row for row in sample if row["outcome"] == outcome
                      and row["available"] and row["nonbingo_play"]]
            if subset:
                rates[outcome] = sum(row["chosen_minus_best_bingo"] >= 0 for row in subset) / len(subset)
        if len(rates) == 2:
            deltas.append(rates["magpie_win"] - rates["magpie_loss"])
    return [percentile(deltas, q) for q in (0.025, 0.975)] if deltas else []


def main() -> int:
    lexicon_path = Path(default_lexicon_path())
    lexicon = get_cached_lexicon(str(lexicon_path))
    events = [json.loads(line) for line in TRACE.read_text(encoding="utf-8").splitlines()]
    ends = [row for row in events if row.get("event_type") == "game_end"]
    game_ends = {(int(row["source_seed"]), int(row["magpie_seat"])): row for row in ends}
    seats: dict[int, set[int]] = defaultdict(set)
    for row in ends:
        seats[int(row["source_seed"])].add(int(row["magpie_seat"]))
    if len(game_ends) != 80 or len(seats) != 40 or any(value != {0, 1} for value in seats.values()):
        raise ValueError("expected 40 complete seat-swapped seed clusters")

    rows = []
    legal_checked = 0
    for turn in (row for row in events if row.get("event_type") == "completed_decision"):
        view = view_from(turn["public_view_before"], lexicon)
        moves = generate_plays(view.board, view.rack, lexicon)
        bingos = [move for move in moves if len(move.placements) == 7]
        chosen = None
        if turn["move_kind"] == "play":
            parsed = parse_macondo_play_line(view.board, turn["move"], lexicon)
            chosen = next((move for move in moves if move.placement_key() == parsed.placement_key()), None)
            if chosen is None:
                raise ValueError(f"recorded play absent from legal set: seed={turn['source_seed']} turn={turn['turn_index']}")
            legal_checked += 1
        end = game_ends[(int(turn["source_seed"]), int(turn["magpie_seat"]))]
        winner = end["winner"]
        outcome = "draw" if winner is None else "magpie_win" if int(winner) == int(turn["magpie_seat"]) else "magpie_loss"
        bag = int(turn["public_view_before"]["bag_count"])
        best = max((move.score for move in bingos), default=None)
        is_selected = bool(chosen and len(chosen.placements) == 7)
        rows.append({
            "cluster": int(turn["source_seed"]), "actor": turn["actor"], "outcome": outcome,
            "phase": "early" if bag > 45 else "middle" if bag > 20 else "late",
            "available": bool(bingos), "selected": is_selected,
            "nonbingo_play": bool(bingos and chosen and not is_selected),
            "chosen_minus_best_bingo": (float(chosen.score - best)
                                        if bingos and chosen and not is_selected else None),
        })

    strata = {}
    for actor in sorted({row["actor"] for row in rows}):
        strata[actor] = {}
        for outcome in ("magpie_win", "magpie_loss"):
            for phase in ("early", "middle", "late"):
                subset = [row for row in rows if row["actor"] == actor and row["outcome"] == outcome and row["phase"] == phase]
                if subset:
                    strata[actor][f"{outcome}_{phase}"] = summary(subset, 123000 + sum(map(ord, actor + outcome + phase)))
    win_loss = {}
    for actor in sorted({row["actor"] for row in rows}):
        win_loss[actor] = {}
        for phase in ("early", "middle", "late"):
            subset = [row for row in rows if row["actor"] == actor and row["phase"] == phase
                      and row["outcome"] in ("magpie_win", "magpie_loss")]
            if subset:
                win_summary = summary([r for r in subset if r["outcome"] == "magpie_win"], 123100 + len(phase))
                loss_summary = summary([r for r in subset if r["outcome"] == "magpie_loss"], 123200 + len(phase))
                if win_summary["rate_nonbingo_score_at_least_best_bingo"] is not None and loss_summary["rate_nonbingo_score_at_least_best_bingo"] is not None:
                    win_loss[actor][phase] = {
                        "win_minus_loss_rate_delta": (win_summary["rate_nonbingo_score_at_least_best_bingo"]
                                                       - loss_summary["rate_nonbingo_score_at_least_best_bingo"]),
                        "cluster_bootstrap_95": bootstrap_win_loss_delta(subset, 123300 + sum(map(ord, actor + phase))),
                    }

    result = {
        "experiment": "M1230",
        "status": "RETROSPECTIVE_EXACT_RACK_BINGO_SCORE_TRADEOFF_DIAGNOSTIC",
        "trace": TRACE.name,
        "trace_sha256": hashlib.sha256(TRACE.read_bytes()).hexdigest(),
        "lexicon": {"filename": lexicon_path.name,
                    "sha256": hashlib.sha256(lexicon_path.read_bytes()).hexdigest()},
        "games": len(game_ends), "clusters": len(seats),
        "outcome_join_key": ["source_seed", "magpie_seat"],
        "decisions_total": sum(row.get("event_type") == "completed_decision" for row in events),
        "legal_play_decisions_reconstructed": legal_checked,
        "bootstrap_replicates": 20_000,
        "strata": strata, "win_loss_differences": win_loss,
        "limitations": [
            "immediate score comparison omits leave quality, premium-square control, opponent replies, and win probability",
            "outcome-stratified retrospective associations are confounded and not causal",
            "passes and exchanges are counted separately as bingo skips, without a chosen-play score",
            "results store only aggregate counts and statistics, no rack, board, or move identities",
            "bootstrap resamples 40 source-seed clusters retaining both seat-swapped games",
        ],
    }
    OUT.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"games": result["games"], "clusters": result["clusters"],
                      "decisions": result["decisions_total"], "legal_checked": legal_checked,
                      "strata": strata, "win_loss_differences": win_loss}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
