"""M1163: retrospective measure of root ranking sensitivity to the true opponent rack."""
from __future__ import annotations

import hashlib
import json
import random
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
EXP = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "mitsake"))
sys.path.insert(0, str(EXP))

from scrabble_engine.agents import _board_after, _rank_search_candidates, _tile_key, _tiles_after_play
from scrabble_engine.evaluate import leave_value
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.native_bridge import native_max_play_score_batch
from scrabble_engine.moves import generate_plays
from scrabble_engine.tiles import Tile
from M1127_static_exchange_opportunity_diagnostic import parse_view
from M1144_depth2_eight_trial_screen import action_key

FIX = EXP / "M1163_frozen_public_cohort.json"
OUT = EXP / "M1163_hindsight_root_rack_sensitivity_results.json"
PROGRESS = EXP / "M1163_progress.jsonl"
DISCOVERY = 16


def seed_for(identity: str, world: int) -> int:
    return int.from_bytes(hashlib.sha256(f"M1163|{identity}|{world}".encode()).digest()[:8], "big")


def tile_rack(tokens) -> list[Tile]:
    return [Tile("?", True) if token == "?" else Tile(str(token).upper(), str(token).islower()) for token in tokens]


def move_key_json(move) -> list[list]:
    return [list(item) for item in move.placement_key()]


def digest(value) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def freeze_public_cohort(lexicon) -> list[dict]:
    fixtures = []
    for cluster in range(1, 41):
        summary = json.loads((EXP / f"M1126_depth2_cluster{cluster:02d}.summary.json").read_text(encoding="utf-8"))
        for game_index, game in enumerate(summary["games"]):
            events = [json.loads(line) for line in (EXP / game["trace"]).read_text(encoding="utf-8").splitlines()]
            decisions = []
            pending = None
            for event in events:
                if event.get("event") == "decision_start":
                    pending = event
                elif event.get("event") == "decision_complete" and pending is not None:
                    decisions.append((pending, event))
                    pending = None
            for decision_index, (start, done) in enumerate(decisions):
                if (done.get("engine") != "Mitsake" or int(start["view"]["bag_count"]) < 20
                        or done.get("action", {}).get("kind") != "play"
                        or decision_index + 1 >= len(decisions)):
                    continue
                next_start, _ = decisions[decision_index + 1]
                if next_start.get("engine") != "Quackle Toronto":
                    continue
                raw = start["view"]
                view = parse_view(raw, lexicon)
                if sum(view.unseen.values()) != view.opponent_rack_size + view.bag_count:
                    raise RuntimeError("public unseen inventory mismatch")
                if view.board.tile_count() + len(view.rack) + view.opponent_rack_size + view.bag_count != 100:
                    raise RuntimeError("public tile total mismatch")
                plays = generate_plays(view.board, view.rack, lexicon)
                actual = next((move for move in plays if move.placement_key() == action_key(done["action"])), None)
                roots = _rank_search_candidates(plays, view, candidates=6, candidate_pool="equity")
                if actual is None:
                    raise RuntimeError("recorded Mitsake root action is illegal")
                if actual.placement_key() not in {move.placement_key() for move in roots}:
                    roots = roots[:5] + [actual]
                if not roots:
                    raise RuntimeError("candidate root set is empty")
                identity = digest({"view": raw, "action": done["action"]})
                public_racks = []
                for world in range(DISCOVERY):
                    pool = list(view.unseen.elements())
                    random.Random(seed_for(identity, world)).shuffle(pool)
                    public_racks.append(pool[:view.opponent_rack_size])
                fixtures.append({"cluster": cluster, "game": game_index,
                    "decision_index": decision_index, "next_decision_index": decision_index + 1,
                    "bag_count": int(raw["bag_count"]),
                    "phase": "early" if int(raw["bag_count"]) >= 45 else "middle",
                    "view": raw, "action": done["action"],
                    "root_keys": [move_key_json(move) for move in roots],
                    "public_racks": public_racks, "view_action_hash": identity})
    return fixtures


def evaluate_root(view, move, opponent_racks, lexicon) -> dict:
    after = _board_after(view.board, move)
    reply_scores = [item.max_score for item in native_max_play_score_batch(after, opponent_racks, lexicon)]
    leave = leave_value([_tile_key(tile) for tile in _tiles_after_play(list(view.rack), move.placements)],
                        lexicon_name=lexicon.name)
    return {"root_key": move_key_json(move), "leave": float(leave), "root_score": float(move.score),
            "reply_scores": reply_scores,
            "utilities": [float(move.score) + float(leave) - score for score in reply_scores]}


