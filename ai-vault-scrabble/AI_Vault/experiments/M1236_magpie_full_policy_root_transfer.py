"""M1236: sampled-world root transfer of the M1235 full MAGPIE policy."""
from __future__ import annotations

import hashlib
import importlib.util
import json
import math
import random
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
EXP = Path(__file__).resolve().parent
TRACE = EXP / "M1089_magpie_progress.jsonl"
MODEL_RESULT = EXP / "M1235_magpie_full_action_policy_prediction_results.json"
PREREG = EXP / "M1236_magpie_full_policy_root_transfer_preregistration.md"
PROGRESS = EXP / "M1236_magpie_full_policy_root_transfer_progress.jsonl"
OUTPUT = EXP / "M1236_magpie_full_policy_root_transfer_results.json"
M1234_RUNNER = EXP / "M1234_sampled_rack_policy_root_transfer.py"
sys.path.insert(0, str(ROOT / "mitsake"))

from scrabble_engine.evaluate import equity, leave_value, remaining_letters
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.m683_rollout import physical_assignment
from scrabble_engine.m692_public_data import deserialize_view
from scrabble_engine.moves import generate_plays, tie_key
from scrabble_engine.native_bridge import native_list_plays
from scrabble_engine.tiles import Tile

DISCOVERY_WORLDS = 16
HELDOUT_WORLDS = 64
BOOTSTRAP_REPLICATES = 20_000
BOOTSTRAP_SEED = 12_360_001


def import_module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


M1234 = import_module(M1234_RUNNER, "m1234_root_selector")


def position_hash(seed, seat, turn):
    return hashlib.sha256(f"M1236|{seed}|{seat}|{turn}".encode()).hexdigest()


def world_seed(root_hash, split, index):
    payload = f"M1236|physical-world|{root_hash}|{split}|{index}".encode()
    return int.from_bytes(hashlib.sha256(payload).digest()[:8], "big")


def choice_uniform(root_hash, split, index):
    payload = f"M1236|reply-choice|{root_hash}|{split}|{index}".encode()
    return int.from_bytes(hashlib.sha256(payload).digest()[:8], "big") / 2**64


def model_for_cluster(result, cluster_hash):
    for fold in result["folds"]:
        if cluster_hash in fold["heldout_cluster_hashes"]:
            return fold["fold"], fold["candidate"]
    raise ValueError("M1236 has no cluster-excluded M1235 model")


def action_features(rack, move, lexicon_name):
    left = remaining_letters(rack, move.placements)
    return [move.score / 100.0, leave_value(left, lexicon_name=lexicon_name) / 20.0,
            len(move.placements) / 7.0, float(len(move.placements) == 7)]


def probs(features, model):
    columns = model["columns"]
    logits = [sum(model["coefficients"][j] *
                  ((action[c] - model["means"][j]) / model["scales"][j])
                  for j, c in enumerate(columns)) for action in features]
    top = max(logits)
    weights = [math.exp(z - top) for z in logits]
    total = sum(weights)
    return [x / total for x in weights]


def choose_sampled(features, model, uniform):
    cumulative = 0.0
    for index, probability in enumerate(probs(features, model)):
        cumulative += probability
        if uniform < cumulative:
            return index
    return len(features) - 1


def native_exact_parity(roots):
    count = 0
    for root in roots:
        python = generate_plays(root["view"].board, root["view"].rack, root["view"].lexicon)
        native = native_list_plays(root["view"].board, root["view"].rack, root["view"].lexicon)
        py_keys = {move.placement_key() for move in python}
        native_keys = {move.placement_key() for move in native}
        if py_keys != native_keys or len(py_keys) != len(python) or len(native_keys) != len(native):
            raise ValueError("M1236 native/Python exact root legal-set parity failure")
        count += 1
    return count


def reply_scores(root, root_move, hidden_tokens, bag_order, model, uniform):
    view = root["view"]
    after = M1234._board_after(view.board, root_move)
    own_leave = remaining_letters(view.rack, root_move.placements)
    hidden_rack = [Tile("?", True) if token == "?" else Tile(str(token).upper(), str(token).islower())
                   for token in hidden_tokens]
    replies = native_list_plays(after, hidden_rack, view.lexicon)
    if not replies:
        return float(root_move.score), float(root_move.score)
    max_reply = max(replies, key=lambda move: (move.score, tie_key(move)))
    all_features = [action_features(hidden_rack, move, view.lexicon.name) for move in replies]
    sampled = replies[choose_sampled(all_features, model, uniform)]
    root_score = float(root_move.score)
    return root_score - max_reply.score, root_score - sampled.score


