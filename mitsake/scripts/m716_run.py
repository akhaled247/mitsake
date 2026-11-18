"""One-shot M716 value comparison on fresh Random-vs-Greedy target roots."""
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
sys.path.insert(0, str(ROOT / "mitsake")); sys.path.insert(0, str(ROOT / "mitsake" / "scripts"))
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
FREEZE = EXP / "M-716_implementation_freeze.json"
COHORT = EXP / "M-716_target_cohort.json"
MODEL_FREEZE = EXP / "M-716_contextual_model_freeze.json"
OUT = EXP / "M-716_target_results.json"
ROWS = EXP / "M-716_target_rows.jsonl"
N_ACTIONS, N_WORLDS = 12, 128
ROOT_CAP, SPLIT_CAP = 180.0, 14_400.0

from m310_candidate_audit import _board, _placements_key, _public_unseen, _rack, _rank_search_candidates
from scrabble_engine.game import PublicView
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.m714_value_distillation import RidgeValueModel, action_features
from scrabble_engine.m716_contextual_value import ContextualRidgeModel, contextual_features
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
        raise RuntimeError("M716 source freeze invalid")
    correction_path = EXP / "M-716_pre_result_runner_correction.json"
    correction = json.loads(correction_path.read_text(encoding="utf-8")) if correction_path.is_file() else None
    correction_hash = None
    if correction is not None:
        corr_body = dict(correction); correction_hash = corr_body.pop("correction_sha256", None)
        if correction_hash != canonical_sha(corr_body) or correction["parent_freeze_sha256"] != claimed:
            raise RuntimeError("M716 pre-result runner correction record invalid")
        if correction["status"] != "PRE_RESULT_SCHEMA_REPAIR" or correction["metrics_or_labels_examined"]:
            raise RuntimeError("M716 runner correction is mistimed or outcome-accessed")
    for item in doc["frozen_files"]:
        path = Path(item["path"]) if Path(item["path"]).is_absolute() else ROOT / item["path"]
        actual = sha(path) if path.is_file() else None
        if path.is_file() and path.stat().st_size == item["bytes"] and actual == item["sha256"]:
            continue
        if (item["path"] == "mitsake/scripts/m716_run.py" and correction is not None
                and actual == correction["corrected_runner_sha256"]
                and item["sha256"] == correction["original_runner_sha256"]
                and correction["target_cohort_sha256"] == json.loads(COHORT.read_text(encoding="utf-8"))["cohort_sha256"]):
            continue
        else:
            raise RuntimeError(f"M716 frozen input changed: {item['path']}")
    doc["runner_correction_sha256"] = correction_hash
    return doc


def world_seed(label: str, row: dict) -> int:
    raw = f"M716:{label}:{row['source_seed']}:{row['turn_index']}".encode("ascii")
    return int.from_bytes(hashlib.sha256(raw).digest()[:8], "little")


def scenario(base: int, tokens: list[str], rack_size: int, index: int) -> list[str]:
    return random.Random(base + index * 0x9E3779B1).sample(tokens, rack_size)


