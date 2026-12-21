"""M1229: outcome-stratified bingo opportunity and conversion audit."""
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
OUT = EXP / "M1229_magpie_bingo_opportunity_results.json"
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


def pct(values: list[float], q: float) -> float:
    values = sorted(values)
    at = (len(values) - 1) * q
    lo = int(at)
    hi = min(lo + 1, len(values) - 1)
    return values[lo] + (values[hi] - values[lo]) * (at - lo)


def summarize(rows: list[dict], seed: int) -> dict:
    clusters: dict[int, list[dict]] = defaultdict(list)
    for row in rows:
        clusters[row["cluster"]].append(row)
    ids = sorted(clusters)
    turns = sum(len(group) for group in clusters.values())
    available = sum(sum(row["available"] for row in group) for group in clusters.values())
    selected = sum(sum(row["selected"] for row in group) for group in clusters.values())
    rng = random.Random(seed)
    draws = []
    for _ in range(20_000):
        sample = [clusters[rng.choice(ids)] for _ in ids]
        n = sum(map(len, sample))
        a = sum(sum(row["available"] for row in group) for group in sample)
        s = sum(sum(row["selected"] for row in group) for group in sample)
        if n and a:
            draws.append((a / n, s / a))
    return {
        "decisions": turns,
        "available_bingo_decisions": available,
        "selected_bingo_decisions": selected,
        "availability_rate": available / turns if turns else None,
        "availability_rate_cluster_bootstrap_95": [pct([x[0] for x in draws], q) for q in (0.025, 0.975)] if draws else None,
        "selection_given_available": selected / available if available else None,
        "selection_given_available_cluster_bootstrap_95": [pct([x[1] for x in draws], q) for q in (0.025, 0.975)] if draws else None,
        "clusters": len(ids),
    }


def bootstrap_win_loss_difference(rows: list[dict], metric: str, seed: int) -> list[float]:
    clusters: dict[int, list[dict]] = defaultdict(list)
    for row in rows:
        clusters[row["cluster"]].append(row)
    ids = sorted(clusters)
    rng = random.Random(seed)
    differences = []
    for _ in range(20_000):
        sample = [row for _ in ids for row in clusters[rng.choice(ids)]]
        rates = {}
        for outcome in ("magpie_win", "magpie_loss"):
            subset = [row for row in sample if row["outcome"] == outcome]
            denominator = (len(subset) if metric == "availability_rate"
                           else sum(row["available"] for row in subset))
            numerator = (sum(row["available"] for row in subset) if metric == "availability_rate"
                         else sum(row["selected"] for row in subset))
            if denominator:
                rates[outcome] = numerator / denominator
        if len(rates) == 2:
            differences.append(rates["magpie_win"] - rates["magpie_loss"])
    return [pct(differences, q) for q in (0.025, 0.975)] if differences else []


