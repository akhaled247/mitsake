"""M1231 matched-world one-reply value diagnostic for MAGPIE bingo skips."""
from __future__ import annotations

import hashlib
import json
import random
import sys
import time
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
EXP = Path(__file__).resolve().parent
TRACE = EXP / "M1089_magpie_progress.jsonl"
PREREG = EXP / "M1231_magpie_skipped_bingo_common_world_preregistration.md"
PROGRESS = EXP / "M1231_magpie_skipped_bingo_common_world_progress.jsonl"
OUTPUT = EXP / "M1231_magpie_skipped_bingo_common_world_results.json"
sys.path.insert(0, str(ROOT / "mitsake"))

from scrabble_engine.agents import _board_after, _rollout_trial_value, _sample_tiles
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.m692_public_data import deserialize_view
from scrabble_engine.macondo_move import parse_macondo_play_line
from scrabble_engine.moves import generate_plays
from scrabble_engine.search_stats import SearchStats

WORLD_COUNT = 64
BOOTSTRAP_REPLICATES = 20_000
BOOTSTRAP_SEED = 12_310_001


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


def position_key(seed: int, magpie_seat: int, turn_index: int) -> str:
    material = f"M1231|{seed}|{magpie_seat}|{turn_index}".encode()
    return hashlib.sha256(material).hexdigest()


def world_seed(position_hash: str, world_index: int) -> int:
    material = f"M1231|matched-opponent-rack|{position_hash}|{world_index}".encode()
    return int.from_bytes(hashlib.sha256(material).digest()[:8], "big")


def select_positions(events: list[dict], lexicon) -> tuple[list[dict], set[int], int]:
    ends = [row for row in events if row.get("event_type") == "game_end"]
    end_by_game = {(int(row["source_seed"]), int(row["magpie_seat"])): row for row in ends}
    clusters: dict[int, set[int]] = defaultdict(set)
    for row in ends:
        clusters[int(row["source_seed"])].add(int(row["magpie_seat"]))
    if len(end_by_game) != 80 or len(clusters) != 40 or any(seats != {0, 1} for seats in clusters.values()):
        raise ValueError("M1231 requires all 40 complete M1089 seat-swapped clusters")

    selected = []
    legal_plays_checked = 0
    for turn in (row for row in events if row.get("event_type") == "completed_decision"):
        if turn.get("actor") != "MAGPIE" or turn.get("move_kind") != "play":
            continue
        raw = turn["public_view_before"]
        bag = int(raw["bag_count"])
        if bag > 45:
            phase = "early"
        elif bag > 20:
            phase = "middle"
        else:
            continue
        view = view_from(raw, lexicon)
        if view.player != int(turn["magpie_seat"]):
            raise ValueError("MAGPIE actor seat does not match public view")
        moves = generate_plays(view.board, view.rack, lexicon)
        bingos = [move for move in moves if len(move.placements) == 7]
        parsed = parse_macondo_play_line(view.board, turn["move"], lexicon)
        chosen = next((move for move in moves if move.placement_key() == parsed.placement_key()), None)
        if chosen is None:
            raise ValueError(f"recorded MAGPIE play absent from legal set at turn {turn['turn_index']}")
        legal_plays_checked += 1
        if not bingos or len(chosen.placements) == 7:
            continue
        game_end = end_by_game[(int(turn["source_seed"]), int(turn["magpie_seat"]))]
        winner = game_end["winner"]
        outcome = "draw" if winner is None else "magpie_win" if int(winner) == int(turn["magpie_seat"]) else "magpie_loss"
        best_bingo = max(bingos, key=lambda move: move.score)
        key = position_key(int(turn["source_seed"]), int(turn["magpie_seat"]), int(turn["turn_index"]))
        selected.append({
            "position_hash": key,
            "cluster": int(turn["source_seed"]),
            "outcome": outcome,
            "phase": phase,
            "view": view,
            "treatment": chosen,
            "control": best_bingo,
        })
    if legal_plays_checked != 604:
        raise ValueError(f"expected 604 early/middle MAGPIE play records, got {legal_plays_checked}")
    if len(selected) != 40:
        raise ValueError(f"expected 40 fixed skipped-bingo positions, got {len(selected)}")
    return selected, set(clusters), legal_plays_checked


