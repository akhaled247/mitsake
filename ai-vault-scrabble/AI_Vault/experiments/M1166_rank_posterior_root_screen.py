"""M1166: frozen public-view screen for geometric-rank rack likelihoods."""
from __future__ import annotations

import hashlib
import json
import math
import random
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
EXP = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "mitsake"))
sys.path.insert(0, str(EXP))

from scrabble_engine.agents import (
    _board_after, _rank_search_candidates, _tile_key, _tiles_after_play,
)
from scrabble_engine.evaluate import leave_value
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import Move, generate_plays, tie_key
from scrabble_engine.native_bridge import native_max_play_score_batch
from scrabble_engine.opponent_belief import (
    _ConditionalHypergeomSampler, _difference, _placement_counter,
    _placements_from_board_delta, _sample_tokens, _subtract,
)
from scrabble_engine.rules import score_placements
from scrabble_engine.tiles import Tile
from M1127_static_exchange_opportunity_diagnostic import parse_view
from M1144_depth2_eight_trial_screen import action_key

FIX = EXP / "M1166_frozen_public_fixtures.json"
OUT = EXP / "M1166_rank_posterior_root_screen_results.json"
PROGRESS = EXP / "M1166_progress.jsonl"
RANK_LAMBDA = 0.262
PARTICLES = 64


def digest(value) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def tile_rack(tokens) -> list[Tile]:
    return [Tile("?", True) if token == "?" else Tile(str(token).upper(), str(token).islower()) for token in tokens]


def key_json(move) -> list[list]:
    return [list(item) for item in move.placement_key()]


def seed_for(identity: str, particle: int) -> int:
    return int.from_bytes(hashlib.sha256(f"M1166|{identity}|{particle}".encode()).digest()[:8], "big")


def pair_events(path: Path) -> list[tuple[dict, dict]]:
    events = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
    pairs = []
    pending = None
    for event in events:
        if event.get("event") == "decision_start":
            pending = event
        elif event.get("event") == "decision_complete" and pending is not None:
            pairs.append((pending, event))
            pending = None
    return pairs


def freeze_public(lexicon) -> list[dict]:
    selected: dict[tuple[int, str], dict] = {}
    for cluster in range(31, 41):
        summary = json.loads((EXP / f"M1126_control_cluster{cluster:02d}.summary.json").read_text(encoding="utf-8"))
        for game_index, game in enumerate(summary["games"]):
            trace = EXP / game["trace"]
            decisions = pair_events(trace)
            for index in range(len(decisions) - 3):
                (prev_start, prev_done), (opp_start, opp_done), (curr_start, curr_done), (truth_start, _) = decisions[index:index + 4]
                if (prev_start.get("engine") != "Mitsake" or opp_start.get("engine") != "Quackle Toronto"
                        or curr_start.get("engine") != "Mitsake" or truth_start.get("engine") != "Quackle Toronto"):
                    continue
                if (prev_done.get("action", {}).get("kind") != "play"
                        or opp_done.get("action", {}).get("kind") != "play"
                        or int(prev_start["view"]["bag_count"]) < 20
                        or int(curr_start["view"]["bag_count"]) < 20):
                    continue
                phase = "early" if int(curr_start["view"]["bag_count"]) >= 45 else "middle"
                slot = (cluster, phase)
                if slot in selected:
                    continue
                prev_view = parse_view(prev_start["view"], lexicon)
                curr_view = parse_view(curr_start["view"], lexicon)
                prev_plays = generate_plays(prev_view.board, prev_view.rack, lexicon)
                prev_move = next((m for m in prev_plays if m.placement_key() == action_key(prev_done["action"])), None)
                if prev_move is None:
                    raise RuntimeError(f"illegal prior Mitsake action c{cluster}g{game_index}")
                # The Quackle rack is private. Do not use it to build or select fixtures.
                # Legality is deferred to execute after the public cohort is frozen.
                del opp_start
                own_plays = generate_plays(curr_view.board, curr_view.rack, lexicon)
                roots = _rank_search_candidates(own_plays, curr_view, candidates=6, candidate_pool="equity")
                actual = next((m for m in own_plays if m.placement_key() == action_key(curr_done["action"])), None)
                if actual is None:
                    raise RuntimeError(f"illegal current Mitsake action c{cluster}g{game_index}")
                if actual.placement_key() not in {m.placement_key() for m in roots}:
                    roots = roots[:5] + [actual]
                identity = digest({"previous": prev_start["view"], "previous_action": prev_done["action"],
                                   "current": curr_start["view"], "observed": opp_done["action"]})
                selected[slot] = {
                    "cluster": cluster, "game": game_index, "trace": str(trace),
                    "previous_decision": index, "current_decision": index + 2,
                    "truth_decision": index + 3, "phase": phase,
                    "previous_view": prev_start["view"], "previous_action": prev_done["action"],
                    "current_view": curr_start["view"], "observed_action": opp_done["action"],
                    "current_action": curr_done["action"],
                    "root_keys": [key_json(move) for move in roots],
                    "identity": identity,
                }
    return [selected[key] for key in sorted(selected)]


