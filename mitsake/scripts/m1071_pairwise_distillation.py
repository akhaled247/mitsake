"""Bounded M1071 seed-cluster pairwise search distillation screen."""
from __future__ import annotations

import hashlib
import json
import math
import random
import statistics
import sys
import time
from itertools import combinations
from pathlib import Path

import numpy as np
from scipy.stats import t as student_t

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
COHORT = EXP / "M-1071_pairwise_distillation_cohort.json"
VALUES = EXP / "M-1071_pairwise_distillation_values.jsonl"
MODEL = EXP / "M-1071_pairwise_distillation_model.json"
RESULT = EXP / "M-1071_pairwise_distillation_result.json"
sys.path.insert(0, str(ROOT / "mitsake"))
sys.path.insert(0, str(ROOT / "mitsake" / "scripts"))

from m310_candidate_audit import _board, _placements_key, _rack
from scrabble_engine.agents import _rank_search_candidates
from scrabble_engine.game import PublicView
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.m714_value_distillation import FEATURE_NAMES, action_features
from scrabble_engine.moves import generate_plays, notation
from scrabble_engine.native_bridge import (
    native_diagnostic_depth2_trial_value, native_diagnostic_depth2_trial_values,
)

INITIAL_WORLDS = 32
MAX_DISCOVERY_WORLDS = 64
VALIDATION_WORLDS = 128
TEMPERATURE = 2.0
ALPHA = 10.0


def sha_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha_file(path: Path) -> str:
    return sha_bytes(path.read_bytes())


def canonical_sha(obj: dict) -> str:
    return sha_bytes(json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False).encode())


def load_cohort() -> dict:
    cohort = json.loads(COHORT.read_text(encoding="utf-8"))
    claimed = cohort.pop("cohort_sha256", None)
    if claimed != canonical_sha(cohort) or cohort.get("status") != "COHORT_FROZEN_BEFORE_NATIVE_VALUES":
        raise RuntimeError("M1071 cohort hash/status mismatch")
    for name, digest in cohort["source_sha256"].items():
        if sha_file(EXP / name) != digest:
            raise RuntimeError(f"M1071 source changed after freeze: {name}")
    cohort["cohort_sha256"] = claimed
    return cohort


def root_id(root: dict) -> str:
    material = f"M1071:{root['source']}:{root['seed']}:{root['candidate_starts']}:{root['turn_index']}".encode()
    return sha_bytes(material)


def stream_seed(root: dict, label: str, index: int) -> int:
    raw = f"M1071:{label}:{root_id(root)}:{index}".encode()
    return int.from_bytes(hashlib.sha256(raw).digest()[:8], "little")


def build_root(root: dict, lexicon):
    pv = root["public_view"]
    board_rows = ["".join("." if cell is None else str(cell) for cell in row) for row in pv["board"]]
    board, rack = _board(board_rows), _rack("".join(pv["acting_rack"]))
    unseen = {str(k): int(v) for k, v in pv["unseen_combined"].items() if int(v)}
    if sum(unseen.values()) != int(pv["bag_count"]) + int(pv["opponent_rack_size"]):
        raise ValueError("M1071 public unseen count mismatch")
    view = PublicView(board=board, rack=rack, unseen=unseen,
                      opponent_rack_size=int(pv["opponent_rack_size"]),
                      bag_count=int(pv["bag_count"]), scores=tuple(map(int, pv["scores"])),
                      player=int(pv["player"]), lexicon=lexicon,
                      endgame_mode=str(pv["endgame_mode"]),
                      consecutive_zeros=int(pv["consecutive_zeros"]))
    legal = generate_plays(board, rack, lexicon)
    archived_key = tuple(sorted((int(p["row"]), int(p["col"]), str(p["letter"]), bool(p["is_blank"]))
                                for p in root["archived_move"]["placements"]))
    keys = {_placements_key(move) for move in legal}
    if archived_key not in keys:
        raise ValueError("archived action is not legal in reconstructed public view")
    scored = [(float(action_features(view, move, len(legal))[0]), move) for move in legal]
    scored.sort(key=lambda pair: (-pair[0], _placements_key(pair[1])))
    actions = [move for _, move in scored[:8]]
    action_keys = [_placements_key(move) for move in actions]
    if archived_key not in action_keys:
        actions.append(next(move for move in legal if _placements_key(move) == archived_key))
    features = [action_features(view, move, len(legal)) for move in actions]
    return view, legal, actions, features, archived_key


