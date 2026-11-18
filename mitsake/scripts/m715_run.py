"""Evaluate the unchanged M714 model on the frozen M715 target-root cohort."""
from __future__ import annotations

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
FREEZE = EXP / "M-715_implementation_freeze.json"
COHORT = EXP / "M-715_target_cohort.json"
OUT = EXP / "M-715_target_results.json"
WORLDS, ACTIONS = 128, 12
ROOT_CAP, SPLIT_CAP = 180.0, 14_400.0

from m310_candidate_audit import _board, _placements_key, _public_unseen, _rack, _rank_search_candidates
from scrabble_engine.game import PublicView
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.m714_value_distillation import RidgeValueModel, action_features
from scrabble_engine.moves import generate_plays
from scrabble_engine.native_bridge import native_diagnostic_depth2_trial_value, native_rank_search_candidates


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def canonical_sha(value: dict) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def verify_freeze() -> dict:
    doc = json.loads(FREEZE.read_text(encoding="utf-8")); body = dict(doc)
    claimed = body.pop("freeze_sha256", None)
    if doc.get("status") != "FROZEN_PRE_COLLECTION" or claimed != canonical_sha(body):
        raise RuntimeError("M715 implementation freeze checksum invalid")
    for item in doc["frozen_files"]:
        path = Path(item["path"]) if Path(item["path"]).is_absolute() else ROOT / item["path"]
        if not path.is_file() or path.stat().st_size != item["bytes"] or sha(path) != item["sha256"]:
            raise RuntimeError(f"M715 frozen source changed: {item['path']}")
    return doc


def seed_stream(label: str, row: dict) -> int:
    value = f"M715:{label}:{row['source_seed']}:{row['turn_index']}".encode("ascii")
    return int.from_bytes(hashlib.sha256(value).digest()[:8], "little")


def draw_world(seed: int, unseen_tokens: list[str], rack_size: int, index: int) -> list[str]:
    return random.Random(seed + index * 0x9E3779B1).sample(unseen_tokens, rack_size)


def make_root(row: dict, lexicon):
    board_rows = ["".join("." if cell is None else cell for cell in line) for line in row["board"]]
    board, rack = _board(board_rows), _rack("".join(row["rack"]))
    unseen = {str(k): int(v) for k, v in row["unseen"].items() if int(v)}
    if dict(_public_unseen(board_rows, rack)) != unseen:
        raise ValueError("M715 recorded unseen multiset differs from public state")
    if sum(unseen.values()) != int(row["opponent_rack_size"]) + int(row["bag_count"]):
        raise ValueError("M715 public tile conservation failed")
    view = PublicView(board=board, rack=rack, unseen=unseen,
                      opponent_rack_size=int(row["opponent_rack_size"]),
                      bag_count=int(row["bag_count"]), scores=tuple(map(int, row["scores"])),
                      player=int(row["player"]), lexicon=lexicon, endgame_mode="wespa_double",
                      consecutive_zeros=int(row["consecutive_zeros"]))
    all_plays = generate_plays(board, rack, lexicon)
    py = _rank_search_candidates(all_plays, view, candidates=ACTIONS,
                                 candidate_pool="equity_score_union")[:ACTIONS]
    native = native_rank_search_candidates(view, candidates=ACTIONS,
                                           candidate_pool="equity_score_union")[:ACTIONS]
    keys = [_placements_key(move) for move in native]
    if keys != [_placements_key(move) for move in py] or len(keys) != ACTIONS or len(set(keys)) != ACTIONS:
        raise ValueError("M715 Python/Rust top-12 candidate parity failed")
    legal = {_placements_key(move) for move in all_plays}
    if any(key not in legal for key in keys):
        raise ValueError("M715 candidate support contains an illegal move")
    features = [action_features(view, move, len(all_plays)) for move in native]
    if any(len(x) != 33 or any(not math.isfinite(float(v)) for v in x) for x in features):
        raise ValueError("M715 action features invalid")
    tokens = [token for token, count in sorted(unseen.items()) for _ in range(count)]
    return view, native, features, tokens