def rank_likelihood(board, rack, observed, lexicon) -> float:
    plays = generate_plays(board, rack, lexicon)
    if not plays:
        return 0.0
    observed_key = observed.placement_key()
    evaluated = []
    found = False
    for move in plays:
        leave = leave_value([_tile_key(tile) for tile in _tiles_after_play(list(rack), move.placements)],
                            lexicon_name=lexicon.name)
        evaluated.append((float(move.score) + float(leave), move.score, tie_key(move), move.placement_key()))
        if move.placement_key() == observed_key:
            found = True
    if not found:
        return 0.0
    evaluated.sort(key=lambda row: (row[0], row[1], row[2]), reverse=True)
    rank = next(index + 1 for index, row in enumerate(evaluated) if row[3] == observed_key)
    lam = RANK_LAMBDA
    log_z = math.log(-math.expm1(-lam * len(plays))) - math.log(-math.expm1(-lam))
    return math.exp(-lam * (rank - 1) - log_z)


def hierarchical_ci(rows: list[dict], field: str, reps: int = 10_000) -> list[float]:
    grouped: dict[int, list[float]] = defaultdict(list)
    for row in rows:
        grouped[int(row["cluster"])].append(float(row[field]))
    clusters = sorted(grouped)
    rng = random.Random(1166 + sum(map(ord, field)))
    estimates = []
    for _ in range(reps):
        chosen = [rng.choice(clusters) for _ in clusters]
        sample = [value for cluster in chosen for value in grouped[cluster]]
        estimates.append(statistics.mean(sample))
    estimates.sort()
    return [estimates[249], estimates[9749]]