def world_for(view: PublicView, root: dict, index: int, label: str):
    tokens = [token for token, count in sorted(view.unseen.items()) for _ in range(int(count))]
    seed = stream_seed(root, f"{label}:world", index)
    rng = random.Random(seed)
    hand = rng.sample(tokens, int(view.opponent_rack_size))
    evaluator_seed = stream_seed(root, f"{label}:eval", index)
    return hand, evaluator_seed, seed


def eval_actions(view, actions, root, indices, label):
    values = [[] for _ in actions]
    worlds, evals, digests = [], [], []
    before = view.board.fingerprint()
    start = time.perf_counter()
    for wi in indices:
        hand, eval_seed, world_seed = world_for(view, root, wi, label)
        worlds.append(world_seed); evals.append(eval_seed)
        digests.append(sha_bytes("".join(hand).encode()))
    world_specs = []
    for wi in indices:
        hand, eval_seed, _ = world_for(view, root, wi, label)
        world_specs.append({"rack": hand, "evaluator_seed": eval_seed})
    matrix = native_diagnostic_depth2_trial_values(
        view, actions, world_specs, transition="legal_state", endgame_mode=view.endgame_mode)
    values = [[float(value) for value in row] for row in matrix]
    if any(not math.isfinite(value) for row in values for value in row):
        raise ValueError("M1071 native teacher produced nonfinite value")
    if view.board.fingerprint() != before:
        raise RuntimeError("M1071 teacher mutated the public root")
    return values, worlds, evals, digests, (time.perf_counter() - start) * 1000


def gap_stats(a, b):
    diffs = np.asarray(a, dtype=float) - np.asarray(b, dtype=float)
    n = len(diffs)
    mean = float(np.mean(diffs))
    se = float(np.std(diffs, ddof=1) / math.sqrt(n)) if n > 1 else math.inf
    half = float(student_t.ppf(0.975, n - 1) * se) if n > 1 else math.inf
    return {"n": n, "mean": mean, "se": se, "ci95": [mean - half, mean + half],
            "confident": bool(mean - half > 0 or mean + half < 0)}


def collect_root(root, lexicon):
    started = time.perf_counter()
    view, legal, actions, features, archived_key = build_root(root, lexicon)
    values, world_ids, evaluator_ids, digests, initial_ms = eval_actions(
        view, actions, root, range(INITIAL_WORLDS), "discovery")
    pairs = []
    ambiguous_actions = set()
    for i, j in combinations(range(len(actions)), 2):
        stats = gap_stats(values[i], values[j])
        if not stats["confident"]:
            ambiguous_actions.update((i, j))
        pairs.append({"i": i, "j": j, **stats})
    extra_ms = 0.0
    extra_world_ids, extra_eval_ids, extra_digests = [], [], []
    extra_values = [[] for _ in actions]
    if ambiguous_actions:
        ext, extra_world_ids, extra_eval_ids, extra_digests, extra_ms = eval_actions(
            view, [actions[i] for i in sorted(ambiguous_actions)], root,
            range(INITIAL_WORLDS, MAX_DISCOVERY_WORLDS), "discovery")
        for local, ai in enumerate(sorted(ambiguous_actions)):
            extra_values[ai] = ext[local]
    confident_pairs = []
    for pair in pairs:
        i, j = pair["i"], pair["j"]
        left, right = values[i], values[j]
        if not pair["confident"]:
            if i in ambiguous_actions and j in ambiguous_actions and len(extra_values[i]) == 32 and len(extra_values[j]) == 32:
                left, right = left + extra_values[i], right + extra_values[j]
            else:
                continue
            pair.update(gap_stats(left, right))
        if pair["confident"]:
            pair["target"] = 1.0 / (1.0 + math.exp(-max(-40.0, min(40.0, pair["mean"] / TEMPERATURE))))
            confident_pairs.append(pair)
    archived_index = next(i for i, move in enumerate(actions) if _placements_key(move) == archived_key)
    equity_index = max(range(len(actions)), key=lambda i: (features[i][0], -i))
    return {
        "source": root["source"], "seed": root["seed"], "cluster": root["cluster"],
        "split": root["split"], "phase": root["phase"], "turn_index": root["turn_index"],
        "candidate_starts": root["candidate_starts"], "legal_count": len(legal),
        "action_keys": [[list(p) for p in _placements_key(m)] for m in actions],
        "notations": [notation(view.board, m) for m in actions], "features": features,
        "archived_index": archived_index, "equity_index": equity_index,
        "initial_values": values, "extra_values": extra_values,
        "initial_world_ids": world_ids, "initial_evaluator_ids": evaluator_ids,
        "initial_world_digests": digests, "extra_world_ids": extra_world_ids,
        "extra_evaluator_ids": extra_eval_ids, "extra_world_digests": extra_digests,
        "pair_gaps": pairs, "training_pairs": confident_pairs,
        "ambiguous_pair_count_after64": sum(not p["confident"] for p in pairs),
        "discovery_world_count": INITIAL_WORLDS + (32 if ambiguous_actions else 0),
        "discovery_calls": len(actions) * (INITIAL_WORLDS + len(ambiguous_actions) * 32 / len(actions)),
        "native_wall_ms": initial_ms + extra_ms, "elapsed_ms": (time.perf_counter() - started) * 1000,
    }