def evaluate_position(item: dict) -> dict:
    view = item["view"]
    treatment = item["treatment"]
    control = item["control"]
    after_treatment = _board_after(view.board, treatment)
    after_control = _board_after(view.board, control)
    deltas = []
    for index in range(WORLD_COUNT):
        rng = random.Random(world_seed(item["position_hash"], index))
        sampled_rack = _sample_tiles(view.unseen, view.opponent_rack_size, rng)
        treatment_value = _rollout_trial_value(
            view, treatment, after_treatment, sampled_rack,
            reply_eval="max_score", rollout_utility="legacy", stats=SearchStats(),
        )
        control_value = _rollout_trial_value(
            view, control, after_control, sampled_rack,
            reply_eval="max_score", rollout_utility="legacy", stats=SearchStats(),
        )
        deltas.append(float(treatment_value - control_value))
    return {
        "experiment": "M1231",
        "trace_sha256": hashlib.sha256(TRACE.read_bytes()).hexdigest(),
        "lexicon_sha256": hashlib.sha256(Path(default_lexicon_path()).read_bytes()).hexdigest(),
        "preregistration_sha256": hashlib.sha256(PREREG.read_bytes()).hexdigest(),
        "position_hash": item["position_hash"],
        "cluster": item["cluster"],
        "outcome": item["outcome"],
        "phase": item["phase"],
        "world_count": WORLD_COUNT,
        "paired_delta_nonbingo_minus_bingo": deltas,
        "mean_delta": sum(deltas) / len(deltas),
    }


def bootstrap_mean(records: list[dict], all_clusters: set[int], phase: str | None = None) -> list[float]:
    grouped: dict[int, list[float]] = defaultdict(list)
    for row in records:
        if phase is None or row["phase"] == phase:
            grouped[int(row["cluster"])].append(float(row["mean_delta"]))
    cluster_ids = sorted(all_clusters)
    rng = random.Random(BOOTSTRAP_SEED + (0 if phase is None else sum(map(ord, phase))))
    draws = []
    for _ in range(BOOTSTRAP_REPLICATES):
        sampled = [cluster for _ in cluster_ids for cluster in (rng.choice(cluster_ids),)]
        values = [value for cluster in sampled for value in grouped.get(cluster, [])]
        if values:
            draws.append(sum(values) / len(values))
    return [percentile(draws, q) for q in (0.025, 0.975)]