def main() -> int:
    lexicon_path = Path(default_lexicon_path())
    lexicon = get_cached_lexicon(str(lexicon_path))
    events = [json.loads(line) for line in TRACE.read_text(encoding="utf-8").splitlines()]
    ends = [e for e in events if e.get("event_type") == "game_end"]
    end_by_game = {(int(e["source_seed"]), int(e["magpie_seat"])): e for e in ends}
    seats: dict[int, set[int]] = defaultdict(set)
    for e in ends:
        seats[int(e["source_seed"])].add(int(e["magpie_seat"]))
    if len(end_by_game) != 80 or len(seats) != 40 or any(s != {0, 1} for s in seats.values()):
        raise ValueError("expected 40 complete seat-swapped clusters keyed by seed and MAGPIE seat")

    rows = []
    legal_checked = 0
    for turn in (e for e in events if e.get("event_type") == "completed_decision"):
        view = view_from(turn["public_view_before"], lexicon)
        moves = generate_plays(view.board, view.rack, lexicon)
        bingoes = [move for move in moves if len(move.placements) == 7]
        chosen = None
        if turn["move_kind"] == "play":
            parsed = parse_macondo_play_line(view.board, turn["move"], lexicon)
            chosen = next((move for move in moves if move.placement_key() == parsed.placement_key()), None)
            if chosen is None:
                raise ValueError(f"recorded play absent from exact legal set at seed={turn['source_seed']} turn={turn['turn_index']}")
            legal_checked += 1
        end = end_by_game[(int(turn["source_seed"]), int(turn["magpie_seat"]))]
        winner = end["winner"]
        outcome = "draw" if winner is None else "magpie_win" if int(winner) == int(turn["magpie_seat"]) else "magpie_loss"
        bag = int(turn["public_view_before"]["bag_count"])
        rows.append({
            "cluster": int(turn["source_seed"]), "actor": turn["actor"], "outcome": outcome,
            "phase": "early" if bag > 45 else "middle" if bag > 20 else "late",
            "is_play": chosen is not None,
            "available": bool(bingoes), "selected": bool(chosen and len(chosen.placements) == 7),
        })

    strata = {}
    actors = sorted({row["actor"] for row in rows})
    for actor in actors:
        strata[actor] = {}
        for outcome in ("magpie_win", "magpie_loss", "draw"):
            for phase in ("early", "middle", "late"):
                subset = [r for r in rows if r["actor"] == actor and r["outcome"] == outcome and r["phase"] == phase]
                if subset:
                    strata[actor][f"{outcome}_{phase}"] = summarize(subset, 122900 + sum(map(ord, actor + outcome + phase)))
    differences = {}
    for actor in actors:
        differences[actor] = {}
        for phase in ("early", "middle", "late"):
            subset = [r for r in rows if r["actor"] == actor and r["phase"] == phase
                      and r["outcome"] in ("magpie_win", "magpie_loss")]
            if subset:
                differences[actor][phase] = {}
                for metric in ("availability_rate", "selection_given_available"):
                    differences[actor][phase][metric] = {
                        "magpie_win_minus_loss": (
                            (lambda w, l: w - l)(
                                sum(r["available"] for r in subset if r["outcome"] == "magpie_win")
                                / max(1, sum(r["outcome"] == "magpie_win" for r in subset)),
                                sum(r["available"] for r in subset if r["outcome"] == "magpie_loss")
                                / max(1, sum(r["outcome"] == "magpie_loss" for r in subset))
                            ) if metric == "availability_rate" else
                            (sum(r["selected"] for r in subset if r["outcome"] == "magpie_win")
                             / max(1, sum(r["available"] for r in subset if r["outcome"] == "magpie_win")))
                            - (sum(r["selected"] for r in subset if r["outcome"] == "magpie_loss")
                               / max(1, sum(r["available"] for r in subset if r["outcome"] == "magpie_loss")))
                        ),
                        "cluster_bootstrap_95": bootstrap_win_loss_difference(
                            subset, metric, 122950 + sum(map(ord, actor + phase + metric))
                        ),
                    }
    result = {
        "experiment": "M1229",
        "status": "RETROSPECTIVE_EXACT_RACK_BINGO_OPPORTUNITY_DIAGNOSTIC",
        "trace": TRACE.name,
        "trace_sha256": hashlib.sha256(TRACE.read_bytes()).hexdigest(),
        "lexicon": {"filename": lexicon_path.name,
                    "sha256": hashlib.sha256(lexicon_path.read_bytes()).hexdigest()},
        "games": len(end_by_game), "clusters": len(seats),
        "outcome_join_key": ["source_seed", "magpie_seat"],
        "bootstrap_replicates": 20_000,
        "decisions_total": len(rows), "legal_play_decisions_reconstructed": legal_checked,
        "nonplay_decisions_included": sum(not row["is_play"] for row in rows),
        "strata": strata, "win_loss_differences": differences,
        "limitations": [
            "outcome-stratified retrospective associations are not causal",
            "selection conditional on a legal bingo is not an equity or win-probability measure",
            "bootstrap resamples 40 source-seed clusters, retaining both seat-swapped games",
            "passes and exchanges are included as non-conversions when a legal bingo exists",
        ],
    }
    OUT.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"games": result["games"], "clusters": result["clusters"], "legal_checked": legal_checked, "strata": strata}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
