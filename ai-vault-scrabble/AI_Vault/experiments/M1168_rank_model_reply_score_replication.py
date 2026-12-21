"""M1168: independent replication of rank-policy reply-score prediction."""
from __future__ import annotations

import hashlib
import json
import math
import random
import statistics
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
EXP = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "mitsake"))
sys.path.insert(0, str(EXP))

from scrabble_engine.agents import _board_after, _tile_key, _tiles_after_play
from scrabble_engine.evaluate import leave_value
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import generate_plays, tie_key
from scrabble_engine.opponent_belief import _subtract
from scrabble_engine.tiles import Tile
from M1127_static_exchange_opportunity_diagnostic import parse_view
from M1144_depth2_eight_trial_screen import action_key

FIX = EXP / "M1168_frozen_public_fixtures.json"
OUT = EXP / "M1168_rank_model_reply_score_replication_results.json"
PROGRESS = EXP / "M1168_progress.jsonl"
LAMBDA = 0.262
RACK_SAMPLES = 64


def tile_rack(tokens) -> list[Tile]:
    return [Tile("?", True) if token == "?" else Tile(str(token).upper(), str(token).islower()) for token in tokens]


def digest(value) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def seed_for(identity: str, sample: int) -> int:
    return int.from_bytes(hashlib.sha256(f"M1168|{identity}|{sample}".encode()).digest()[:8], "big")


def pairs(path: Path) -> list[tuple[dict, dict]]:
    events = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
    out = []
    pending = None
    for event in events:
        if event.get("event") == "decision_start":
            pending = event
        elif event.get("event") == "decision_complete" and pending is not None:
            out.append((pending, event))
            pending = None
    return out


def freeze(lexicon) -> list[dict]:
    fixtures = []
    for cluster in range(1, 13):
        target_phase = "early" if cluster <= 6 else "middle"
        summary = json.loads((EXP / f"M1126_control_cluster{cluster:02d}.summary.json").read_text(encoding="utf-8"))
        found = None
        for game_index, game in enumerate(summary["games"]):
            trace = EXP / game["trace"]
            decisions = pairs(trace)
            for index in range(len(decisions) - 1):
                (start, done), (reply_start, reply_done) = decisions[index:index + 2]
                if (start.get("engine") != "Mitsake" or reply_start.get("engine") != "Quackle Toronto"
                        or done.get("action", {}).get("kind") != "play"
                        or reply_done.get("action", {}).get("kind") != "play"):
                    continue
                bag = int(start["view"]["bag_count"])
                if target_phase == "early" and bag < 45:
                    continue
                if target_phase == "middle" and not 20 <= bag < 45:
                    continue
                view = parse_view(start["view"], lexicon)
                legal = generate_plays(view.board, view.rack, lexicon)
                if not any(move.placement_key() == action_key(done["action"]) for move in legal):
                    raise RuntimeError(f"recorded root is illegal c{cluster}g{game_index}")
                identity = digest({"view": start["view"], "root_action": done["action"],
                                   "cluster": cluster, "game": game_index, "decision": index})
                found = {"cluster": cluster, "game": game_index, "phase": target_phase,
                         "trace": str(trace), "quackle_decision": index + 1,
                         "view": start["view"], "root_action": done["action"],
                         "identity": identity,
                         "sample_seeds": [seed_for(identity, s) for s in range(RACK_SAMPLES)]}
                break
            if found:
                break
        if not found:
            raise RuntimeError(f"no eligible public {target_phase} view in cluster {cluster}")
        fixtures.append(found)
    return fixtures


def expected_reply_score(board, rack, lexicon) -> tuple[float, int, int]:
    plays = generate_plays(board, rack, lexicon)
    if not plays:
        return 0.0, 0, 0
    ranked = []
    for move in plays:
        leave = leave_value([_tile_key(tile) for tile in _tiles_after_play(list(rack), move.placements)],
                            lexicon_name=lexicon.name)
        ranked.append((float(move.score) + float(leave), float(move.score), tie_key(move)))
    ranked.sort(key=lambda item: (item[0], item[1], item[2]), reverse=True)
    weights = [math.exp(-LAMBDA * rank) for rank in range(len(ranked))]
    denominator = math.fsum(weights)
    mean_score = math.fsum(weight * row[1] for weight, row in zip(weights, ranked)) / denominator
    return mean_score, int(round(max(row[1] for row in ranked))), len(plays)