def run_one(fixture: dict, lexicon) -> dict:
    previous = parse_view(fixture["previous_view"], lexicon)
    current = parse_view(fixture["current_view"], lexicon)
    old_plays = generate_plays(previous.board, previous.rack, lexicon)
    previous_move = next((m for m in old_plays if m.placement_key() == action_key(fixture["previous_action"])), None)
    if previous_move is None:
        raise RuntimeError("frozen prior Mitsake action is no longer legal")
    board_before_opp = _board_after(previous.board, previous_move)
    opponent_placements = _placements_from_board_delta(board_before_opp, current.board)
    if not opponent_placements:
        raise RuntimeError("observed Quackle play does not match public board delta")
    played = _placement_counter(opponent_placements)
    scored = score_placements(board_before_opp, opponent_placements, lexicon)
    observed = Move(kind="play", placements=opponent_placements, score=scored.score,
                    words=scored.words, main_word=scored.main_word,
                    direction=scored.direction, row=scored.row, col=scored.col)
    if action_key(fixture["observed_action"]) != observed.placement_key():
        raise RuntimeError("frozen Quackle action differs from public board delta")

    old_own = Counter(_tile_key(tile) for tile in previous.rack)
    remaining_own = _subtract(old_own, _placement_counter(previous_move.placements))
    if remaining_own is None:
        raise RuntimeError("prior own play tiles absent from rack")
    own_draw = _difference(Counter(_tile_key(tile) for tile in current.rack), remaining_own)
    if own_draw is None:
        raise RuntimeError("own draw transition invalid")
    previous_unseen = Counter(previous.unseen)
    after_own_draw = _subtract(previous_unseen, own_draw)
    if after_own_draw is None or _subtract(after_own_draw, played) != Counter(current.unseen):
        raise RuntimeError("public unseen transition mismatch")
    own_draw_count = sum(own_draw.values())
    refill_count = min(sum(played.values()), max(0, previous.bag_count - own_draw_count))
    old_rack_size = previous.opponent_rack_size
    remaining_size = old_rack_size - sum(played.values())
    if remaining_size < 0:
        raise RuntimeError("observed play exceeds rack size")

    truth_event = pair_events(Path(fixture["trace"]))[fixture["truth_decision"]][0]
    if truth_event.get("event") != "decision_start" or truth_event.get("engine") != "Quackle Toronto":
        raise RuntimeError("frozen exact-rack truth event is misindexed")
    true_rack = tile_rack(truth_event["view"]["rack"])
    true_counts = Counter(_tile_key(tile) for tile in true_rack)
    if len(true_rack) != current.opponent_rack_size or _subtract(Counter(current.unseen), true_counts) is None:
        raise RuntimeError("retrospective Quackle rack violates public state")

    root_moves = generate_plays(current.board, current.rack, lexicon)
    roots = _rank_search_candidates(root_moves, current, candidates=6, candidate_pool="equity")
    current_actual = next((m for m in root_moves if m.placement_key() == action_key(fixture["current_action"])), None)
    if current_actual is None:
        raise RuntimeError("frozen current Mitsake action is illegal")
    if current_actual.placement_key() not in {m.placement_key() for m in roots}:
        roots = roots[:5] + [current_actual]
    if [key_json(move) for move in roots] != fixture["root_keys"]:
        raise RuntimeError("frozen root set changed")

    sampler = _ConditionalHypergeomSampler(previous_unseen, played, old_rack_size, followup_draw=own_draw)
    if not sampler.valid or sampler.probability <= 0:
        raise RuntimeError("conditioned public rack proposal has no support")
    worlds = []
    for particle in range(PARTICLES):
        rng = random.Random(seed_for(fixture["identity"], particle))
        old_counts, _ = sampler.sample(rng)
        if old_counts is None:
            raise RuntimeError("conditional rack proposal failed")
        residual = _subtract(after_own_draw, old_counts)
        if residual is None:
            raise RuntimeError("sampled old rack conflicts with our observed draw")
        refill = _sample_tokens(residual, refill_count, rng)
        if refill is None:
            raise RuntimeError("opponent refill proposal failed")
        current_counts = _subtract(old_counts, played)
        if current_counts is None:
            raise RuntimeError("observed play is not contained in sampled rack")
        current_counts.update(refill)
        if sum(current_counts.values()) != current.opponent_rack_size or _subtract(Counter(current.unseen), current_counts) is None:
            raise RuntimeError("sampled post-action rack violates current public state")
        worlds.append((tile_rack(sorted(current_counts.elements())), tile_rack(sorted(old_counts.elements()))))

    from scrabble_engine.opponent_belief import _move_likelihood
    likelihoods = {"uniform": [], "softmax_t3": [], "rank_lambda_0262": []}
    for _, old_rack in worlds:
        likelihoods["uniform"].append(1.0)
        likelihoods["softmax_t3"].append(_move_likelihood(
            board_before_opp, old_rack, observed, lexicon=lexicon, temperature=3.0,
            normalized_softmax=True))
        likelihoods["rank_lambda_0262"].append(rank_likelihood(board_before_opp, old_rack, observed, lexicon))
    if any(not math.isfinite(value) or value < 0 for vals in likelihoods.values() for value in vals):
        raise RuntimeError("invalid posterior likelihood")

    exact_utilities = []
    root_boards = [_board_after(current.board, move) for move in roots]
    for move, board in zip(roots, root_boards):
        reply = native_max_play_score_batch(board, [true_rack], lexicon)[0].max_score
        leave = leave_value([_tile_key(tile) for tile in _tiles_after_play(list(current.rack), move.placements)],
                            lexicon_name=lexicon.name)
        exact_utilities.append(float(move.score) + float(leave) - float(reply))
    oracle_index = max(range(len(roots)), key=lambda i: (exact_utilities[i], -i))

    arm_results = {}
    for name, values in likelihoods.items():
        total = math.fsum(values)
        if total <= 0:
            raise RuntimeError(f"all posterior weights zero for {name} at cluster {fixture['cluster']} {fixture['phase']}; "
                               f"nonzero worlds={sum(value > 0 for value in values)}")
        weights = [value / total for value in values]
        expected_utilities = []
        for move, board in zip(roots, root_boards):
            replies = native_max_play_score_batch(board, [rack for rack, _ in worlds], lexicon)
            expected_reply = math.fsum(weight * float(result.max_score) for weight, result in zip(weights, replies))
            leave = leave_value([_tile_key(tile) for tile in _tiles_after_play(list(current.rack), move.placements)],
                                lexicon_name=lexicon.name)
            expected_utilities.append(float(move.score) + float(leave) - expected_reply)
        chosen = max(range(len(roots)), key=lambda i: (expected_utilities[i], -i))
        rack_expected = Counter()
        for weight, (rack, _) in zip(weights, worlds):
            rack_expected.update({token: weight * amount for token, amount in Counter(_tile_key(t) for t in rack).items()})
        brier = statistics.mean((float(rack_expected[token]) - float(true_counts[token])) ** 2 for token in "?ABCDEFGHIJKLMNOPQRSTUVWXYZ")
        arm_results[name] = {"selected": chosen, "regret": exact_utilities[oracle_index] - exact_utilities[chosen],
                             "ess": 1.0 / math.fsum(weight * weight for weight in weights),
                             "tile_count_brier": brier,
                             "predicted_root_utility": expected_utilities[chosen]}
    row = {"cluster": fixture["cluster"], "game": fixture["game"], "phase": fixture["phase"],
           "root_count": len(roots), "root_keys": fixture["root_keys"],
           "exact_utilities": exact_utilities, "oracle_index": oracle_index, "arms": arm_results,
           "rank_gain_vs_softmax": arm_results["softmax_t3"]["regret"] - arm_results["rank_lambda_0262"]["regret"],
           "rank_change_vs_softmax": arm_results["rank_lambda_0262"]["selected"] != arm_results["softmax_t3"]["selected"],
           "true_rack_size": len(true_rack), "sampled_worlds": len(worlds)}
    return row