def build_root(row: dict, lexicon):
    required = ("source_seed", "turn_index", "generator_profile", "player", "scores",
                "consecutive_zeros", "board", "rack", "unseen", "opponent_rack_size", "bag_count")
    missing = [key for key in required if key not in row]
    if missing:
        raise ValueError(f"M716 frozen root misses required fields: {missing}")
    board_rows = ["".join("." if cell is None else cell for cell in line) for line in row["board"]]
    board, rack = _board(board_rows), _rack("".join(row["rack"]))
    unseen = {str(k): int(v) for k, v in row["unseen"].items() if int(v)}
    if dict(_public_unseen(board_rows, rack)) != unseen:
        raise ValueError("M716 unseen multiset differs from public root")
    if sum(unseen.values()) != int(row["opponent_rack_size"]) + int(row["bag_count"]):
        raise ValueError("M716 public tile-conservation failure")
    view = PublicView(board=board, rack=rack, unseen=unseen,
                      opponent_rack_size=int(row["opponent_rack_size"]), bag_count=int(row["bag_count"]),
                      scores=tuple(map(int, row["scores"])), player=int(row["player"]),
                      lexicon=lexicon, endgame_mode="wespa_double",
                      consecutive_zeros=int(row["consecutive_zeros"]))
    all_plays = generate_plays(board, rack, lexicon)
    py = _rank_search_candidates(all_plays, view, candidates=N_ACTIONS,
                                 candidate_pool="equity_score_union")[:N_ACTIONS]
    native = native_rank_search_candidates(view, candidates=N_ACTIONS,
                                           candidate_pool="equity_score_union")[:N_ACTIONS]
    keys = [_placements_key(move) for move in native]
    if len(keys) != N_ACTIONS or len(set(keys)) != N_ACTIONS or keys != [_placements_key(m) for m in py]:
        raise ValueError("M716 Python/Rust top-12 parity/uniqueness failed")
    legal = {_placements_key(move) for move in all_plays}
    if any(key not in legal for key in keys):
        raise ValueError("M716 candidate support includes illegal action")
    base_features = [action_features(view, move, len(all_plays)) for move in native]
    expanded = [contextual_features(row) for row in base_features]
    if any(len(row) != 41 or not all(math.isfinite(float(v)) for v in row) for row in expanded):
        raise ValueError("M716 contextual feature schema/value failure")
    unseen_tokens = [token for token, count in sorted(unseen.items()) for _ in range(count)]
    return view, native, base_features, expanded, unseen_tokens


def evaluate_root(row: dict, lexicon, contextual: ContextualRidgeModel, additive: RidgeValueModel):
    started = time.perf_counter(); deadline = started + ROOT_CAP
    # Assemble all provenance fields before expensive native evaluation so schema
    # errors fail before any reference values are consumed.
    output = {"source_seed": int(row["source_seed"]), "turn_index": int(row["turn_index"]),
              "player": int(row["player"]), "generator_profile": str(row["generator_profile"]),
              "candidate_count": N_ACTIONS}
    view, actions, base, expanded, tokens = build_root(row, lexicon)
    before = view.board.fingerprint()
    inference_start = time.perf_counter()
    context_prediction = [contextual.predict(x) for x in expanded]
    additive_prediction = [additive.predict(x) for x in base]
    inference_ms = (time.perf_counter() - inference_start) * 1000.0
    context_choice = max(range(N_ACTIONS), key=lambda i: (context_prediction[i], -i))
    additive_choice = max(range(N_ACTIONS), key=lambda i: (additive_prediction[i], -i))
    equity_choice = max(range(N_ACTIONS), key=lambda i: (base[i][0], -i))
    values = [[] for _ in actions]
    wbase, ebase = world_seed("reference_world", row), world_seed("reference_eval", row)
    world_ids, evaluator_ids, digests = [], [], []
    for wi in range(N_WORLDS):
        if time.perf_counter() > deadline:
            raise TimeoutError("M716 root exceeded 180-second cap")
        hand = scenario(wbase, tokens, view.opponent_rack_size, wi)
        ev_seed = ebase + wi
        world_ids.append(wbase + wi * 0x9E3779B1); evaluator_ids.append(ev_seed)
        digests.append(hashlib.sha256("".join(hand).encode("ascii")).hexdigest())
        for ai, move in enumerate(actions):
            val = float(native_diagnostic_depth2_trial_value(view, move, hand, seed=ev_seed))
            if not math.isfinite(val):
                raise ValueError("M716 reference returned nonfinite value")
            values[ai].append(val)
    means = [statistics.fmean(row_values) for row_values in values]
    oracle = max(range(N_ACTIONS), key=lambda i: (means[i], -i))
    if view.board.fingerprint() != before:
        raise ValueError("M716 native reference mutated root board")
    output.update({
        "candidate_keys": [[list(p) for p in _placements_key(move)] for move in actions],
        "context_prediction": context_prediction, "additive_prediction": additive_prediction,
        "context_choice": context_choice, "additive_choice": additive_choice,
        "equity_choice": equity_choice, "oracle_choice": oracle,
        "reference_candidate_means": means,
        "context_regret": means[oracle] - means[context_choice],
        "additive_regret": means[oracle] - means[additive_choice],
        "equity_regret": means[oracle] - means[equity_choice],
        "evaluations": sum(map(len, values)), "per_action_counts": [len(v) for v in values],
        "world_ids": world_ids, "evaluator_ids": evaluator_ids, "world_digests": digests,
        "inference_ms": inference_ms, "elapsed_seconds": time.perf_counter()-started,
    })
    return output