def run_fixture(fixture: dict, lexicon) -> dict:
    view = parse_view(fixture["view"], lexicon)
    roots = generate_plays(view.board, view.rack, lexicon)
    root = next((move for move in roots if move.placement_key() == action_key(fixture["root_action"])), None)
    if root is None:
        raise RuntimeError("frozen Mitsake action failed legal replay")
    board = _board_after(view.board, root)
    events = pairs(Path(fixture["trace"]))
    reply_start, reply_done = events[fixture["quackle_decision"]]
    if reply_start.get("engine") != "Quackle Toronto" or reply_done.get("action", {}).get("kind") != "play":
        raise RuntimeError("frozen reply actor/action changed")
    true_rack = tile_rack(reply_start["view"]["rack"])
    true_counts = Counter(_tile_key(tile) for tile in true_rack)
    if len(true_rack) != view.opponent_rack_size or _subtract(Counter(view.unseen), true_counts) is None:
        raise RuntimeError("Quackle exact rack violates frozen public inventory")
    actual = next((move for move in generate_plays(board, true_rack, lexicon)
                   if move.placement_key() == action_key(reply_done["action"])), None)
    if actual is None or int(reply_done.get("score", -9999)) != int(actual.score):
        raise RuntimeError("actual Quackle reply fails exact-rack legality/score audit")

    predictions = []
    legal_counts = []
    for sample_seed in fixture["sample_seeds"]:
        rng = random.Random(sample_seed)
        pool = [token for token, amount in sorted(Counter(view.unseen).items()) for _ in range(amount)]
        sampled = rng.sample(pool, view.opponent_rack_size)
        mean_score, max_score, legal_count = expected_reply_score(board, tile_rack(sampled), lexicon)
        predictions.append((mean_score, float(max_score)))
        legal_counts.append(legal_count)
    public_rank = statistics.mean(row[0] for row in predictions)
    public_max = statistics.mean(row[1] for row in predictions)
    exact_rank, exact_max, exact_legal_count = expected_reply_score(board, true_rack, lexicon)
    actual_score = float(actual.score)
    return {"cluster": fixture["cluster"], "game": fixture["game"], "phase": fixture["phase"],
            "actual_reply_score": actual_score,
            "public_rank_prediction": public_rank, "public_maxscore_prediction": public_max,
            "public_rank_abs_error": abs(public_rank - actual_score),
            "public_maxscore_abs_error": abs(public_max - actual_score),
            "rank_gain_vs_maxscore": abs(public_max - actual_score) - abs(public_rank - actual_score),
            "exact_rack_rank_prediction": exact_rank, "exact_rack_maxscore_prediction": float(exact_max),
            "exact_rack_rank_abs_error": abs(exact_rank - actual_score),
            "exact_rack_maxscore_abs_error": abs(float(exact_max) - actual_score),
            "mean_legal_replies_public": statistics.mean(legal_counts),
            "legal_replies_exact": exact_legal_count,
            "public_prediction_difference": abs(public_rank - public_max),
            "actual_move_rank": None}


def cluster_ci(rows: list[dict], field: str, reps: int = 10_000) -> list[float]:
    grouped: dict[int, list[float]] = defaultdict(list)
    for row in rows:
        grouped[int(row["cluster"])].append(float(row[field]))
    clusters = sorted(grouped)
    rng = random.Random(1167 + sum(map(ord, field)))
    estimates = []
    for _ in range(reps):
        chosen = [rng.choice(clusters) for _ in clusters]
        estimates.append(statistics.mean(value for cluster in chosen for value in grouped[cluster]))
    estimates.sort()
    return [estimates[249], estimates[9749]]


