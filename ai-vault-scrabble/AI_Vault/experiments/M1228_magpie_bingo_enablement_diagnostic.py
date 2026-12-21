"""Outcome-stratified public-board replay diagnostic for M1089 MAGPIE bingos.

The opponent's own rack is read only from its actor-only view after the turn,
for retrospective legality checking. The artifact stores no rack, board, or
move identities.
"""
from __future__ import annotations

import hashlib
import json
import random
import statistics
from collections import defaultdict
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
MITSAKE = ROOT / "mitsake"
EXP = Path(__file__).resolve().parent
TRACE = EXP / "M1089_magpie_progress.jsonl"
OUT = EXP / "M1228_magpie_bingo_enablement_results.json"
sys.path.insert(0, str(MITSAKE))

from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.m692_public_data import deserialize_view
from scrabble_engine.macondo_move import parse_macondo_play_line
from scrabble_engine.moves import generate_plays


def public_view(raw: dict, lexicon):
    data = {
        "board": raw["board"],
        "rack": raw["rack"],
        "unseen": raw["unseen"],
        "opponent_rack_size": int(raw["opponent_rack_size"]),
        "bag_count": int(raw["bag_count"]),
        "scores": raw["scores"],
        "player": int(raw["player"]),
        "endgame_mode": raw["endgame_mode"],
        "consecutive_zeros": int(raw["consecutive_zeros"]),
    }
    return deserialize_view(data, lexicon)


def percentile(values: list[float], q: float) -> float:
    values = sorted(values)
    at = (len(values) - 1) * q
    lo, hi = int(at), min(int(at) + 1, len(values) - 1)
    return values[lo] + (values[hi] - values[lo]) * (at - lo)


def bootstrap_rate(rows: list[dict], key: str, seed: int) -> list[float]:
    clusters: dict[int, list[dict]] = defaultdict(list)
    for row in rows:
        clusters[row["cluster"]].append(row)
    ids = sorted(clusters)
    rng = random.Random(seed)
    rates = []
    for _ in range(20_000):
        sampled = [row for _ in ids for row in clusters[rng.choice(ids)]]
        rates.append(sum(bool(row[key]) for row in sampled) / len(sampled))
    return [percentile(rates, 0.025), percentile(rates, 0.975)]


def bootstrap_phase_difference(rows: list[dict], actor: str, phase: str, seed: int) -> list[float]:
    clusters: dict[int, list[dict]] = defaultdict(list)
    for row in rows:
        if row["actor"] == actor and row["phase"] == phase:
            clusters[row["cluster"]].append(row)
    ids = sorted(clusters)
    rng = random.Random(seed)
    differences = []
    for _ in range(20_000):
        sampled = [row for _ in ids for row in clusters[rng.choice(ids)]]
        rates = {}
        for outcome in ("magpie_win", "magpie_loss"):
            subset = [row for row in sampled if row["outcome"] == outcome]
            if not subset:
                break
            rates[outcome] = sum(row["is_bingo"] for row in subset) / len(subset)
        if len(rates) == 2:
            differences.append(rates["magpie_win"] - rates["magpie_loss"])
    return [percentile(differences, 0.025), percentile(differences, 0.975)]