def sigmoid(x):
    return 1.0 / (1.0 + np.exp(-np.clip(x, -40.0, 40.0)))


def fit_ranker(rows):
    matrices = [np.asarray(r["features"], dtype=float) for r in rows]
    all_x = np.concatenate(matrices, axis=0)
    mean, scale = all_x.mean(axis=0), all_x.std(axis=0)
    scale[scale < 1e-12] = 1.0
    pair_rows, targets, weights = [], [], []
    for row, x in zip(rows, matrices, strict=True):
        z = (x - mean) / scale
        pairs = row["training_pairs"]
        if not pairs:
            continue
        for p in pairs:
            pair_rows.append(z[p["i"]] - z[p["j"]])
            targets.append(float(p["target"]))
            weights.append(1.0 / len(pairs))
    if not pair_rows:
        raise RuntimeError("M1071 has no reliable development pair gaps")
    design, labels, sample_weights = np.asarray(pair_rows), np.asarray(targets), np.asarray(weights)
    coef = np.zeros(design.shape[1], dtype=float)
    def objective(w):
        logits = design @ w
        return float(sample_weights @ (np.logaddexp(0.0, logits) - labels * logits)
                     + 0.5 * ALPHA * (w @ w))
    current = objective(coef)
    for _ in range(100):
        probs = sigmoid(design @ coef)
        grad = design.T @ (sample_weights * (probs - labels)) + ALPHA * coef
        curvature = sample_weights * probs * (1 - probs)
        hess = (design.T * curvature) @ design + ALPHA * np.eye(design.shape[1])
        step = np.linalg.solve(hess, grad)
        if np.max(np.abs(step)) < 1e-10:
            break
        rate = 1.0
        while rate >= 2 ** -20:
            cand = coef - rate * step
            loss = objective(cand)
            if loss <= current:
                break
            rate *= 0.5
        if rate < 2 ** -20:
            break
        coef, current = cand, loss
        if np.max(np.abs(rate * step)) < 1e-9:
            break
    return {"feature_names": list(FEATURE_NAMES), "mean": mean.tolist(), "scale": scale.tolist(),
            "weights": coef.tolist(), "temperature": TEMPERATURE, "alpha": ALPHA,
            "iterations": 100, "reliable_training_pairs": len(pair_rows),
            "development_roots_with_pairs": sum(bool(r["training_pairs"]) for r in rows),
            "objective": current}


def predict(model, features):
    x = np.asarray(features, dtype=float)
    return ((x - np.asarray(model["mean"])) / np.asarray(model["scale"])) @ np.asarray(model["weights"])


def cluster_bootstrap(deltas, seed):
    grouped = {}
    for row in deltas:
        grouped.setdefault(row["cluster"], []).append(float(row["delta"]))
    vals = [statistics.fmean(v) for v in grouped.values()]
    rng = random.Random(seed); n = len(vals)
    boot = sorted(statistics.fmean(vals[rng.randrange(n)] for _ in range(n)) for _ in range(10000))
    return {"clusters": n, "mean": statistics.fmean(vals),
            "ci95": [boot[249], boot[9749]], "cluster_means": vals}