def ci_cluster(rows: list[dict], field: str, reps: int = 10_000) -> list[float]:
    grouped = defaultdict(list)
    for row in rows:
        grouped[int(row["cluster"])].append(float(row[field]))
    clusters = sorted(grouped)
    rng = random.Random(1163 + sum(map(ord, field)))
    estimates = []
    for _ in range(reps):
        sampled_clusters = [rng.choice(clusters) for _ in clusters]
        sample = [value for cluster in sampled_clusters for value in grouped[cluster]]
        estimates.append(statistics.mean(sample))
    estimates.sort()
    return [estimates[249], estimates[9749]]


def execute(lexicon, fixtures: list[dict]) -> dict:
    rows = []
    PROGRESS.write_text("", encoding="utf-8")
    for fixture_index, fixture in enumerate(fixtures):
        summary = json.loads((EXP / f"M1126_depth2_cluster{fixture['cluster']:02d}.summary.json").read_text(encoding="utf-8"))
        trace_path = EXP / summary["games"][fixture["game"]]["trace"]
        events = [json.loads(line) for line in trace_path.read_text(encoding="utf-8").splitlines()]
        decisions = []
        pending = None
        for event in events:
            if event.get("event") == "decision_start":
                pending = event
            elif event.get("event") == "decision_complete" and pending is not None:
                decisions.append((pending, event))
                pending = None
        next_start, next_done = decisions[fixture["next_decision_index"]]
        if next_start.get("engine") != "Quackle Toronto":
            raise RuntimeError("frozen next actor is not Quackle")
        view = parse_view(fixture["view"], lexicon)
        true_rack = tile_rack(next_start["view"]["rack"])
        if len(true_rack) != view.opponent_rack_size:
            raise RuntimeError("actual next opponent rack size does not match public state")
        if Counter(_tile_key(tile) for tile in true_rack) - view.unseen:
            raise RuntimeError("actual opponent rack is not contained in public unseen inventory")

        plays = generate_plays(view.board, view.rack, lexicon)
        actual = next((move for move in plays if move.placement_key() == action_key(fixture["action"])), None)
        roots = _rank_search_candidates(plays, view, candidates=6, candidate_pool="equity")
        if actual is None:
            raise RuntimeError("frozen recorded action failed legal replay")
        if actual.placement_key() not in {move.placement_key() for move in roots}:
            roots = roots[:5] + [actual]
        if [move_key_json(move) for move in roots] != fixture["root_keys"]:
            raise RuntimeError("frozen root candidates changed")

        public_racks = [tile_rack(tokens) for tokens in fixture["public_racks"]]
        if any(len(rack) != view.opponent_rack_size for rack in public_racks):
            raise RuntimeError("frozen public rack has wrong size")
        public_evals = [evaluate_root(view, move, public_racks, lexicon) for move in roots]
        exact_evals = [evaluate_root(view, move, [true_rack], lexicon) for move in roots]
        public_means = [statistics.mean(result["utilities"]) for result in public_evals]
        exact_values = [result["utilities"][0] for result in exact_evals]
        public_index = max(range(len(roots)), key=lambda index: (public_means[index], -index))
        oracle_index = max(range(len(roots)), key=lambda index: (exact_values[index], -index))
        actual_index = next(index for index, root in enumerate(roots)
                            if root.placement_key() == actual.placement_key())
        reply_kind = next_done.get("action", {}).get("kind")
        reply_at_max = None
        if reply_kind == "play":
            legal_reply = next((move for move in generate_plays(_board_after(view.board, actual), true_rack, lexicon)
                                if move.placement_key() == action_key(next_done["action"])), None)
            if legal_reply is None:
                raise RuntimeError("recorded actual Quackle reply is illegal")
            max_reply = exact_evals[actual_index]["reply_scores"][0]
            reply_at_max = int(next_done.get("score", 0)) == max_reply
        spread = float(summary["games"][fixture["game"]]["game_summary"]["mitsake_spread"])
        rows.append({"cluster": fixture["cluster"], "game": fixture["game"],
            "decision_index": fixture["decision_index"], "phase": fixture["phase"],
            "outcome": "win" if spread > 0 else "loss" if spread < 0 else "draw",
            "root_count": len(roots), "recorded_root_index": actual_index,
            "public_selected_index": public_index, "oracle_selected_index": oracle_index,
            "root_switch": public_index != oracle_index,
            "retrospective_regret": exact_values[oracle_index] - exact_values[public_index],
            "recorded_root_regret": exact_values[oracle_index] - exact_values[actual_index],
            "public_selected_exact_utility": exact_values[public_index],
            "oracle_exact_utility": exact_values[oracle_index],
            "selected_exact_reply_score": exact_evals[public_index]["reply_scores"][0],
            "actual_quackle_reply_score": float(next_done.get("score", 0)),
            "actual_quackle_reply_kind": reply_kind,
            "actual_quackle_reply_at_max_score": reply_at_max,
            "roots": [{"root_key": public_evals[index]["root_key"],
                       "root_score": public_evals[index]["root_score"],
                       "leave": public_evals[index]["leave"],
                       "public_mean_reply": statistics.mean(public_evals[index]["reply_scores"]),
                       "exact_reply_score": exact_evals[index]["reply_scores"][0],
                       "exact_utility": exact_values[index],
                       "public_mean_utility": public_means[index]} for index in range(len(roots))]})
        PROGRESS.open("a", encoding="utf-8").write(json.dumps({"completed": fixture_index + 1,
            "total": len(fixtures), "cluster": fixture["cluster"]}) + "\n")

    outcome_summary = {}
    for outcome in ("all", "win", "loss"):
        subset = rows if outcome == "all" else [row for row in rows if row["outcome"] == outcome]
        if not subset:
            continue
        play_flags = [float(row["actual_quackle_reply_at_max_score"]) for row in subset
                      if row["actual_quackle_reply_at_max_score"] is not None]
        outcome_summary[outcome] = {"decisions": len(subset),
            "root_switch_rate": statistics.mean(float(row["root_switch"]) for row in subset),
            "root_switch_rate_cluster_ci": ci_cluster(subset, "root_switch"),
            "mean_regret_points": statistics.mean(row["retrospective_regret"] for row in subset),
            "mean_regret_cluster_ci": ci_cluster(subset, "retrospective_regret"),
            "recorded_root_regret_mean": statistics.mean(row["recorded_root_regret"] for row in subset),
            "regret_gt_5_fraction": statistics.mean(row["retrospective_regret"] > 5 for row in subset),
            "actual_quackle_play_replies": len(play_flags),
            "actual_quackle_reply_max_score_fraction": statistics.mean(play_flags) if play_flags else None}
    phases = {phase: {"decisions": sum(row["phase"] == phase for row in rows),
                      "root_switch_rate": statistics.mean(float(row["root_switch"]) for row in rows if row["phase"] == phase),
                      "mean_regret_points": statistics.mean(row["retrospective_regret"] for row in rows if row["phase"] == phase)}
              for phase in ("early", "middle")}
    result = {"experiment": "M1163", "status": "COMPLETE_RETROSPECTIVE_HINDSIGHT_DIAGNOSTIC",
              "decisions": len(rows), "clusters": len({row["cluster"] for row in rows}),
              "sampled_public_racks_per_decision": DISCOVERY,
              "outcome_summary": outcome_summary, "phase_summary": phases,
              "records": rows,
              "limitations": ["the exact opponent rack is retrospective private information and cannot drive policy",
                              "restricted six-root set; not the full legal move space",
                              "one-reply score proxy omits own counterplay, draws, and game-winning value",
                              "outcome-stratified analysis is confounded"],
              "sha256": {str(path): hashlib.sha256(path.read_bytes()).hexdigest()
                         for path in (Path(__file__), Path(default_lexicon_path()),
                                      ROOT / "mitsake/scrabble_engine/agents.py",
                                      ROOT / "mitsake/scrabble_native/src/lib.rs")}}
    OUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    return result