def evaluate_root(row: dict, lexicon, model: RidgeValueModel):
    started = time.perf_counter(); deadline = started + ROOT_CAP
    view, actions, features, tokens = make_root(row, lexicon)
    board_before = view.board.fingerprint()
    inference_start = time.perf_counter()
    predictions = [model.predict(x) for x in features]
    inference_ms = (time.perf_counter() - inference_start) * 1000.0
    model_choice = max(range(ACTIONS), key=lambda i: (predictions[i], -i))
    equity_choice = max(range(ACTIONS), key=lambda i: (features[i][0], -i))
    world_base = seed_stream("target_world", row)
    eval_base = seed_stream("target_eval", row)
    returns = [[] for _ in actions]
    world_ids, eval_ids, digests = [], [], []
    for wi in range(WORLDS):
        if time.perf_counter() > deadline:
            raise TimeoutError("M715 root exceeded 180-second cap")
        hand = draw_world(world_base, tokens, view.opponent_rack_size, wi)
        eval_seed = eval_base + wi
        world_ids.append(world_base + wi * 0x9E3779B1)
        eval_ids.append(eval_seed)
        digests.append(hashlib.sha256("".join(hand).encode("ascii")).hexdigest())
        for ai, action in enumerate(actions):
            value = float(native_diagnostic_depth2_trial_value(view, action, hand, seed=eval_seed))
            if not math.isfinite(value):
                raise ValueError("M715 native reference returned nonfinite value")
            returns[ai].append(value)
    means = [statistics.fmean(values) for values in returns]
    oracle = max(range(ACTIONS), key=lambda i: (means[i], -i))
    if view.board.fingerprint() != board_before:
        raise ValueError("M715 reference evaluator mutated the root board")
    return {"source_seed": int(row["source_seed"]), "turn_index": int(row["turn_index"]),
            "player": int(row["player"]), "search_seat": int(row["search_seat"]),
            "opponent_profile": row["opponent_profile"],
            "candidate_keys": [[list(p) for p in _placements_key(move)] for move in actions],
            "predictions": predictions, "model_choice": model_choice,
            "equity_choice": equity_choice, "oracle_choice": oracle,
            "reference_candidate_means": means,
            "model_regret": means[oracle] - means[model_choice],
            "equity_regret": means[oracle] - means[equity_choice],
            "inference_ms": inference_ms, "evaluations": sum(map(len, returns)),
            "per_action_counts": [len(values) for values in returns],
            "world_ids": world_ids, "evaluator_ids": eval_ids,
            "world_digests": digests, "elapsed_seconds": time.perf_counter() - started}


def main() -> None:
    if OUT.exists():
        raise FileExistsError("refusing to overwrite M715 target results")
    freeze = verify_freeze()
    cohort = json.loads(COHORT.read_text(encoding="utf-8"))
    cb = dict(cohort); ch = cb.pop("cohort_sha256", None)
    if cohort.get("status") != "COHORT_FROZEN" or cohort.get("root_count") != 20 or ch != canonical_sha(cb):
        raise RuntimeError("M715 target cohort is incomplete or corrupt")
    if cohort["implementation_freeze_sha256"] != sha(FREEZE):
        raise RuntimeError("M715 target cohort/freeze linkage mismatch")
    model_doc = json.loads((EXP / "M-714_model_freeze.json").read_text(encoding="utf-8"))
    mb = dict(model_doc); embedded = mb.pop("model_sha256", None)
    if embedded != canonical_sha(mb) or embedded != freeze["m714_model_embedded_sha256"]:
        raise RuntimeError("M715 frozen M714 model canonical digest invalid")
    if sha(EXP / "M-714_model_freeze.json") != freeze["m714_model_file_sha256"]:
        raise RuntimeError("M715 frozen M714 model file changed")
    model_data = model_doc["model"]
    model = RidgeValueModel(tuple(model_data["mean"]), tuple(model_data["scale"]),
                            tuple(model_data["weights"]), float(model_data["intercept"]),
                            float(model_data["alpha"]))
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    started = time.perf_counter(); outputs = []
    for index, row in enumerate(cohort["roots"], 1):
        if time.perf_counter() - started > SPLIT_CAP:
            raise TimeoutError("M715 target split exceeded 14,400-second cap")
        outputs.append(evaluate_root(row, lexicon, model))
        print(f"M715 target: root {index}/{len(cohort['roots'])}; elapsed={time.perf_counter()-started:.1f}s", flush=True)
    payload = {"experiment": "M715", "stage": "target", "status": "COMPLETE",
               "implementation_freeze_sha256": sha(FREEZE), "cohort_sha256": ch,
               "m714_model_file_sha256": sha(EXP / "M-714_model_freeze.json"),
               "m714_model_embedded_sha256": embedded,
               "roots_complete": len(outputs), "elapsed_seconds": time.perf_counter()-started,
               "roots": outputs}
    payload["results_sha256"] = canonical_sha(payload)
    tmp = OUT.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(payload, indent=2)+"\n", encoding="utf-8"); tmp.replace(OUT)
    print(json.dumps({"status": payload["status"], "roots": len(outputs),
                      "elapsed_seconds": payload["elapsed_seconds"],
                      "results_sha256": payload["results_sha256"]}, indent=2))


if __name__ == "__main__":
    main()