def preflight():
    out = EXP / "M-1071_pairwise_distillation_batch_preflight.json"
    if out.exists():
        raise FileExistsError("M1071 preflight exists; refusing overwrite")
    cohort = load_cohort()
    root = next(r for r in cohort["roots"] if r["split"] == "development")
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    view, legal, actions, _, archived_key = build_root(root, lexicon)
    hand, seed, world_id = world_for(view, root, 0, "preflight")
    start = time.perf_counter()
    one = native_diagnostic_depth2_trial_value(view, actions[0], hand, seed=seed,
        consecutive_zeros=view.consecutive_zeros, transition="legal_state", reply_model="max_score")
    direct_ms = (time.perf_counter() - start) * 1000
    specs=[]
    for wi in range(4):
        rack, eval_seed, _ = world_for(view, root, wi, "preflight")
        specs.append({"rack":rack,"evaluator_seed":eval_seed})
    batch_start=time.perf_counter()
    batch=native_diagnostic_depth2_trial_values(view,actions,specs,transition="legal_state",endgame_mode=view.endgame_mode)
    batch_ms=(time.perf_counter()-batch_start)*1000
    if not math.isfinite(one) or not math.isclose(float(batch[0][0]),one,rel_tol=0,abs_tol=1e-9):
        raise RuntimeError("M1071 direct/batched native value parity failed")
    body = {"experiment":"M1071","status":"PASS","cohort_sha256":cohort["cohort_sha256"],
        "root_cluster":root["cluster"],"root_phase":root["phase"],"legal_move_count":len(legal),
        "candidate_count":len(actions),"archived_action_legal":archived_key in {_placements_key(m) for m in legal},
        "direct_value":one,"world_id":world_id,"evaluator_id":seed,
        "direct_call_wall_ms":direct_ms,"batch_actions":len(actions),"batch_worlds":4,
        "batch_call_wall_ms":batch_ms,"direct_batch_parity":True,"board_unchanged":True,
        "native_transition":"legal_state","native_reply_model":"max_score"}
    body["preflight_sha256"] = canonical_sha(body)
    out.write_text(json.dumps(body,indent=2,allow_nan=False)+"\n",encoding="utf-8")
    print(json.dumps(body,indent=2))


