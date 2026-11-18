"""Generate counterfactual M714 labels or score the frozen model on heldout roots."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import random
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))
sys.path.insert(0, str(ROOT / "mitsake" / "scripts"))
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
FREEZE = EXP / "M-714_implementation_freeze.json"
DEV_WORLDS, HOLDOUT_WORLDS, ACTIONS = 24, 128, 12
ROOT_CAP, SPLIT_CAP = 180.0, 14_400.0
from m310_candidate_audit import _board, _placements_key, _public_unseen, _rack, _rank_search_candidates
from scrabble_engine.game import PublicView
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.m714_value_distillation import action_features, fit_ridge, RidgeValueModel
from scrabble_engine.moves import generate_plays
from scrabble_engine.native_bridge import native_diagnostic_depth2_trial_value, native_rank_search_candidates


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def stream_seed(label: str, row: dict) -> int:
    value = f"M714:{label}:{row['source_seed']}:{row['turn_index']}".encode("ascii")
    return int.from_bytes(hashlib.sha256(value).digest()[:8], "little")


def verify_freeze():
    data = json.loads(FREEZE.read_text(encoding="utf-8")); body = dict(data)
    claimed = body.pop("freeze_sha256", None)
    if claimed != hashlib.sha256(json.dumps(body, sort_keys=True, separators=(",", ":")).encode()).hexdigest():
        raise RuntimeError("M714 source freeze checksum invalid")
    for item in data["frozen_files"]:
        path = ROOT / item["path"]
        if not path.is_file() or path.stat().st_size != item["bytes"] or sha(path) != item["sha256"]:
            raise RuntimeError(f"M714 source changed after freeze: {item['path']}")
    return data


def build_context(row: dict, lexicon):
    board_rows = ["".join("." if cell is None else cell for cell in line) for line in row["board"]]
    board, rack = _board(board_rows), _rack("".join(row["rack"]))
    unseen = {str(k): int(v) for k, v in row["unseen"].items() if int(v)}
    if dict(_public_unseen(board_rows, rack)) != unseen:
        raise ValueError("M714 public unseen multiset differs from reconstructed inventory")
    if sum(unseen.values()) != int(row["opponent_rack_size"]) + int(row["bag_count"]):
        raise ValueError("M714 public tile conservation failed")
    view = PublicView(board=board, rack=rack, unseen=unseen,
                      opponent_rack_size=int(row["opponent_rack_size"]), bag_count=int(row["bag_count"]),
                      scores=tuple(map(int, row["scores"])), player=int(row["player"]),
                      lexicon=lexicon, endgame_mode="wespa_double",
                      consecutive_zeros=int(row["consecutive_zeros"]))
    plays = generate_plays(board, rack, lexicon)
    py = _rank_search_candidates(plays, view, candidates=ACTIONS,
                                 candidate_pool="equity_score_union")[:ACTIONS]
    native = native_rank_search_candidates(view, candidates=ACTIONS,
                                           candidate_pool="equity_score_union")[:ACTIONS]
    keys = [_placements_key(move) for move in native]
    if keys != [_placements_key(move) for move in py] or len(keys) != ACTIONS or len(set(keys)) != ACTIONS:
        raise ValueError("M714 Python/Rust top-12 candidate parity failed")
    legal = {_placements_key(move) for move in plays}
    if any(key not in legal for key in keys):
        raise ValueError("M714 native candidate is not a legal Python move")
    features = [action_features(view, move, len(plays)) for move in native]
    if any(len(x) != 33 or any(not math.isfinite(float(v)) for v in x) for x in features):
        raise ValueError("M714 action feature vector is invalid")
    unseen_tokens = [tile for tile, count in sorted(unseen.items()) for _ in range(count)]
    return view, native, features, unseen_tokens


def scenario(seed_base: int, tokens: list[str], rack_size: int, i: int) -> list[str]:
    return random.Random(seed_base + i * 0x9E3779B1).sample(tokens, rack_size)


def evaluate_root(row: dict, lexicon, stage: str, model: RidgeValueModel | None = None):
    started = time.perf_counter(); deadline = started + ROOT_CAP
    view, moves, features, unseen = build_context(row, lexicon)
    if stage == "development":
        worlds_count, stream_label = DEV_WORLDS, "discovery_world"
        base = stream_seed(stream_label, row)
        eval_base = stream_seed("discovery_eval", row)
        returns = [[] for _ in moves]
        for wi in range(worlds_count):
            hand = scenario(base, unseen, view.opponent_rack_size, wi)
            transition_seed = eval_base + wi
            for ai, move in enumerate(moves):
                if time.perf_counter() > deadline:
                    raise TimeoutError("M714 development root exceeded 180s")
                value = float(native_diagnostic_depth2_trial_value(view, move, hand, seed=transition_seed))
                if not math.isfinite(value):
                    raise ValueError("M714 native label is nonfinite")
                returns[ai].append(value)
        means = [statistics.fmean(v) for v in returns]
        world_ids = [base + wi * 0x9E3779B1 for wi in range(worlds_count)]
        eval_ids = [eval_base + wi for wi in range(worlds_count)]
        result = {"source_seed": int(row["source_seed"]), "turn_index": int(row["turn_index"]),
                  "generator_profile": row["generator_profile"],
                  "candidate_keys": [[list(p) for p in _placements_key(move)] for move in moves],
                  "features": features, "target_means": means,
                  "per_action_counts": [len(v) for v in returns],
                  "evaluations": sum(map(len, returns)),
                  "world_ids": world_ids, "evaluator_ids": eval_ids,
                  "world_digests": [hashlib.sha256("".join(scenario(base, unseen, view.opponent_rack_size, wi)).encode("ascii")).hexdigest()
                                    for wi in range(worlds_count)],
                  "elapsed_seconds": time.perf_counter() - started}
    else:
        if model is None:
            raise ValueError("M714 heldout requires the frozen development value model")
        inference_started = time.perf_counter()
        predictions = [model.predict(x) for x in features]
        inference_ms = (time.perf_counter() - inference_started) * 1000.0
        model_choice = max(range(ACTIONS), key=lambda i: (predictions[i], -i))
        equity_choice = max(range(ACTIONS), key=lambda i: (features[i][0], -i))
        base = stream_seed("heldout_world", row); eval_base = stream_seed("heldout_eval", row)
        returns = [[] for _ in moves]
        world_digests, world_ids, eval_ids = [], [], []
        for wi in range(HOLDOUT_WORLDS):
            hand = scenario(base, unseen, view.opponent_rack_size, wi)
            transition_seed = eval_base + wi
            world_ids.append(base + wi * 0x9E3779B1); eval_ids.append(transition_seed)
            world_digests.append(hashlib.sha256("".join(hand).encode("ascii")).hexdigest())
            for ai, move in enumerate(moves):
                if time.perf_counter() > deadline:
                    raise TimeoutError("M714 heldout root exceeded 180s")
                value = float(native_diagnostic_depth2_trial_value(view, move, hand, seed=transition_seed))
                if not math.isfinite(value):
                    raise ValueError("M714 heldout reference is nonfinite")
                returns[ai].append(value)
        means = [statistics.fmean(v) for v in returns]
        oracle = max(range(ACTIONS), key=lambda i: (means[i], -i))
        result = {"source_seed": int(row["source_seed"]), "turn_index": int(row["turn_index"]),
                  "generator_profile": row["generator_profile"],
                  "candidate_keys": [[list(p) for p in _placements_key(move)] for move in moves],
                  "predictions": predictions, "model_choice": model_choice,
                  "equity_choice": equity_choice, "inference_ms": inference_ms,
                  "reference_candidate_means": means, "oracle_choice": oracle,
                  "model_regret": means[oracle] - means[model_choice],
                  "equity_regret": means[oracle] - means[equity_choice],
                  "evaluations": sum(map(len, returns)),
                  "per_action_counts": [len(v) for v in returns],
                  "world_ids": world_ids, "evaluator_ids": eval_ids,
                  "world_digests": world_digests,
                  "elapsed_seconds": time.perf_counter() - started}
    if result["elapsed_seconds"] > ROOT_CAP:
        raise TimeoutError("M714 root exceeded 180s total cap")
    return result


def main():
    parser = argparse.ArgumentParser(); parser.add_argument("--stage", choices=("development", "heldout"), required=True)
    stage = parser.parse_args().stage
    verify_freeze()
    cohort_path = EXP / f"M-714_{stage}_cohort.json"
    out = EXP / f"M-714_{stage}_results.json"
    if out.exists():
        raise FileExistsError(f"M714 {stage} values already exist")
    cohort = json.loads(cohort_path.read_text(encoding="utf-8"))
    if cohort.get("status") != "COHORT_FROZEN" or cohort.get("root_count") != (40 if stage == "development" else 20):
        raise RuntimeError("M714 frozen cohort incomplete")
    model = None
    if stage == "heldout":
        model_doc = json.loads((EXP / "M-714_model_freeze.json").read_text(encoding="utf-8"))
        body = dict(model_doc); claimed = body.pop("model_sha256", None)
        if claimed != hashlib.sha256(json.dumps(body, sort_keys=True, separators=(",", ":")).encode()).hexdigest():
            raise RuntimeError("M714 model freeze checksum invalid")
        model = RidgeValueModel(tuple(model_doc["model"]["mean"]), tuple(model_doc["model"]["scale"]),
                                tuple(model_doc["model"]["weights"]), float(model_doc["model"]["intercept"]),
                                float(model_doc["model"]["alpha"]))
        if not (EXP / "M-714_development_analysis_freeze.json").is_file():
            raise RuntimeError("M714 heldout evaluation requires development analysis freeze")
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    started = time.perf_counter(); analyses = []
    for index, row in enumerate(cohort["roots"], 1):
        if time.perf_counter() - started > SPLIT_CAP:
            raise TimeoutError("M714 split exceeded 14,400s cap")
        analyses.append(evaluate_root(row, lexicon, stage, model))
        print(f"M714 {stage}: root {index}/{len(cohort['roots'])} complete; "
              f"elapsed={time.perf_counter()-started:.1f}s", flush=True)
    payload = {"experiment": "M714", "status": "COMPLETE", "stage": stage,
               "implementation_freeze_sha256": sha(FREEZE), "cohort_sha256": cohort["cohort_sha256"],
               "model_sha256": sha(EXP / "M-714_model_freeze.json") if model else None,
               "roots_complete": len(analyses), "elapsed_seconds": time.perf_counter()-started,
               "roots": analyses}
    payload["results_sha256"] = hashlib.sha256(
        json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    tmp = out.with_suffix(".json.tmp"); tmp.write_text(json.dumps(payload, indent=2)+"\n", encoding="utf-8"); tmp.replace(out)
    print(json.dumps({"status": payload["status"], "stage": stage, "roots": len(analyses),
                      "elapsed_seconds": payload["elapsed_seconds"], "results_sha256": payload["results_sha256"]}, indent=2))


if __name__ == "__main__":
    main()
