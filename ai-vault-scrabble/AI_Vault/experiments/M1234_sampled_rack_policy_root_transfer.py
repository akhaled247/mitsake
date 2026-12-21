"""M1234: held-out root transfer of a rack-conditioned MAGPIE reply policy."""
from __future__ import annotations

import hashlib
import json
import math
import random
import sys
import time
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
EXP = Path(__file__).resolve().parent
TRACE = EXP / "M1089_magpie_progress.jsonl"
MODEL_RESULT = EXP / "M1233_magpie_sampled_rack_policy_prediction_results.json"
PREREG = EXP / "M1234_sampled_rack_policy_root_transfer_preregistration.md"
PROGRESS = EXP / "M1234_sampled_rack_policy_root_transfer_progress.jsonl"
OUTPUT = EXP / "M1234_sampled_rack_policy_root_transfer_results.json"
sys.path.insert(0, str(ROOT / "mitsake"))

from scrabble_engine.agents import _board_after
from scrabble_engine.evaluate import equity, leave_value, remaining_letters
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.m683_rollout import physical_assignment
from scrabble_engine.m692_public_data import deserialize_view
from scrabble_engine.moves import generate_plays, tie_key
from scrabble_engine.tiles import Tile

DISCOVERY_WORLDS = 16
HELDOUT_WORLDS = 64
BOOTSTRAP_REPLICATES = 20_000
BOOTSTRAP_SEED = 12_340_001
FEATURE_COUNT = 15


def pct(values: list[float], q: float) -> float:
    values = sorted(values)
    at = (len(values) - 1) * q
    lo = int(at)
    hi = min(lo + 1, len(values) - 1)
    return values[lo] + (values[hi] - values[lo]) * (at - lo)


def position_hash(seed: int, seat: int, turn: int) -> str:
    return hashlib.sha256(f"M1234|{seed}|{seat}|{turn}".encode()).hexdigest()


def scenario_seed(root_hash: str, split: str, world: int) -> int:
    material = f"M1234|physical-world|{root_hash}|{split}|{world}".encode()
    return int.from_bytes(hashlib.sha256(material).digest()[:8], "big")


def policy_uniform(root_hash: str, split: str, world: int) -> float:
    material = f"M1234|reply-choice|{root_hash}|{split}|{world}".encode()
    return int.from_bytes(hashlib.sha256(material).digest()[:8], "big") / 2**64


def tile(token: str) -> Tile:
    return Tile("?", True) if token == "?" else Tile(token.upper(), token.islower())


def rack_features(tokens: list[str] | tuple[str, ...]) -> tuple[float, float, float]:
    values = [tile(str(token)) for token in tokens]
    return (sum(not t.is_blank and t.letter in "AEIOU" for t in values) / 7.0,
            float(sum(t.is_blank for t in values)), sum(t.value for t in values) / 40.0)


def model_probability(model: dict, features: list[float]) -> float:
    z = float(model["coefficients"][0])
    for i, column in enumerate(model["columns"]):
        z += float(model["coefficients"][i + 1]) * (
            (features[int(column)] - float(model["training_means"][i]))
            / float(model["training_scales"][i])
        )
    if z >= 0:
        expv = math.exp(-min(z, 40.0))
        result = 1.0 / (1.0 + expv)
    else:
        expv = math.exp(max(z, -40.0))
        result = expv / (1.0 + expv)
    return min(1.0 - 1e-12, max(1e-12, result))