def main() -> int:
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    events = [json.loads(line) for line in TRACE.read_text(encoding="utf-8").splitlines()]
    end_events = [e for e in events if e.get("event_type") == "game_end"]
    game_end = {(e["source_seed"], e["magpie_seat"]): e for e in end_events}
    seats_by_seed: dict[int, set[int]] = defaultdict(set)
    for end in end_events:
        seats_by_seed[int(end["source_seed"])].add(int(end["magpie_seat"]))
    if (len(end_events) != 80 or len(game_end) != 80 or len(seats_by_seed) != 40
            or any(seats != {0, 1} for seats in seats_by_seed.values())):
        raise ValueError("M1089 game-end join must contain 40 complete seat-swapped seed clusters")
    turns = [e for e in events if e.get("event_type") == "completed_decision"]
    records = []
    phase_rows = []
    for i, turn in enumerate(turns):
        if turn["move_kind"] != "play":
            continue
        current = public_view(turn["public_view_before"], lexicon)
        actual = parse_macondo_play_line(current.board, turn["move"], lexicon)
        end = game_end[(turn["source_seed"], turn["magpie_seat"])]
        if end["winner"] is None:
            outcome = "draw"
        elif end["winner"] == turn["magpie_seat"]:
            outcome = "magpie_win"
        else:
            outcome = "magpie_loss"
        phase = "early" if current.bag_count > 45 else "middle" if current.bag_count > 20 else "late"
        phase_rows.append({
            "cluster": int(turn["source_seed"]), "actor": turn["actor"],
            "outcome": outcome, "phase": phase, "is_bingo": len(actual.placements) == 7,
        })
        if turn["actor"] != "MAGPIE":
            continue
        if len(actual.placements) != 7:
            continue
        preceding = turns[i - 1] if i else None
        if (preceding is None or preceding["source_seed"] != turn["source_seed"]
                or preceding["magpie_seat"] != turn["magpie_seat"]):
            continue
        if preceding["actor"] != "Mitsake champion" or preceding["move_kind"] != "play":
            continue
        prior = public_view(preceding["public_view_before"], lexicon)
        possible = generate_plays(prior.board, current.rack, lexicon)
        key = actual.placement_key()
        prior_action = next((move for move in possible if move.placement_key() == key), None)
        records.append({
            "cluster": int(turn["source_seed"]),
            "outcome": outcome,
            "newly_enabled": prior_action is None,
            "preexisting": prior_action is not None,
            "actual_score": int(turn["move_score"]),
            "prior_score": int(prior_action.score) if prior_action is not None else None,
        })

    by_outcome = {}
    for outcome in ("magpie_win", "magpie_loss", "draw"):
        subset = [row for row in records if row["outcome"] == outcome]
        if not subset:
            continue
        by_outcome[outcome] = {
            "eligible_bingos": len(subset),
            "newly_enabled": sum(row["newly_enabled"] for row in subset),
            "newly_enabled_rate": sum(row["newly_enabled"] for row in subset) / len(subset),
            "newly_enabled_rate_cluster_bootstrap_95": bootstrap_rate(
                subset, "newly_enabled", 1228 + len(outcome)
            ),
            "preexisting": sum(row["preexisting"] for row in subset),
            "mean_actual_score": statistics.mean(row["actual_score"] for row in subset),
            "mean_score_before_if_preexisting": statistics.mean(
                row["prior_score"] for row in subset if row["prior_score"] is not None
            ) if any(row["prior_score"] is not None for row in subset) else None,
        }

    result = {
        "experiment": "M1228",
        "status": "RETROSPECTIVE_PUBLIC_BOARD_BINGO_ENABLEMENT_DIAGNOSTIC",
        "trace": TRACE.name,
        "trace_sha256": hashlib.sha256(TRACE.read_bytes()).hexdigest(),
        "games": len(game_end),
        "clusters": len(seats_by_seed),
        "outcome_join_key": ["source_seed", "magpie_seat"],
        "eligible_magpie_bingos_after_mitsake_play": len(records),
        "phase_bingo_rates": {},
        "by_magpie_game_outcome": by_outcome,
        "cluster_unit": "M1089 source seed, retaining both seat-swapped games",
        "bootstrap_replicates": 20_000,
        "hidden_information": "MAGPIE rack read only from its actor-only view for retrospective legality; no hidden-state fields emitted",
        "limitations": [
            "This is outcome-stratified retrospective association, not causal attribution.",
            "A bingo newly legal after one Mitsake play may also have been enabled by earlier plays.",
            "It does not estimate whether the opponent would choose the bingo under public information.",
            "The panel compares only the pinned MAGPIE 0.2.0 profile and current champion on that host.",
        ],
    }
    for actor in ("Mitsake champion", "MAGPIE"):
        result["phase_bingo_rates"][actor] = {}
        for phase in ("early", "middle"):
            result["phase_bingo_rates"][actor][phase] = {}
            for outcome in ("magpie_win", "magpie_loss"):
                subset = [row for row in phase_rows
                          if row["actor"] == actor and row["phase"] == phase
                          and row["outcome"] == outcome]
                result["phase_bingo_rates"][actor][phase][outcome] = {
                    "plays": len(subset),
                    "bingos": sum(row["is_bingo"] for row in subset),
                    "rate": sum(row["is_bingo"] for row in subset) / len(subset),
                    "cluster_bootstrap_95": bootstrap_rate(subset, "is_bingo", 12280 + len(actor) + len(phase) + len(outcome)),
                }
            result["phase_bingo_rates"][actor][phase]["magpie_win_minus_loss_delta"] = {
                "estimate": (
                    result["phase_bingo_rates"][actor][phase]["magpie_win"]["rate"]
                    - result["phase_bingo_rates"][actor][phase]["magpie_loss"]["rate"]
                ),
                "cluster_bootstrap_95": bootstrap_phase_difference(
                    phase_rows, actor, phase, 12290 + len(actor) + len(phase)
                ),
            }
    OUT.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