def evaluate_split(root, model, split, worlds):
    values_max = [[] for _ in root["roots"]]
    values_model = [[] for _ in root["roots"]]
    for world in range(worlds):
        hidden, bag = physical_assignment(root["view"].unseen, root["view"].opponent_rack_size,
                                          world_seed(root["hash"], split, world))
        if len(bag) != root["view"].bag_count:
            raise ValueError("M1236 physical assignment did not conserve bag count")
        uniform = choice_uniform(root["hash"], split, world)
        for index, move in enumerate(root["roots"]):
            maximum, learned = reply_scores(root, move, hidden, bag, model, uniform)
            own_leave = remaining_letters(root["view"].rack, move.placements)
            root_leave = leave_value(own_leave, lexicon_name=root["view"].lexicon.name)
            values_max[index].append(maximum + root_leave)
            values_model[index].append(learned + root_leave)
    return {"max_score_values": values_max, "model_policy_values": values_model}


def means(matrix):
    return [sum(row) / len(row) for row in matrix]


def percentile(sorted_values, q):
    at = (len(sorted_values) - 1) * q
    lower = int(at)
    upper = min(lower + 1, len(sorted_values) - 1)
    return sorted_values[lower] + (sorted_values[upper] - sorted_values[lower]) * (at - lower)


def root_ci(records, field):
    values = [float(row[field]) for row in records]
    rng = random.Random(BOOTSTRAP_SEED)
    samples = sorted(sum(values[rng.randrange(len(values))] for _ in values) / len(values)
                     for _ in range(BOOTSTRAP_REPLICATES))
    return sum(values) / len(values), [percentile(samples, .025), percentile(samples, .975)]


