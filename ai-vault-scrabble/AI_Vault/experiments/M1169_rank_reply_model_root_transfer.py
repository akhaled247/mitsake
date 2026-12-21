"""M1169: public rank-policy reply estimates vs max-score roots."""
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

from scrabble_engine.agents import _board_after, _rank_search_candidates, _tile_key, _tiles_after_play
from scrabble_engine.evaluate import leave_value
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import generate_plays, tie_key
from scrabble_engine.opponent_belief import _subtract
from scrabble_engine.tiles import Tile
from M1127_static_exchange_opportunity_diagnostic import parse_view
from M1144_depth2_eight_trial_screen import action_key

FIX = EXP / "M1169_frozen_public_fixtures.json"
OUT = EXP / "M1169_rank_reply_model_root_transfer_results.json"
PROGRESS = EXP / "M1169_progress.jsonl"
LAMBDA = 0.262
RACK_SAMPLES = 32


def key_json(move) -> list[list]:
    return [list(item) for item in move.placement_key()]


def tile_rack(tokens) -> list[Tile]:
    return [Tile("?", True) if token == "?" else Tile(str(token).upper(), str(token).islower()) for token in tokens]


def digest(value) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def seed_for(identity: str, sample: int) -> int:
    return int.from_bytes(hashlib.sha256(f"M1169|{identity}|{sample}".encode()).digest()[:8], "big")


def pairs(path: Path) -> list[tuple[dict, dict]]:
    events = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
    result = []
    pending = None
    for event in events:
        if event.get("event") == "decision_start":
            pending = event
        elif event.get("event") == "decision_complete" and pending is not None:
            result.append((pending, event))
            pending = None
    return result


def freeze(lexicon) -> list[dict]:
    fixtures = []
    for cluster in range(25, 31):
        summary = json.loads((EXP / f"M1126_control_cluster{cluster:02d}.summary.json").read_text(encoding="utf-8"))
        selected = {}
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
                phase = "early" if bag >= 45 else "middle" if bag >= 20 else None
                if phase is None or phase in selected:
                    continue
                view = parse_view(start["view"], lexicon)
                plays = generate_plays(view.board, view.rack, lexicon)
                actual = next((move for move in plays if move.placement_key() == action_key(done["action"])), None)
                if actual is None:
                    raise RuntimeError(f"recorded root is illegal c{cluster}g{game_index}")
                roots = _rank_search_candidates(plays, view, candidates=6, candidate_pool="equity")
                if actual.placement_key() not in {move.placement_key() for move in roots}:
                    roots = roots[:5] + [actual]
                identity = digest({"view": start["view"], "action": done["action"], "cluster": cluster,
                                   "game": game_index, "decision": index})
                selected[phase] = {"cluster": cluster, "game": game_index, "phase": phase,
                    "trace": str(trace), "quackle_decision": index + 1,
                    "view": start["view"], "root_action": done["action"],
                    "root_keys": [key_json(move) for move in roots], "identity": identity,
                    "sample_seeds": [seed_for(identity, sample) for sample in range(RACK_SAMPLES)]}
            if len(selected) == 2:
                break
        if set(selected) != {"early", "middle"}:
            raise RuntimeError(f"cluster {cluster} lacks one required early/middle public view")
        fixtures.extend(selected[phase] for phase in ("early", "middle"))
    return fixtures


def expected_rank_score(board, rack, lexicon) -> tuple[float, float, int]:
    plays = generate_plays(board, rack, lexicon)
    if not plays:
        return 0.0, 0.0, 0
    ranked = []
    for move in plays:
        leave = leave_value([_tile_key(tile) for tile in _tiles_after_play(list(rack), move.placements)],
                            lexicon_name=lexicon.name)
        ranked.append((float(move.score) + float(leave), float(move.score), tie_key(move)))
    ranked.sort(key=lambda item: (item[0], item[1], item[2]), reverse=True)
    weights = [math.exp(-LAMBDA * rank) for rank in range(len(ranked))]
    expected = math.fsum(weight * row[1] for weight, row in zip(weights, ranked)) / math.fsum(weights)
    return expected, max(row[1] for row in ranked), len(plays)