def main() -> int:
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("preflight", "execute"))
    args = parser.parse_args()
    if args.mode == "preflight":
        if any(path.exists() for path in (FIX, OUT, PROGRESS)):
            raise RuntimeError("refusing to overwrite M1168 artifacts")
        lexicon = get_cached_lexicon(str(default_lexicon_path()))
        fixtures = freeze(lexicon)
        if len(fixtures) != 12 or sum(row["phase"] == "early" for row in fixtures) != 6:
            raise RuntimeError("M1168 frozen cohort failed 12-view 6/6 phase requirement")
        FIX.write_text(json.dumps({"experiment": "M1168", "status": "PUBLIC_COHORT_FROZEN_BEFORE_REPLY_LABEL_READ",
                                   "fixtures": fixtures}, indent=2) + "\n", encoding="utf-8")
        print(json.dumps({"status": "PUBLIC_COHORT_FROZEN", "views": len(fixtures),
                          "clusters": len({row["cluster"] for row in fixtures}),
                          "phases": {phase: sum(row["phase"] == phase for row in fixtures) for phase in ("early", "middle")}}, indent=2))
        return 0
    if not FIX.exists() or OUT.exists() or PROGRESS.exists():
        raise RuntimeError("M1168 execute requires fresh frozen artifacts")
    started = time.perf_counter()
    frozen = json.loads(FIX.read_text(encoding="utf-8"))
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    rows = []
    for index, fixture in enumerate(frozen["fixtures"]):
        row = run_fixture(fixture, lexicon)
        rows.append(row)
        with PROGRESS.open("a", encoding="utf-8") as stream:
            stream.write(json.dumps({"completed": index + 1, "total": len(frozen["fixtures"]),
                                     "cluster": row["cluster"], "phase": row["phase"]}) + "\n")
    improvement = statistics.mean(row["rank_gain_vs_maxscore"] for row in rows)
    ci = cluster_ci(rows, "rank_gain_vs_maxscore")
    changed = sum(row["public_prediction_difference"] >= 1.0 for row in rows)
    phase_summary = {phase: {"views": sum(row["phase"] == phase for row in rows),
                             "rank_mae": statistics.mean(row["public_rank_abs_error"] for row in rows if row["phase"] == phase),
                             "maxscore_mae": statistics.mean(row["public_maxscore_abs_error"] for row in rows if row["phase"] == phase)}
                     for phase in ("early", "middle")}
    phase_gains = {phase: phase_summary[phase]["maxscore_mae"] - phase_summary[phase]["rank_mae"] for phase in phase_summary}
    advance = improvement >= 1.0 and ci[0] > 0.0 and changed >= 3 and all(value >= 0 for value in phase_gains.values())
    result = {"experiment": "M1168", "status": "COMPLETE_REPLY_SCORE_PREDICTION_REPLICATION",
              "views": len(rows), "clusters": len({row["cluster"] for row in rows}),
              "rank_public_mae": statistics.mean(row["public_rank_abs_error"] for row in rows),
              "maxscore_public_mae": statistics.mean(row["public_maxscore_abs_error"] for row in rows),
              "rank_mae_reduction": improvement, "cluster_bootstrap_95_ci": ci,
              "rank_prediction_diff_ge_1_count": changed,
              "rank_exact_rack_mae": statistics.mean(row["exact_rack_rank_abs_error"] for row in rows),
              "maxscore_exact_rack_mae": statistics.mean(row["exact_rack_maxscore_abs_error"] for row in rows),
              "phase_summary": phase_summary, "phase_mae_gains": phase_gains,
              "runtime_seconds": time.perf_counter() - started, "advance": advance,
              "records": rows,
              "limitations": ["12 development positions from 12 control-arm clusters",
                              "immediate reply score only; does not evaluate root choice or wins",
                              "Mitsake public-uniform opponent rack samples", "rank policy fixed from M1165 and Quackle/KLV2 mismatch remains"],
              "sha256": {str(path): hashlib.sha256(path.read_bytes()).hexdigest()
                         for path in (Path(__file__), FIX, Path(default_lexicon_path()),
                                      ROOT / "mitsake/scrabble_engine/evaluate.py",
                                      ROOT / "mitsake/scrabble_engine/moves.py")}}
    OUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in result.items() if key != "records"}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