def main() -> int:
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("preflight", "execute"))
    args = parser.parse_args()
    if any(path.exists() for path in (OUT,)):
        raise RuntimeError("refusing to overwrite M1163 results")
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    if args.mode == "preflight":
        if FIX.exists() or PROGRESS.exists():
            raise RuntimeError("refusing to overwrite M1163 preflight artifacts")
        fixtures = freeze_public_cohort(lexicon)
        FIX.write_text(json.dumps({"experiment": "M1163", "status": "PUBLIC_COHORT_FROZEN_BEFORE_HIDDEN_RACK_READ",
            "fixtures": fixtures, "sha256": {str(path): hashlib.sha256(path.read_bytes()).hexdigest()
                for path in (Path(__file__), Path(default_lexicon_path()), ROOT / "mitsake/scrabble_engine/agents.py")}},
            indent=2) + "\n", encoding="utf-8")
        print(json.dumps({"status": "PUBLIC_COHORT_FROZEN", "decisions": len(fixtures),
                          "clusters": len({row["cluster"] for row in fixtures}),
                          "phase_counts": dict(Counter(row["phase"] for row in fixtures))}, indent=2))
        return 0
    if not FIX.exists() or PROGRESS.exists():
        raise RuntimeError("M1163 requires a frozen public cohort and no prior execution")
    frozen = json.loads(FIX.read_text(encoding="utf-8"))
    result = execute(lexicon, frozen["fixtures"])
    print(json.dumps({key: value for key, value in result.items() if key != "records"}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