def select_roots(events: list[dict], lexicon) -> list[dict]:
    turns = [row for row in events if row.get("event_type") == "completed_decision"]
    by_phase: dict[str, dict[int, dict]] = {"early": {}, "middle": {}}
    for index, turn in enumerate(turns[:-1]):
        nxt = turns[index + 1]
        if (turn.get("actor") != "Mitsake champion" or nxt.get("actor") != "MAGPIE"
                or int(turn["source_seed"]) != int(nxt["source_seed"])
                or int(turn["magpie_seat"]) != int(nxt["magpie_seat"])):
            continue
        bag = int(turn["public_view_before"]["bag_count"])
        phase = "early" if bag > 45 else "middle" if bag > 20 else None
        if phase is None:
            continue
        seed = int(turn["source_seed"])
        by_phase[phase].setdefault(seed, turn)

    early_seeds = sorted(by_phase["early"])[:6]
    used = set(early_seeds)
    middle_seeds = [seed for seed in sorted(by_phase["middle"]) if seed not in used][:6]
    if len(early_seeds) != 6 or len(middle_seeds) != 6 or len(set(early_seeds + middle_seeds)) != 12:
        raise ValueError("M1234 could not select six early and six middle roots from disjoint seed clusters")

    selected = []
    for phase, seeds in (("early", early_seeds), ("middle", middle_seeds)):
        for seed in seeds:
            turn = by_phase[phase][seed]
            view = deserialize_view(turn["public_view_before"], lexicon)
            legal = generate_plays(view.board, view.rack, lexicon)
            if len(legal) < 4:
                raise ValueError(f"M1234 root has fewer than four legal plays: seed={seed}")
            roots = sorted(legal, key=lambda move: (
                equity(view.board, view.rack, move, lexicon_name=lexicon.name),
                move.score, tie_key(move)), reverse=True)[:4]
            if len({move.placement_key() for move in roots}) != 4:
                raise ValueError("M1234 root support contains duplicate placements")
            seat = int(turn["magpie_seat"])
            turn_index = int(turn["turn_index"])
            selected.append({
                "hash": position_hash(seed, seat, turn_index),
                "cluster": seed,
                "phase": phase,
                "view": view,
                "roots": roots,
            })
    return selected


def model_for_cluster(model_result: dict, cluster: int) -> tuple[int, dict]:
    cluster_hash = hashlib.sha256(f"M1233-cluster|{cluster}".encode()).hexdigest()
    for fold in model_result["fold_assignment"]:
        if cluster_hash in fold["heldout_cluster_hashes"]:
            return int(fold["fold"]), fold["models"]["rack_conditioned"]
    raise ValueError("M1233 has no cluster-excluded model for selected root")