def main() -> int:
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("preflight", "execute"))
    args = parser.parse_args()
    if args.mode == "preflight":
        if FIX.exists() or OUT.exists() or PROGRESS.exists():
            raise RuntimeError("refusing to overwrite M1166 artifacts")
        lexicon = get_cached_lexicon(str(default_lexicon_path()))
        fixtures = freeze_public(lexicon)
        if len(fixtures) < 12 or not {"early", "middle"}.issubset({row["phase"] for row in fixtures}):
            raise RuntimeError("frozen public cohort below preregistered minimum")
        FIX.write_text(json.dumps({"experiment": "M1166", "status": "PUBLIC_COHORT_FROZEN_BEFORE_RACK_LABEL_READ",
                                   "fixtures": fixtures}, indent=2) + "\n", encoding="utf-8")
        print(json.dumps({"status": "PUBLIC_COHORT_FROZEN", "views": len(fixtures),
                          "clusters": len({row["cluster"] for row in fixtures}),
                          "phases": dict(Counter(row["phase"] for row in fixtures))}, indent=2))
        return 0
    if not FIX.exists() or OUT.exists() or PROGRESS.exists():
        raise RuntimeError("M1166 execute requires frozen public fixtures and fresh outputs")
    frozen = json.loads(FIX.read_text(encoding="utf-8"))
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    rows = []
    for index, fixture in enumerate(frozen["fixtures"]):
        row = run_one(fixture, lexicon)
        rows.append(row)
        with PROGRESS.open("a", encoding="utf-8") as stream:
            stream.write(json.dumps({"completed": index + 1, "total": len(frozen["fixtures"]),
                                     "cluster": row["cluster"], "phase": row["phase"]}) + "\n")
    rank_regret = statistics.mean(row["arms"]["rank_lambda_0262"]["regret"] for row in rows)
    soft_regret = statistics.mean(row["arms"]["softmax_t3"]["regret"] for row in rows)
    uniform_regret = statistics.mean(row["arms"]["uniform"]["regret"] for row in rows)
    gain_ci = hierarchical_ci(rows, "rank_gain_vs_softmax")
    changes = sum(bool(row["rank_change_vs_softmax"]) for row in rows)
    phases = {phase: {"views": sum(row["phase"] == phase for row in rows),
                      "rank_regret": statistics.mean(row["arms"]["rank_lambda_0262"]["regret"] for row in rows if row["phase"] == phase),
                      "softmax_regret": statistics.mean(row["arms"]["softmax_t3"]["regret"] for row in rows if row["phase"] == phase)}
              for phase in ("early", "middle")}
    phase_harm = max((phases[p]["rank_regret"] - phases[p]["softmax_regret"] for p in phases), default=math.inf)
    advance = (soft_regret - rank_regret >= 0.25 and gain_ci[0] > 0.0 and changes >= 3 and phase_harm <= 1.0)
    result = {"experiment": "M1166", "status": "COMPLETE_RANK_POSTERIOR_ROOT_SCREEN",
              "views": len(rows), "clusters": len({row["cluster"] for row in rows}),
              "phase_counts": {phase: values["views"] for phase, values in phases.items()},
              "rank_mean_regret": rank_regret, "softmax_t3_mean_regret": soft_regret,
              "uniform_mean_regret": uniform_regret, "rank_regret_reduction_vs_softmax": soft_regret - rank_regret,
              "cluster_bootstrap_95_ci": gain_ci, "rank_changed_root_vs_softmax": changes,
              "phase_summary": phases, "phase_max_harm": phase_harm, "advance": advance,
              "records": rows,
              "limitations": ["restricted six-root set and one-reply max-score proxy", "retrospective Quackle rack scoring truth",
                              "20 or fewer development-trace views; not win probability or strength",
                              "Python rank likelihood runtime is not production performance"],
              "sha256": {str(path): hashlib.sha256(path.read_bytes()).hexdigest()
                         for path in (Path(__file__), FIX, Path(default_lexicon_path()),
                                      ROOT / "mitsake/scrabble_engine/opponent_belief.py",
                                      ROOT / "mitsake/scrabble_engine/moves.py")}}
    OUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in result.items() if key != "records"}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