def run():
    if MODEL.exists() or RESULT.exists():
        raise FileExistsError("M1071 final output exists; refusing overwrite/reuse")
    cohort = load_cohort()
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    collected = []
    completed = {}
    if VALUES.exists():
        for line in VALUES.read_text(encoding="utf-8").splitlines():
            if not line:
                continue
            row = json.loads(line)
            if row.get("cohort_sha256") != cohort["cohort_sha256"]:
                raise RuntimeError("M1071 partial values belong to a different cohort")
            key=(row["source"],int(row["seed"]),bool(row["candidate_starts"]),int(row["turn_index"]))
            if key in completed:
                raise RuntimeError("duplicate completed M1071 root in progress file")
            completed[key]=row
    with VALUES.open("a" if VALUES.exists() else "x", encoding="utf-8", newline="\n") as stream:
        for idx, root in enumerate(cohort["roots"], 1):
            key=(root["source"],int(root["seed"]),bool(root["candidate_starts"]),int(root["turn_index"]))
            if key in completed:
                row=completed[key]
                collected.append(row)
                continue
            row = collect_root(root, lexicon)
            row["cohort_sha256"] = cohort["cohort_sha256"]
            stream.write(json.dumps(row, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n")
            stream.flush()
            collected.append(row)
            print(f"M1071 discovery {idx}/{len(cohort['roots'])} {root['cluster']} {root['phase']} "
                  f"calls={row['discovery_calls']:.0f} confident_pairs={len(row['training_pairs'])} "
                  f"ambiguous64={row['ambiguous_pair_count_after64']} wall={row['elapsed_ms']:.0f}ms", flush=True)

    development = [r for r in collected if r["split"] == "development"]
    holdout = [r for r in collected if r["split"] == "holdout"]
    model = fit_ranker(development)
    model_doc = {"experiment": "M1071", "status": "FROZEN_AFTER_DEVELOPMENT_ONLY_FIT",
                 "cohort_sha256": cohort["cohort_sha256"], "development_clusters": cohort["development_clusters"],
                 "model": model}
    model_doc["model_sha256"] = canonical_sha(model_doc)
    MODEL.write_text(json.dumps(model_doc, indent=2, allow_nan=False) + "\n", encoding="utf-8")

    comparisons = {"model_vs_equity": [], "model_vs_budget96": []}
    latency_ms = []
    holdout_rows = []
    for root, disc in zip(cohort["roots"], collected, strict=True):
        if root["split"] != "holdout":
            continue
        feats = disc["features"]
        t0 = time.perf_counter(); scores = predict(model, feats); latency_ms.append((time.perf_counter()-t0)*1000)
        model_idx = max(range(len(scores)), key=lambda i: (scores[i], -i))
        equity_idx, budget_idx = disc["equity_index"], disc["archived_index"]
        validation_values, world_ids, eval_ids, digests, wall_ms = eval_actions(
            # Rebuild view from frozen public data for fresh validation stream.
            build_root(root, lexicon)[0],
            [build_root(root, lexicon)[2][i] for i in sorted(set((model_idx, equity_idx, budget_idx)))],
            root, range(VALIDATION_WORLDS), "validation")
        unique = sorted(set((model_idx, equity_idx, budget_idx)))
        by_action = {action_i: validation_values[k] for k, action_i in enumerate(unique)}
        mvals, evalvals, bvals = by_action[model_idx], by_action[equity_idx], by_action[budget_idx]
        dm_eq = [a-b for a,b in zip(mvals, evalvals, strict=True)]
        dm_bud = [a-b for a,b in zip(mvals, bvals, strict=True)]
        comparisons["model_vs_equity"].append({"cluster":root["cluster"],"delta":statistics.fmean(dm_eq),"n":len(dm_eq)})
        comparisons["model_vs_budget96"].append({"cluster":root["cluster"],"delta":statistics.fmean(dm_bud),"n":len(dm_bud)})
        holdout_rows.append({"cluster":root["cluster"],"seed":root["seed"],"phase":root["phase"],
            "choices":{"model":model_idx,"equity":equity_idx,"budget96":budget_idx},
            "actions":{"model":disc["notations"][model_idx],"equity":disc["notations"][equity_idx],"budget96":disc["notations"][budget_idx]},
            "validation_mean":{"model":statistics.fmean(mvals),"equity":statistics.fmean(evalvals),"budget96":statistics.fmean(bvals)},
            "model_vs_equity_world_mean_delta":statistics.fmean(dm_eq),
            "model_vs_budget96_world_mean_delta":statistics.fmean(dm_bud),
            "validation_world_ids":world_ids,"validation_evaluator_ids":eval_ids,
            "validation_world_digests":digests,"validation_calls":len(unique)*VALIDATION_WORLDS,
            "validation_native_wall_ms":wall_ms,"legal_count":disc["legal_count"]})

    # Reliability uses independent discovery batches only when ambiguity caused a second batch.
    signs=[]
    for row in holdout:
        for pair in row["pair_gaps"]:
            i,j=pair["i"],pair["j"]
            if len(row["extra_values"][i])==32 and len(row["extra_values"][j])==32:
                first=statistics.fmean(a-b for a,b in zip(row["initial_values"][i],row["initial_values"][j],strict=True))
                second=statistics.fmean(a-b for a,b in zip(row["extra_values"][i],row["extra_values"][j],strict=True))
                if first and second: signs.append((first>0)==(second>0))
    stats_eq=cluster_bootstrap(comparisons["model_vs_equity"],1071001)
    stats_budget=cluster_bootstrap(comparisons["model_vs_budget96"],1071002)
    result={"experiment":"M1071","status":"COMPLETE","cohort_sha256":cohort["cohort_sha256"],
        "model_sha256":model_doc["model_sha256"],"root_count":len(collected),
        "development_roots":len(development),"holdout_roots":len(holdout),
        "development_clusters":len(cohort["development_clusters"]),"holdout_clusters":len(cohort["holdout_clusters"]),
        "candidate_actions_per_root":statistics.mean(len(r["features"]) for r in collected),
        "reliable_training_pairs":model["reliable_training_pairs"],
        "development_roots_with_pairs":model["development_roots_with_pairs"],
        "holdout_teacher_pair_sign_agreement":{"agree":sum(signs),"total":len(signs),"rate":statistics.mean(signs) if signs else None},
        "paired_world_utility_delta_model_minus_equity":stats_eq,
        "paired_world_utility_delta_model_minus_budget96":stats_budget,
        "inference_latency_ms":{"mean":statistics.fmean(latency_ms),"p95":float(np.quantile(latency_ms,.95)),"max":max(latency_ms)},
        "heldout":holdout_rows,
        "validation_model_is_two_decision_depth2_utility_not_win_rate":True}
    result["result_sha256"]=canonical_sha(result)
    RESULT.write_text(json.dumps(result,indent=2,allow_nan=False)+"\n",encoding="utf-8")
    print(json.dumps({"status":result["status"],"roots":len(collected),"training_pairs":model["reliable_training_pairs"],
        "teacher_sign_agreement":result["holdout_teacher_pair_sign_agreement"],
        "delta_model_equity":stats_eq["mean"],"ci_model_equity":stats_eq["ci95"],
        "delta_model_budget96":stats_budget["mean"],"ci_model_budget96":stats_budget["ci95"],
        "inference_ms":result["inference_latency_ms"]},indent=2))


if __name__ == "__main__":
    if sys.argv[1:] == ["--preflight"]:
        preflight()
    elif not sys.argv[1:]:
        run()
    else:
        raise SystemExit("usage: m1071_pairwise_distillation.py [--preflight]")