def model_digest(model: dict) -> str:
    payload = json.dumps(model, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(payload).hexdigest()


def reply_value(view, root_move, hidden_rack_tokens, bag_order, choice_u, model) -> tuple[float, float]:
    after = _board_after(view.board, root_move)
    leave = remaining_letters(view.rack, root_move.placements)
    refill_n = min(len(root_move.placements), view.bag_count)
    root_rack_after = [tile(token) for token in leave + list(bag_order[:refill_n])]
    if len(root_rack_after) != 7:
        raise ValueError("M1234 root refill did not restore a seven-tile rack")
    opp_rack = [tile(token) for token in hidden_rack_tokens]
    if len(opp_rack) != 7:
        raise ValueError("M1234 sampled MAGPIE rack is not seven tiles")
    replies = generate_plays(after, opp_rack, view.lexicon)
    if not replies:
        return float(root_move.score + leave_value(leave, lexicon_name=view.lexicon.name)), 0.0
    best_any = max(replies, key=lambda move: (move.score, tie_key(move)))
    bingos = [move for move in replies if len(move.placements) == 7]
    nonbingos = [move for move in replies if len(move.placements) != 7]
    chosen_model = best_any
    probability = 0.0
    if bingos and nonbingos:
        best_bingo = max(bingos, key=lambda move: (move.score, tie_key(move)))
        best_nonbingo = max(nonbingos, key=lambda move: (move.score, tie_key(move)))
        magpie_seat = 1 - view.player
        scores_after = list(view.scores)
        scores_after[view.player] += int(root_move.score)
        bag_after = view.bag_count - refill_n
        own_vowels, own_blanks, own_points = rack_features(["?" if t.is_blank else t.letter for t in root_rack_after])
        opp_vowels, opp_blanks, opp_points = rack_features(hidden_rack_tokens)
        occupied = sum(cell is not None for row in after.grid for cell in row)
        best_bingo_score = best_bingo.score
        best_nonbingo_score = best_nonbingo.score
        features = [
            float(bag_after <= 45), bag_after / 100.0,
            (scores_after[magpie_seat] - scores_after[view.player]) / 200.0,
            occupied / 100.0, 0.0,
            own_vowels, own_blanks, own_points,
            opp_vowels, opp_blanks, opp_points, math.log1p(len(bingos)),
            best_bingo_score / 100.0, best_nonbingo_score / 100.0,
            (best_bingo_score - best_nonbingo_score) / 100.0,
        ]
        if len(features) != FEATURE_COUNT:
            raise AssertionError("M1234 feature schema mismatch")
        probability = model_probability(model, features)
        chosen_model = best_bingo if choice_u < probability else best_nonbingo
    elif bingos:
        chosen_model = max(bingos, key=lambda move: (move.score, tie_key(move)))
        probability = 1.0
    value = root_move.score - chosen_model.score + leave_value(leave, lexicon_name=view.lexicon.name)
    return float(value), probability


def evaluate_split(root: dict, model: dict, split: str, worlds: int) -> dict:
    values_max = [[] for _ in root["roots"]]
    values_model = [[] for _ in root["roots"]]
    probs_model = [[] for _ in root["roots"]]
    for world in range(worlds):
        seed = scenario_seed(root["hash"], split, world)
        hidden, bag_order = physical_assignment(root["view"].unseen,
                                                root["view"].opponent_rack_size, seed)
        if len(bag_order) != root["view"].bag_count:
            raise ValueError("M1234 physical assignment did not conserve bag size")
        choice_u = policy_uniform(root["hash"], split, world)
        for index, move in enumerate(root["roots"]):
            # The maximum-score control is deterministic and independent of the policy uniform.
            base_after = _board_after(root["view"].board, move)
            leave = remaining_letters(root["view"].rack, move.placements)
            refill_n = min(len(move.placements), root["view"].bag_count)
            post_rack = [tile(token) for token in leave + list(bag_order[:refill_n])]
            replies = generate_plays(base_after, [tile(token) for token in hidden], root["view"].lexicon)
            max_reply = max(replies, key=lambda action: (action.score, tie_key(action))).score if replies else 0
            values_max[index].append(float(move.score - max_reply + leave_value(leave, lexicon_name=root["view"].lexicon.name)))
            model_value, p = reply_value(root["view"], move, hidden, bag_order, choice_u, model)
            values_model[index].append(model_value)
            probs_model[index].append(p)
    return {
        "max_score_values": values_max,
        "model_policy_values": values_model,
        "model_policy_bingo_probabilities": probs_model,
    }


def means(matrix: list[list[float]]) -> list[float]:
    return [sum(row) / len(row) for row in matrix]


def root_mean_ci(rows: list[dict], field: str) -> tuple[float, list[float]]:
    values = [float(row[field]) for row in rows]
    mean = sum(values) / len(values)
    rng = random.Random(BOOTSTRAP_SEED + sum(map(ord, field)))
    draws = [sum(values[rng.randrange(len(values))] for _ in values) / len(values)
             for _ in range(BOOTSTRAP_REPLICATES)]
    return mean, [pct(draws, 0.025), pct(draws, 0.975)]


def main() -> int:
    if OUTPUT.exists():
        raise FileExistsError(f"refusing to overwrite {OUTPUT}")
    started = time.perf_counter()
    trace_hash = hashlib.sha256(TRACE.read_bytes()).hexdigest()
    model_hash = hashlib.sha256(MODEL_RESULT.read_bytes()).hexdigest()
    prereg_hash = hashlib.sha256(PREREG.read_bytes()).hexdigest()
    runner_hash = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    lexicon_path = Path(default_lexicon_path())
    lex_hash = hashlib.sha256(lexicon_path.read_bytes()).hexdigest()
    lexicon = get_cached_lexicon(str(lexicon_path))
    model_result = json.loads(MODEL_RESULT.read_text(encoding="utf-8"))
    if model_result["status"] != "CLUSTER_HELDOUT_SAMPLED_RACK_POLICY_PREDICTION":
        raise ValueError("M1234 input model status mismatch")
    if model_result["trace_sha256"] != trace_hash or model_result["lexicon"]["sha256"] != lex_hash:
        raise ValueError("M1233 model inputs do not match M1234 trace/lexicon")
    events = [json.loads(line) for line in TRACE.read_text(encoding="utf-8").splitlines()]
    roots = select_roots(events, lexicon)
    if len(roots) != 12 or sum(row["phase"] == "early" for row in roots) != 6:
        raise ValueError("M1234 root selector failed frozen 6+6 cohort")

    fold_models = {}
    for root in roots:
        fold, model = model_for_cluster(model_result, root["cluster"])
        fold_models[root["hash"]] = (fold, model)

    completed: dict[str, dict] = {}
    if PROGRESS.exists():
        for line in PROGRESS.read_text(encoding="utf-8").splitlines():
            row = json.loads(line)
            if (row.get("experiment") != "M1234" or row.get("trace_sha256") != trace_hash
                    or row.get("model_result_sha256") != model_hash
                    or row.get("preregistration_sha256") != prereg_hash
                    or row.get("runner_sha256") != runner_hash
                    or row.get("lexicon_sha256") != lex_hash
                    or row.get("discovery_worlds") != DISCOVERY_WORLDS
                    or row.get("heldout_worlds") != HELDOUT_WORLDS):
                raise ValueError("M1234 existing progress provenance mismatch; preserved without inference")
            if row["position_hash"] in completed or len(row["heldout_delta_model_policy"]) != HELDOUT_WORLDS:
                raise ValueError("M1234 duplicate or incomplete progress row; preserved without inference")
            completed[row["position_hash"]] = row

    start_eval = time.perf_counter()
    with PROGRESS.open("a", encoding="utf-8", newline="\n") as progress:
        for root in roots:
            if root["hash"] in completed:
                continue
            fold, model = fold_models[root["hash"]]
            discovery = evaluate_split(root, model, "discovery", DISCOVERY_WORLDS)
            max_score_means = means(discovery["max_score_values"])
            model_policy_means = means(discovery["model_policy_values"])
            control_index = max(range(4), key=lambda idx: max_score_means[idx])
            candidate_index = max(range(4), key=lambda idx: model_policy_means[idx])
            heldout = evaluate_split(root, model, "heldout", HELDOUT_WORLDS)
            model_deltas = [heldout["model_policy_values"][candidate_index][i]
                            - heldout["model_policy_values"][control_index][i]
                            for i in range(HELDOUT_WORLDS)]
            max_deltas = [heldout["max_score_values"][candidate_index][i]
                          - heldout["max_score_values"][control_index][i]
                          for i in range(HELDOUT_WORLDS)]
            row = {
                "experiment": "M1234", "trace_sha256": trace_hash,
                "model_result_sha256": model_hash, "preregistration_sha256": prereg_hash,
                "runner_sha256": runner_hash, "lexicon_sha256": lex_hash,
                "position_hash": root["hash"],
                "cluster_hash": hashlib.sha256(f"M1234-cluster|{root['cluster']}".encode()).hexdigest(),
                "support_hash": hashlib.sha256("|".join(
                    f"{move.score}:{move.placement_key()}" for move in root["roots"]
                ).encode()).hexdigest(),
                "phase": root["phase"], "model_fold": fold,
                "fold_model_sha256": model_digest(model),
                "discovery_worlds": DISCOVERY_WORLDS, "heldout_worlds": HELDOUT_WORLDS,
                "control_root_index": control_index, "candidate_root_index": candidate_index,
                "root_switched": control_index != candidate_index,
                "discovery_max_score_action_means": max_score_means,
                "discovery_model_policy_action_means": model_policy_means,
                "heldout_control_model_policy_values": heldout["model_policy_values"][control_index],
                "heldout_candidate_model_policy_values": heldout["model_policy_values"][candidate_index],
                "heldout_control_max_score_values": heldout["max_score_values"][control_index],
                "heldout_candidate_max_score_values": heldout["max_score_values"][candidate_index],
                "heldout_delta_model_policy": model_deltas,
                "heldout_delta_max_score_policy": max_deltas,
                "mean_delta_model_policy": sum(model_deltas) / HELDOUT_WORLDS,
                "mean_delta_max_score_policy": sum(max_deltas) / HELDOUT_WORLDS,
            }
            progress.write(json.dumps(row, sort_keys=True) + "\n")
            progress.flush()
            completed[root["hash"]] = row
            print(json.dumps({"completed_roots": len(completed), "target": 12,
                              "phase": root["phase"], "switched": row["root_switched"],
                              "heldout_model_delta": row["mean_delta_model_policy"]}), flush=True)

    records = [completed[root["hash"]] for root in roots]
    if len(records) != 12 or len({row["cluster_hash"] for row in records}) != 12:
        raise ValueError("M1234 aggregate requires 12 complete independent root clusters")
    primary, primary_ci = root_mean_ci(records, "mean_delta_model_policy")
    robust, robust_ci = root_mean_ci(records, "mean_delta_max_score_policy")
    phase_results = {}
    for phase in ("early", "middle"):
        subset = [row for row in records if row["phase"] == phase]
        mean, ci = root_mean_ci(subset, "mean_delta_model_policy")
        phase_results[phase] = {"positions": len(subset), "mean_delta": mean, "cluster_bootstrap_95": ci}
    result = {
        "experiment": "M1234", "status": "FROZEN_POSITION_RACK_POLICY_ROOT_TRANSFER",
        "trace": TRACE.name, "trace_sha256": trace_hash,
        "model_result_sha256": model_hash, "preregistration_sha256": prereg_hash,
        "runner_sha256": runner_hash,
        "lexicon": {"filename": lexicon_path.name, "sha256": lex_hash},
        "positions": 12, "source_seed_clusters": 12,
        "early_positions": 6, "middle_positions": 6,
        "roots_per_position": 4,
        "discovery_worlds_per_position": DISCOVERY_WORLDS,
        "heldout_worlds_per_position": HELDOUT_WORLDS,
        "root_switched_positions": sum(row["root_switched"] for row in records),
        "mean_candidate_minus_control_under_model_policy": primary,
        "cluster_bootstrap_95_under_model_policy": primary_ci,
        "mean_candidate_minus_control_under_max_score_policy": robust,
        "cluster_bootstrap_95_under_max_score_policy": robust_ci,
        "phase_results": phase_results,
        "position_results": records,
        "elapsed_seconds": round(time.perf_counter() - started, 3),
        "position_evaluation_seconds": round(time.perf_counter() - start_eval, 3),
        "limitations": [
            "one-reply local utility is not win probability and omits longer continuation",
            "M1233 predicts bingo selection only; model reply chooses max-score action within the predicted class",
            "model was trained and evaluated on one pinned MAGPIE profile and actual-rack heldout examples",
            "12 frozen positions are a transfer screen, not a confirmatory strength panel",
            "no actual hidden racks or move/board identities are persisted",
        ],
    }
    OUTPUT.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"positions": 12, "switches": result["root_switched_positions"],
                      "model_policy_delta": primary, "model_policy_ci": primary_ci,
                      "max_score_policy_delta": robust, "max_score_policy_ci": robust_ci,
                      "phases": phase_results}, indent=2), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