def evaluate_view(fixture: dict, lexicon) -> dict:
    view = parse_view(fixture["view"], lexicon)
    legal = generate_plays(view.board, view.rack, lexicon)
    actual = next((move for move in legal if move.placement_key() == action_key(fixture["root_action"])), None)
    if actual is None:
        raise RuntimeError("frozen current root is no longer legal")
    roots = _rank_search_candidates(legal, view, candidates=6, candidate_pool="equity")
    if actual.placement_key() not in {move.placement_key() for move in roots}:
        roots = roots[:5] + [actual]
    if [key_json(move) for move in roots] != fixture["root_keys"]:
        raise RuntimeError("frozen root set changed")

    public_pool = [token for token, count in sorted(Counter(view.unseen).items()) for _ in range(count)]
    racks = [tile_rack(random.Random(seed).sample(public_pool, view.opponent_rack_size))
             for seed in fixture["sample_seeds"]]
    root_boards = [_board_after(view.board, move) for move in roots]
    root_leaves = [leave_value([_tile_key(tile) for tile in _tiles_after_play(list(view.rack), move.placements)],
                               lexicon_name=lexicon.name) for move in roots]
    public_rank_values = []
    public_max_values = []
    for board in root_boards:
        pairs_for_root = [expected_rank_score(board, rack, lexicon) for rack in racks]
        if any(count <= 0 for _, _, count in pairs_for_root):
            raise RuntimeError("a sampled rack has no legal reply")
        public_rank_values.append(statistics.mean(row[0] for row in pairs_for_root))
        public_max_values.append(statistics.mean(row[1] for row in pairs_for_root))
    rank_public_util = [float(move.score) + float(leave) - reply
                        for move, leave, reply in zip(roots, root_leaves, public_rank_values)]
    max_public_util = [float(move.score) + float(leave) - reply
                       for move, leave, reply in zip(roots, root_leaves, public_max_values)]
    rank_selected = max(range(len(roots)), key=lambda i: (rank_public_util[i], -i))
    max_selected = max(range(len(roots)), key=lambda i: (max_public_util[i], -i))

    reply_start, reply_done = pairs(Path(fixture["trace"]))[fixture["quackle_decision"]]
    if reply_start.get("engine") != "Quackle Toronto" or reply_done.get("action", {}).get("kind") != "play":
        raise RuntimeError("retrospective exact-rack Quackle play missing")
    true_rack = tile_rack(reply_start["view"]["rack"])
    true_counts = Counter(_tile_key(tile) for tile in true_rack)
    if len(true_rack) != view.opponent_rack_size or _subtract(Counter(view.unseen), true_counts) is None:
        raise RuntimeError("exact rack violates frozen public view")
    true_move = next((move for move in generate_plays(root_boards[roots.index(actual)], true_rack, lexicon)
                      if move.placement_key() == action_key(reply_done["action"])), None)
    if true_move is None or int(reply_done.get("score", -9999)) != int(true_move.score):
        raise RuntimeError("actual reply failed exact-rack legality or score audit")

    exact_rank_values = [expected_rank_score(board, true_rack, lexicon)[0] for board in root_boards]
    exact_rank_util = [float(move.score) + float(leave) - reply
                       for move, leave, reply in zip(roots, root_leaves, exact_rank_values)]
    gain = exact_rank_util[rank_selected] - exact_rank_util[max_selected]
    return {"cluster": fixture["cluster"], "game": fixture["game"], "phase": fixture["phase"],
            "root_count": len(roots), "rank_selected": rank_selected, "maxscore_selected": max_selected,
            "changed": rank_selected != max_selected, "exact_rank_utility_gain": gain,
            "rank_public_utilities": rank_public_util, "maxscore_public_utilities": max_public_util,
            "exact_rank_utilities": exact_rank_util, "root_keys": fixture["root_keys"],
            "actual_reply_score": float(true_move.score), "sampled_racks": len(racks)}


