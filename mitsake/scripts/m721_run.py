"""One-shot common-world M721 pairwise-ranker transfer evaluation."""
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
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
FREEZE = EXP / "M-721_implementation_freeze.json"
COHORT = EXP / "M-721_target_cohort.json"
OUT = EXP / "M-721_target_results.json"
ROWS = EXP / "M-721_target_rows.jsonl"
WORLDS, ROOT_CAP, SPLIT_CAP = 128, 180.0, 14400.0
sys.path.insert(0, str(ROOT / "mitsake")); sys.path.insert(0, str(ROOT / "mitsake" / "scripts"))

from m310_candidate_audit import _board, _placements_key, _public_unseen, _rack
from scrabble_engine.game import PublicView
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.m714_value_distillation import RidgeValueModel, action_features
from scrabble_engine.m719_pairwise_ranker import PairwiseRanker
from scrabble_engine.m721_transfer import make_result_shell, validate_result_shell
from scrabble_engine.moves import generate_plays
from scrabble_engine.native_bridge import native_diagnostic_depth2_trial_value, native_rank_search_candidates


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def canonical_sha(value: dict) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def verify(path: Path, status: str, field: str) -> dict:
    doc = json.loads(path.read_text(encoding="utf-8")); body = dict(doc)
    claimed = body.pop(field, None)
    if doc.get("status") != status or claimed != canonical_sha(body):
        raise RuntimeError(f"M721 {path.name} status/checksum failure")
    return doc


def stream_seed(label: str, root: dict) -> int:
    raw = f"M721:{label}:{root['source_seed']}:{root['turn_index']}".encode("ascii")
    return int.from_bytes(hashlib.sha256(raw).digest()[:8], "little")


def build_root(root: dict, lexicon, pair_model, ridge_model):
    board_rows = ["".join("." if cell is None else cell for cell in row) for row in root["board"]]
    board, rack = _board(board_rows), _rack("".join(root["rack"]))
    unseen = {str(token): int(count) for token, count in root["unseen"].items() if int(count)}
    if dict(_public_unseen(board_rows, rack)) != unseen:
        raise ValueError("M721 public unseen multiset mismatch")
    if sum(unseen.values()) != int(root["bag_count"]) + int(root["opponent_rack_size"]):
        raise ValueError("M721 physical tile count mismatch")
    view = PublicView(board=board, rack=rack, unseen=unseen,
                      opponent_rack_size=int(root["opponent_rack_size"]),
                      bag_count=int(root["bag_count"]), scores=tuple(map(int, root["scores"])),
                      player=int(root["player"]), lexicon=lexicon, endgame_mode="wespa_double",
                      consecutive_zeros=int(root["consecutive_zeros"]))
    legal = generate_plays(board, rack, lexicon)
    if not 12 <= len(legal) <= 300 or len(legal) != int(root["legal_count"]):
        raise ValueError("M721 frozen root legal-count eligibility mismatch")
    from scrabble_engine.agents import _rank_search_candidates
    python_actions = _rank_search_candidates(legal, view, candidates=12,
                                               candidate_pool="equity_score_union")[:12]
    actions = native_rank_search_candidates(view, candidates=12,
                                             candidate_pool="equity_score_union")[:12]
    action_keys = [_placements_key(action) for action in actions]
    if len(action_keys) != 12 or len(set(action_keys)) != 12 or action_keys != [
            _placements_key(action) for action in python_actions]:
        raise ValueError("M721 Python/native top-12 candidate parity failed")
    legal_keys = {_placements_key(move) for move in legal}
    if any(key not in legal_keys for key in action_keys):
        raise ValueError("M721 action support contains illegal move")
    features = [action_features(view, action, len(legal)) for action in actions]
    inference_start = time.perf_counter()
    predictions = pair_model.scores(features)
    ridge_scores = [ridge_model.predict(row) for row in features]
    equity_scores = [float(row[0]) for row in features]
    inference_ms = (time.perf_counter() - inference_start) * 1000.0
    candidate_keys = [[list(p) for p in key] for key in action_keys]
    row_shell = make_result_shell(root, candidate_keys, predictions, ridge_scores, equity_scores)
    before = board.fingerprint()
    return view, actions, features, row_shell, before, inference_ms