def main():
    if OUTPUT.exists():
        raise FileExistsError(f"refusing to overwrite {OUTPUT}")
    started = time.perf_counter()
    trace_hash = hashlib.sha256(TRACE.read_bytes()).hexdigest()
    model_hash = hashlib.sha256(MODEL_RESULT.read_bytes()).hexdigest()
    prereg_hash = hashlib.sha256(PREREG.read_bytes()).hexdigest()
    runner_hash = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    m1234_hash = hashlib.sha256(M1234_RUNNER.read_bytes()).hexdigest()
    lexpath = Path(default_lexicon_path())
    lexhash = hashlib.sha256(lexpath.read_bytes()).hexdigest()
    model_result = json.loads(MODEL_RESULT.read_text(encoding="utf-8"))
    if (model_result["status"] != "CLUSTER_HELDOUT_FULL_ACTION_POLICY_PREDICTION"
            or model_result["trace_sha256"] != trace_hash
            or model_result["lexicon"]["sha256"] != lexhash):
        raise ValueError("M1236 M1235 input provenance mismatch")
    lexicon = get_cached_lexicon(str(lexpath))
    events = [json.loads(line) for line in TRACE.read_text(encoding="utf-8").splitlines()]
    roots = M1234.select_roots(events, lexicon)
    roots = [{**root, "hash": hashlib.sha256(f"M1236|{root['hash']}".encode()).hexdigest()}
             for root in roots]
    if len(roots) != 12 or sum(row["phase"] == "early" for row in roots) != 6:
        raise ValueError("M1236 frozen root cohort mismatch")
    parity_count = native_exact_parity(roots)
    fold_models = {}
    for root in roots:
        cluster_hash = hashlib.sha256(f"M1233-cluster|{root['cluster']}".encode()).hexdigest()
        fold, model = model_for_cluster(model_result, cluster_hash)
        fold_models[root["hash"]] = (fold, model)
    completed = {}
    if PROGRESS.exists() and PROGRESS.stat().st_size:
        for line in PROGRESS.read_text(encoding="utf-8").splitlines():
            row = json.loads(line)
            if (row.get("experiment") != "M1236" or row.get("trace_sha256") != trace_hash
                    or row.get("model_result_sha256") != model_hash
                    or row.get("preregistration_sha256") != prereg_hash
                    or row.get("runner_sha256") != runner_hash
                    or row.get("m1234_runner_sha256") != m1234_hash
                    or row.get("lexicon_sha256") != lexhash
                    or row.get("discovery_worlds") != DISCOVERY_WORLDS
                    or row.get("heldout_worlds") != HELDOUT_WORLDS
                    or len(row.get("heldout_delta_model_policy", [])) != HELDOUT_WORLDS
                    or len(row.get("heldout_delta_max_score_policy", [])) != HELDOUT_WORLDS):
                raise ValueError("M1236 incompatible progress provenance; preserved")
            if row["position_hash"] in completed:
                raise ValueError("M1236 duplicate progress position; preserved")
            completed[row["position_hash"]] = row
    eval_start = time.perf_counter()
    with PROGRESS.open("a", encoding="utf-8", newline="\n") as progress:
        for root in roots:
            if root["hash"] in completed:
                continue
            fold, model = fold_models[root["hash"]]
            discovery = evaluate_split(root, model, "discovery", DISCOVERY_WORLDS)
            max_means = means(discovery["max_score_values"])
            policy_means = means(discovery["model_policy_values"])
            control = max(range(4), key=lambda i: max_means[i])
            candidate = max(range(4), key=lambda i: policy_means[i])
            heldout = evaluate_split(root, model, "heldout", HELDOUT_WORLDS)
            d_policy = [heldout["model_policy_values"][candidate][i]
                        - heldout["model_policy_values"][control][i] for i in range(HELDOUT_WORLDS)]
            d_max = [heldout["max_score_values"][candidate][i]
                     - heldout["max_score_values"][control][i] for i in range(HELDOUT_WORLDS)]
            root_hash = hashlib.sha256("|".join(
                f"{move.score}:{move.placement_key()}" for move in root["roots"]
            ).encode()).hexdigest()
            row = {"experiment": "M1236", "trace_sha256": trace_hash,
                   "model_result_sha256": model_hash, "preregistration_sha256": prereg_hash,
                   "runner_sha256": runner_hash, "m1234_runner_sha256": m1234_hash,
                   "lexicon_sha256": lexhash, "position_hash": root["hash"],
                   "cluster_hash": hashlib.sha256(f"M1236-cluster|{root['cluster']}".encode()).hexdigest(),
                   "support_hash": root_hash, "phase": root["phase"], "model_fold": fold,
                   "fold_model_sha256": hashlib.sha256(json.dumps(model, sort_keys=True).encode()).hexdigest(),
                   "discovery_worlds": DISCOVERY_WORLDS, "heldout_worlds": HELDOUT_WORLDS,
                   "discovery_max_score_action_means": max_means,
                   "discovery_model_policy_action_means": policy_means,
                   "control_root_index": control, "candidate_root_index": candidate,
                   "root_switched": control != candidate,
                   "heldout_control_model_policy_values": heldout["model_policy_values"][control],
                   "heldout_candidate_model_policy_values": heldout["model_policy_values"][candidate],
                   "heldout_control_max_score_values": heldout["max_score_values"][control],
                   "heldout_candidate_max_score_values": heldout["max_score_values"][candidate],
                   "heldout_delta_model_policy": d_policy, "heldout_delta_max_score_policy": d_max,
                   "mean_delta_model_policy": sum(d_policy) / HELDOUT_WORLDS,
                   "mean_delta_max_score_policy": sum(d_max) / HELDOUT_WORLDS}
            progress.write(json.dumps(row, sort_keys=True) + "\n"); progress.flush()
            completed[root["hash"]] = row
            print(json.dumps({"completed_roots": len(completed), "target": 12,
                              "phase": root["phase"], "switched": row["root_switched"],
                              "heldout_model_delta": row["mean_delta_model_policy"]}), flush=True)
    records = [completed[row["hash"]] for row in roots]
    if len(records) != 12 or len({r["cluster_hash"] for r in records}) != 12:
        raise ValueError("M1236 incomplete/duplicate root clusters")
    primary, primary_ci = root_ci(records, "mean_delta_model_policy")
    max_mean, max_ci = root_ci(records, "mean_delta_max_score_policy")
    phases = {}
    for phase in ("early", "middle"):
        part = [row for row in records if row["phase"] == phase]
        mean, ci = root_ci(part, "mean_delta_model_policy")
        phases[phase] = {"positions": len(part), "mean_delta": mean, "cluster_bootstrap_95": ci}
    result = {"experiment": "M1236", "status": "FROZEN_POSITION_FULL_POLICY_ROOT_TRANSFER",
              "trace_sha256": trace_hash, "model_result_sha256": model_hash,
              "preregistration_sha256": prereg_hash, "runner_sha256": runner_hash,
              "m1234_runner_sha256": m1234_hash,
              "lexicon": {"filename": lexpath.name, "sha256": lexhash},
              "native_python_legal_root_parity_positions": parity_count,
              "positions": 12, "early_positions": 6, "middle_positions": 6,
              "roots_per_position": 4, "discovery_worlds_per_position": DISCOVERY_WORLDS,
              "heldout_worlds_per_position": HELDOUT_WORLDS,
              "root_switched_positions": sum(row["root_switched"] for row in records),
              "mean_candidate_minus_control_under_model_policy": primary,
              "cluster_bootstrap_95_under_model_policy": primary_ci,
              "mean_candidate_minus_control_under_max_score_policy": max_mean,
              "cluster_bootstrap_95_under_max_score_policy": max_ci,
              "phase_results": phases, "position_results": records,
              "elapsed_seconds": round(time.perf_counter() - started, 3),
              "position_evaluation_seconds": round(time.perf_counter() - eval_start, 3)}
    OUTPUT.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"positions": 12, "switches": result["root_switched_positions"],
                      "model_policy_delta": primary, "model_policy_ci": primary_ci,
                      "max_score_policy_delta": max_mean, "max_score_policy_ci": max_ci,
                      "phases": phases, "elapsed_seconds": result["elapsed_seconds"]}, indent=2), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