def main() -> int:
    started_total = time.perf_counter()
    if OUTPUT.exists():
        raise FileExistsError(f"refusing to overwrite {OUTPUT}")
    if OUTPUT.with_suffix(".partial").exists():
        raise FileExistsError(f"preserving existing partial aggregate: {OUTPUT.with_suffix('.partial')}")
    lexicon_path = Path(default_lexicon_path())
    lexicon = get_cached_lexicon(str(lexicon_path))
    trace_hash = hashlib.sha256(TRACE.read_bytes()).hexdigest()
    lexicon_hash = hashlib.sha256(lexicon_path.read_bytes()).hexdigest()
    prereg_hash = hashlib.sha256(PREREG.read_bytes()).hexdigest()
    events = [json.loads(line) for line in TRACE.read_text(encoding="utf-8").splitlines()]
    positions, all_clusters, legal_checked = select_positions(events, lexicon)

    completed: dict[str, dict] = {}
    if PROGRESS.exists():
        for line in PROGRESS.read_text(encoding="utf-8").splitlines():
            row = json.loads(line)
            if (row.get("experiment") != "M1231" or row.get("trace_sha256") != trace_hash
                    or row.get("lexicon_sha256") != lexicon_hash
                    or row.get("preregistration_sha256") != prereg_hash
                    or row.get("world_count") != WORLD_COUNT):
                raise ValueError("existing M1231 progress failed provenance; preserved without inference")
            key = row["position_hash"]
            if key in completed or len(row.get("paired_delta_nonbingo_minus_bingo", [])) != WORLD_COUNT:
                raise ValueError("duplicate or incomplete M1231 progress row; preserved without inference")
            completed[key] = row

    position_evaluation_started = time.perf_counter()
    with PROGRESS.open("a", encoding="utf-8", newline="\n") as progress:
        for index, item in enumerate(positions, 1):
            if item["position_hash"] in completed:
                continue
            row = evaluate_position(item)
            progress.write(json.dumps(row, sort_keys=True) + "\n")
            progress.flush()
            completed[row["position_hash"]] = row
            print(json.dumps({"completed_positions": len(completed), "target": len(positions),
                              "last_phase": row["phase"], "last_mean_delta": row["mean_delta"]}), flush=True)

    records = [completed[item["position_hash"]] for item in positions]
    if len(records) != 40 or len(completed) != 40:
        raise ValueError("M1231 aggregate withheld because exactly 40 complete positions are required")
    overall = sum(row["mean_delta"] for row in records) / len(records)
    phase_summary = {}
    for phase in ("early", "middle"):
        rows = [row for row in records if row["phase"] == phase]
        phase_summary[phase] = {
            "positions": len(rows),
            "mean_delta": sum(row["mean_delta"] for row in rows) / len(rows) if rows else None,
            "cluster_bootstrap_95": bootstrap_mean(records, all_clusters, phase),
        }
    result = {
        "experiment": "M1231",
        "status": "RETROSPECTIVE_MATCHED_HIDDEN_RACK_ONE_REPLY_DIAGNOSTIC",
        "trace": TRACE.name,
        "trace_sha256": trace_hash,
        "runner_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "lexicon": {"filename": lexicon_path.name, "sha256": lexicon_hash},
        "preregistration_sha256": prereg_hash,
        "games": 80,
        "source_seed_clusters": 40,
        "completed_decisions": sum(row.get("event_type") == "completed_decision" for row in events),
        "early_middle_magpie_plays_legality_checked": legal_checked,
        "positions": len(records),
        "worlds_per_position": WORLD_COUNT,
        "paired_world_values": len(records) * WORLD_COUNT * 2,
        "mean_delta_nonbingo_minus_best_score_bingo": overall,
        "overall_cluster_bootstrap_95": bootstrap_mean(records, all_clusters),
        "phase_summary": phase_summary,
        "position_results": [{key: value for key, value in row.items()
                              if key not in ("paired_delta_nonbingo_minus_bingo",)}
                             | {"mean_delta": sum(row["paired_delta_nonbingo_minus_bingo"]) / WORLD_COUNT,
                                "world_delta_sd": (sum((x-row["mean_delta"])**2 for x in row["paired_delta_nonbingo_minus_bingo"]) / WORLD_COUNT) ** 0.5}
                             for row in records],
        "elapsed_seconds": round(time.perf_counter() - started_total, 3),
        "position_evaluation_seconds": round(time.perf_counter() - position_evaluation_started, 3),
        "limitations": [
            "one-reply max-score utility is not win probability and omits longer continuation",
            "best-score bingo is not necessarily the highest-equity bingo",
            "the evaluation uses Mitsake's local leave value and fixed maximum-score opponent reply for both arms",
            "retrospective selected positions and outcome associations are not causal",
            "sampled racks are not persisted; paired deltas and deterministic seeds are reproducible from input hashes",
        ],
    }
    temporary = OUTPUT.with_suffix(".partial")
    temporary.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    temporary.replace(OUTPUT)
    print(json.dumps({"status": result["status"], "positions": 40,
                      "mean_delta": overall, "ci": result["overall_cluster_bootstrap_95"],
                      "phases": phase_summary}, indent=2), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