def evaluate_root(root: dict, lexicon, pair_model, ridge_model) -> dict:
    started = time.perf_counter(); deadline = started + ROOT_CAP
    view, actions, features, out, before, inference_ms = build_root(root, lexicon, pair_model, ridge_model)
    values = [[] for _ in actions]
    world_base, eval_base = stream_seed("world", root), stream_seed("evaluator", root)
    token_pool = [token for token, count in sorted(view.unseen.items()) for _ in range(count)]
    world_ids, evaluator_ids, digests = [], [], []
    calls = 0
    for wi in range(WORLDS):
        if time.perf_counter() > deadline:
            raise TimeoutError("M721 root exceeded 180-second cap")
        hand = random.Random(world_base + wi * 0x9E3779B1).sample(
            token_pool, view.opponent_rack_size)
        evaluator = eval_base + wi
        world_ids.append(world_base + wi * 0x9E3779B1)
        evaluator_ids.append(evaluator)
        digests.append(hashlib.sha256("".join(hand).encode("ascii")).hexdigest())
        for index, action in enumerate(actions):
            value = float(native_diagnostic_depth2_trial_value(
                view, action, hand, seed=evaluator,
                consecutive_zeros=view.consecutive_zeros,
                transition="legal_state", reply_model="max_score"))
            if not math.isfinite(value):
                raise ValueError("M721 native evaluator returned nonfinite value")
            values[index].append(value); calls += 1
    if calls != 1536 or any(len(action_values) != WORLDS for action_values in values):
        raise AssertionError("M721 fixed reference call counts incomplete")
    if view.board.fingerprint() != before:
        raise RuntimeError("M721 native evaluation mutated root board")
    means = [statistics.fmean(action_values) for action_values in values]
    oracle = max(range(12), key=lambda i: (means[i], -i))
    choices = {"pairwise": out["pairwise_choice"], "ridge": out["ridge_choice"],
               "equity": out["equity_choice"]}
    for name, choice in choices.items():
        out[f"{name}_regret"] = means[oracle] - means[choice]
    out["reference_candidate_means"] = means
    out["oracle_choice"] = oracle
    out["world_ids"], out["evaluator_ids"], out["world_digests"] = world_ids, evaluator_ids, digests
    out["calls"], out["per_action_counts"] = calls, [len(v) for v in values]
    out["inference_ms"] = inference_ms
    out["elapsed_seconds"] = time.perf_counter() - started
    validate_result_shell(out)
    json.dumps(out, allow_nan=False)
    return out


def main() -> None:
    if OUT.exists() or ROWS.exists():
        raise FileExistsError("refusing to overwrite M721 target outputs")
    freeze = verify(FREEZE, "FROZEN_PRE_COLLECTION", "freeze_sha256")
    cohort = verify(COHORT, "COHORT_FROZEN", "cohort_sha256")
    if (cohort.get("root_count") != 20 or cohort.get("implementation_freeze_sha256") != sha(FREEZE)
            or cohort.get("search_agent_config") != freeze.get("search_agent_config")):
        raise RuntimeError("M721 cohort/freeze linkage failure")
    model_doc = json.loads((EXP / "M-719_model_freeze.json").read_text(encoding="utf-8"))
    ridge_doc = json.loads((EXP / "M-714_model_freeze.json").read_text(encoding="utf-8"))
    pm, rm = model_doc["model"], ridge_doc["model"]
    pair_model = PairwiseRanker(tuple(pm["mean"]), tuple(pm["scale"]), tuple(pm["weights"]))
    ridge_model = RidgeValueModel(tuple(rm["mean"]), tuple(rm["scale"]), tuple(rm["weights"]),
                                  float(rm["intercept"]), float(rm["alpha"]))
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    started = time.perf_counter(); rows = []
    with ROWS.open("x", encoding="utf-8", newline="\n") as stream:
        for index, root in enumerate(cohort["roots"], 1):
            if time.perf_counter() - started > SPLIT_CAP:
                raise TimeoutError("M721 split exceeded 14,400-second cap")
            row = evaluate_root(root, lexicon, pair_model, ridge_model)
            stream.write(json.dumps(row, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n")
            stream.flush(); rows.append(row)
            print(f"M721 target root {index}/20 elapsed={time.perf_counter()-started:.1f}s", flush=True)
    payload = {"experiment": "M721", "status": "COMPLETE",
               "implementation_freeze_sha256": sha(FREEZE),
               "cohort_sha256": cohort["cohort_sha256"], "pairwise_model_sha256":
                   model_doc["model_sha256"], "ridge_model_sha256": ridge_doc["model_sha256"],
               "roots_complete": len(rows), "elapsed_seconds": time.perf_counter() - started,
               "roots": rows}
    payload["results_sha256"] = canonical_sha(payload)
    OUT.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": payload["status"], "roots": len(rows),
                      "elapsed_seconds": payload["elapsed_seconds"],
                      "results_sha256": payload["results_sha256"]}, indent=2))


if __name__ == "__main__":
    main()