def cluster_ci(rows: list[dict], reps: int = 10_000) -> list[float]:
    grouped: dict[int, list[float]] = defaultdict(list)
    for row in rows:
        grouped[int(row["cluster"])].append(float(row["exact_rank_utility_gain"]))
    clusters = sorted(grouped)
    rng = random.Random(1169)
    estimates = []
    for _ in range(reps):
        selected = [rng.choice(clusters) for _ in clusters]
        estimates.append(statistics.mean(value for cluster in selected for value in grouped[cluster]))
    estimates.sort()
    return [estimates[249], estimates[9749]]


def main() -> int:
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("preflight", "execute"))
    args = parser.parse_args()
    if args.mode == "preflight":
        if any(path.exists() for path in (FIX, OUT, PROGRESS)):
            raise RuntimeError("refusing to overwrite M1169 artifacts")
        lexicon = get_cached_lexicon(str(default_lexicon_path()))
        fixtures = freeze(lexicon)
        if len(fixtures) != 12 or len({row["cluster"] for row in fixtures}) != 6:
            raise RuntimeError("M1169 cohort failed 12-view/six-cluster requirement")
        FIX.write_text(json.dumps({"experiment": "M1169", "status": "PUBLIC_FIXTURES_FROZEN_BEFORE_RACK_LABELS",
                                   "fixtures": fixtures}, indent=2) + "\n", encoding="utf-8")
        print(json.dumps({"status": "PUBLIC_FIXTURES_FROZEN", "views": len(fixtures),
                          "clusters": len({row["cluster"] for row in fixtures}),
                          "phases": {phase: sum(row["phase"] == phase for row in fixtures) for phase in ("early", "middle")}}, indent=2))
        return 0
    if not FIX.exists() or OUT.exists() or PROGRESS.exists():
        raise RuntimeError("M1169 execute requires fresh frozen fixtures")
    started = time.perf_counter()
    frozen = json.loads(FIX.read_text(encoding="utf-8"))
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    rows = []
    for index, fixture in enumerate(frozen["fixtures"]):
        row = evaluate_view(fixture, lexicon)
        rows.append(row)
        with PROGRESS.open("a", encoding="utf-8") as stream:
            stream.write(json.dumps({"completed": index + 1, "total": len(frozen["fixtures"]),
                                     "cluster": row["cluster"], "phase": row["phase"]}) + "\n")
    mean_gain = statistics.mean(row["exact_rank_utility_gain"] for row in rows)
    ci = cluster_ci(rows)
    changed = sum(bool(row["changed"]) for row in rows)
    phase_gains = {phase: statistics.mean(row["exact_rank_utility_gain"] for row in rows if row["phase"] == phase)
                   for phase in ("early", "middle")}
    advance = mean_gain >= 1.0 and ci[0] > 0.0 and changed >= 3 and min(phase_gains.values()) >= -1.0
    result = {"experiment": "M1169", "status": "COMPLETE_RANK_REPLY_ROOT_TRANSFER_SCREEN",
              "views": len(rows), "clusters": len({row["cluster"] for row in rows}),
              "rank_root_changes": changed, "mean_exact_rank_utility_gain": mean_gain,
              "cluster_bootstrap_95_ci": ci, "phase_mean_gain": phase_gains,
              "public_prediction_mean_abs_gap": statistics.mean(
                  abs(row["rank_public_utilities"][row["rank_selected"]] - row["maxscore_public_utilities"][row["maxscore_selected"]])
                  for row in rows),
              "runtime_seconds": time.perf_counter() - started, "advance": advance,
              "records": rows,
              "limitations": ["six-cluster restricted-root development screen", "exact-rack scoring uses a modeled reply policy",
                              "proxy utility is not observed counterfactual play, win probability, or strength",
                              "Python rank evaluator runtime is not production cost"],
              "sha256": {str(path): hashlib.sha256(path.read_bytes()).hexdigest()
                         for path in (Path(__file__), FIX, Path(default_lexicon_path()),
                                      ROOT / "mitsake/scrabble_engine/evaluate.py",
                                      ROOT / "mitsake/scrabble_engine/moves.py")}}
    OUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in result.items() if key != "records"}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