def main() -> None:
    if OUT.exists() or ROWS.exists():
        raise FileExistsError("refusing to overwrite M716 target scoring artifacts")
    freeze = verify_freeze()
    cohort = json.loads(COHORT.read_text(encoding="utf-8")); cb = dict(cohort)
    ch = cb.pop("cohort_sha256", None)
    if cohort.get("status") != "COHORT_FROZEN" or cohort.get("root_count") != 20 or ch != canonical_sha(cb):
        raise RuntimeError("M716 target cohort status/size/checksum invalid")
    if cohort.get("implementation_freeze_sha256") != sha(FREEZE):
        raise RuntimeError("M716 target cohort/freeze linkage mismatch")
    model_doc = json.loads(MODEL_FREEZE.read_text(encoding="utf-8")); mb = dict(model_doc)
    model_hash = mb.pop("model_sha256", None)
    if model_hash != canonical_sha(mb) or model_hash != freeze["m716_model_embedded_sha256"]:
        raise RuntimeError("M716 contextual model freeze invalid")
    if model_doc.get("heldout_accessed") is not False:
        raise RuntimeError("M716 interaction model not frozen blind to target cohort")
    cm = model_doc["model"]
    contextual = ContextualRidgeModel(tuple(cm["mean"]), tuple(cm["scale"]), tuple(cm["weights"]),
                                      float(cm["intercept"]), float(cm["alpha"]))
    am_doc = json.loads((EXP / "M-714_model_freeze.json").read_text(encoding="utf-8")); am = am_doc["model"]
    additive = RidgeValueModel(tuple(am["mean"]), tuple(am["scale"]), tuple(am["weights"]),
                               float(am["intercept"]), float(am["alpha"]))
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    started = time.perf_counter(); rows = []
    with ROWS.open("x", encoding="utf-8", newline="\n") as stream:
        for index, root in enumerate(cohort["roots"], 1):
            if time.perf_counter() - started > SPLIT_CAP:
                raise TimeoutError("M716 target split exceeded 14,400-second cap")
            scored = evaluate_root(root, lexicon, contextual, additive)
            line = json.dumps(scored, sort_keys=True, separators=(",", ":"))
            stream.write(line + "\n"); stream.flush()
            rows.append(scored)
            print(f"M716 target: root {index}/{len(cohort['roots'])}; elapsed={time.perf_counter()-started:.1f}s", flush=True)
    payload = {"experiment": "M716", "stage": "target", "status": "COMPLETE",
               "implementation_freeze_sha256": sha(FREEZE), "cohort_sha256": ch,
               "contextual_model_sha256": model_hash,
               "runner_correction_sha256": freeze.get("runner_correction_sha256"),
               "m714_additive_model_sha256": sha(EXP / "M-714_model_freeze.json"),
               "roots_complete": len(rows), "elapsed_seconds": time.perf_counter()-started,
               "root_rows_sha256": sha(ROWS), "roots": rows}
    payload["results_sha256"] = canonical_sha(payload)
    tmp = OUT.with_suffix(".json.tmp"); tmp.write_text(json.dumps(payload, indent=2)+"\n", encoding="utf-8"); tmp.replace(OUT)
    print(json.dumps({"status": payload["status"], "roots": len(rows),
                      "elapsed_seconds": payload["elapsed_seconds"],
                      "results_sha256": payload["results_sha256"]}, indent=2))


if __name__ == "__main__":
    main()
