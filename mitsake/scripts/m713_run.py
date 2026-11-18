"""One-shot equal-budget M713 action-identification run for one frozen split."""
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
FREEZE = EXP / "M-713_implementation_freeze_retry2.json"
from m310_candidate_audit import (_board, _placements_key, _public_unseen, _rack,
                                  _rank_search_candidates)
from scrabble_engine.game import PublicView
from scrabble_engine.lexicon import get_cached_lexicon
from scrabble_engine.m713_sampling import choose_shared_continuation
from scrabble_engine.moves import generate_plays
from scrabble_engine.native_bridge import (native_diagnostic_depth2_trial_value,
                                           native_rank_search_candidates)

QUOTA = 20
CANDIDATES = 12
DISCOVERY_WORLDS = 64
PILOT_WORLDS = 8
HOLDOUT_WORLDS = 256
ROOT_CAP_SECONDS = 240.0
FRAME = {"development": (7130201, 7130450), "heldout": (7131001, 7131250)}


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def seed(label: str, row: dict) -> int:
    payload = f"M713:{label}:{row['source_seed']}:{row['turn_index']}".encode("ascii")
    return int.from_bytes(hashlib.sha256(payload).digest()[:8], "little")


def verify_freeze() -> dict:
    data = json.loads(FREEZE.read_text(encoding="utf-8"))
    body = dict(data)
    recorded = body.pop("freeze_sha256", None)
    if recorded != hashlib.sha256(json.dumps(body, sort_keys=True, separators=(",", ":")).encode()).hexdigest():
        raise RuntimeError("M713 implementation freeze checksum invalid")
    for item in data["frozen_files"]:
        path = ROOT / item["path"]
        if not path.is_file() or path.stat().st_size != item["bytes"] or sha(path) != item["sha256"]:
            raise RuntimeError(f"M713 frozen source changed: {item['path']}")
    return data


def root_context(row: dict, lexicon):
    board_rows = ["".join("." if cell is None else cell for cell in line) for line in row["board"]]
    board = _board(board_rows)
    rack = _rack("".join(row["rack"]))
    unseen = {str(k): int(v) for k, v in row["unseen"].items() if int(v)}
    actual_unseen = _public_unseen(board_rows, rack)
    if dict(actual_unseen) != unseen:
        raise ValueError("recorded unseen multiset disagrees with public board/rack")
    if sum(unseen.values()) != row["opponent_rack_size"] + row["bag_count"]:
        raise ValueError("public unseen count does not match opponent rack plus bag")
    player = int(row["player"])
    view = PublicView(board=board, rack=rack, unseen=unseen,
                      opponent_rack_size=int(row["opponent_rack_size"]),
                      bag_count=int(row["bag_count"]), scores=tuple(row["scores"]),
                      player=player, lexicon=lexicon, endgame_mode="wespa_double",
                      consecutive_zeros=int(row["consecutive_zeros"]))
    python_plays = generate_plays(board, rack, lexicon)
    rust = native_rank_search_candidates(view, candidates=CANDIDATES,
                                         candidate_pool="equity_score_union")[:CANDIDATES]
    python = _rank_search_candidates(python_plays, view, candidates=CANDIDATES,
                                     candidate_pool="equity_score_union")[:CANDIDATES]
    keys = [_placements_key(move) for move in rust]
    legal = {_placements_key(move) for move in python_plays}
    if keys != [_placements_key(move) for move in python]:
        raise ValueError("Rust/Python frozen candidate-order parity failed")
    if len(keys) != CANDIDATES or len(set(keys)) != CANDIDATES or any(key not in legal for key in keys):
        raise ValueError("frozen candidate pool is incomplete, duplicated, or illegal")
    tokens = [tile for tile, count in sorted(unseen.items()) for _ in range(count)]
    return view, rust, tokens


def draw(rng: random.Random, tokens: list[str], count: int) -> list[str]:
    return rng.sample(tokens, count)


def value(view, move, world, world_seed, deadline):
    if time.perf_counter() > deadline:
        raise TimeoutError("M713 root exceeded 240-second cap")
    result = float(native_diagnostic_depth2_trial_value(view, move, world, seed=world_seed))
    if not math.isfinite(result):
        raise ValueError("native evaluator returned nonfinite value")
    return result


def world(seed_value: int, tokens: list[str], count: int, index: int, arm: int | None = None):
    rng = random.Random(seed_value + index * 0x9E3779B1 + (0 if arm is None else (arm + 1) * 0x85EBCA77))
    return draw(rng, tokens, count)


def run_method(name, candidates, view, tokens, opponent_size, row, deadline):
    method_started = time.perf_counter()
    base = seed(name, row)
    returns = [[] for _ in candidates]
    world_digests = [[] for _ in candidates]
    evaluator_seeds = [[] for _ in candidates]
    branch = None
    cov_result = None
    for index in range(DISCOVERY_WORLDS):
        if name == "independent_uniform":
            shared = None
        else:
            shared = world(seed("paired_pilot_stream", row), tokens, opponent_size, index)
        if name == "covariance_gated" and index == PILOT_WORLDS:
            pilot = [[returns[action][i] for action in range(len(candidates))]
                     for i in range(PILOT_WORLDS)]
            cov_result = choose_shared_continuation(pilot)
            branch = "shared" if cov_result["use_shared_worlds"] else "independent"
        if name == "covariance_gated" and index >= PILOT_WORLDS and branch == "independent":
            shared = None
        for arm, move in enumerate(candidates):
            sampled = (world(base, tokens, opponent_size, index, arm)
                       if shared is None else shared)
            if name == "independent_uniform":
                eval_seed = base + index * len(candidates) + arm
            elif name == "covariance_gated" and branch == "independent" and index >= PILOT_WORLDS:
                eval_seed = base + index * len(candidates) + arm
            else:
                eval_seed = seed("paired_eval_stream", row) + index
            world_digests[arm].append(hashlib.sha256("".join(sampled).encode("ascii")).hexdigest())
            evaluator_seeds[arm].append(eval_seed)
            returns[arm].append(value(view, move, sampled, eval_seed, deadline))
    means = [statistics.fmean(values) for values in returns]
    choice = max(range(len(candidates)), key=lambda i: (means[i], -i))
    covariance = [[0.0] * len(candidates) for _ in candidates]
    for a in range(len(candidates)):
        mean_a = means[a]
        for b in range(len(candidates)):
            mean_b = means[b]
            covariance[a][b] = math.fsum((x - mean_a) * (y - mean_b)
                                          for x, y in zip(returns[a], returns[b], strict=True)) / (DISCOVERY_WORLDS - 1)
    difference_variance = [[covariance[a][a] + covariance[b][b] - 2.0 * covariance[a][b]
                            for b in range(len(candidates))] for a in range(len(candidates))]
    result = {"choice": choice, "means": means, "counts": [len(x) for x in returns],
              "evaluations": sum(map(len, returns)), "branch": branch,
              "pilot": cov_result, "world_digests": world_digests,
              "evaluator_seeds": evaluator_seeds,
              "elapsed_seconds": time.perf_counter() - method_started,
              "pairwise_return_covariance": covariance,
              "pairwise_difference_variance": difference_variance}
    return result


def analyze_root(row: dict, lexicon):
    started = time.perf_counter()
    deadline = started + ROOT_CAP_SECONDS
    view, candidates, tokens = root_context(row, lexicon)
    opponent_size = int(row["opponent_rack_size"])
    methods = {name: run_method(name, candidates, view, tokens, opponent_size, row, deadline)
               for name in ("independent_uniform", "paired_uniform", "covariance_gated")}
    holdout_values = [[] for _ in candidates]
    holdout_digests = []
    stream = seed("holdout_world_stream", row)
    for i in range(HOLDOUT_WORLDS):
        sampled = world(stream, tokens, opponent_size, i)
        holdout_digests.append(hashlib.sha256("".join(sampled).encode("ascii")).hexdigest())
        eval_seed = seed("holdout_eval_stream", row) + i
        for arm, move in enumerate(candidates):
            holdout_values[arm].append(value(view, move, sampled, eval_seed, deadline))
    holdout_means = [statistics.fmean(x) for x in holdout_values]
    oracle = max(range(len(candidates)), key=lambda i: (holdout_means[i], -i))
    for result in methods.values():
        result["holdout_regret"] = holdout_means[oracle] - holdout_means[result["choice"]]
        result["holdout_oracle_match"] = result["choice"] == oracle
    elapsed = time.perf_counter() - started
    if elapsed > ROOT_CAP_SECONDS:
        raise TimeoutError("M713 root exceeded 240-second cap")
    return {"source_seed": int(row["source_seed"]), "turn_index": int(row["turn_index"]),
            "bag_count": int(row["bag_count"]), "candidate_keys": [
                [list(p) for p in _placements_key(move)] for move in candidates],
            "methods": methods, "holdout_worlds": HOLDOUT_WORLDS,
            "holdout_candidate_means": holdout_means, "holdout_oracle_index": oracle,
            "holdout_world_digests": holdout_digests, "elapsed_seconds": elapsed}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--stage", choices=("development", "heldout"), required=True)
    stage = parser.parse_args().stage
    verify_freeze()
    cohort_path = EXP / f"M-713_{stage}_cohort.json"
    out = EXP / f"M-713_{stage}_results.json"
    if out.exists():
        raise FileExistsError(f"M713 {stage} results already exist")
    cohort = json.loads(cohort_path.read_text(encoding="utf-8"))
    if cohort.get("status") != "COHORT_FROZEN" or cohort.get("root_count") != QUOTA:
        raise RuntimeError(f"M713 {stage} cohort is incomplete")
    if stage == "heldout" and not (EXP / "M-713_development_analysis_freeze.json").is_file():
        raise RuntimeError("M713 heldout evaluation requires frozen development analysis")
    lexicon = get_cached_lexicon(str(ROOT / "mitsake" / "lexicons" / "nwl23.txt"))
    started = time.perf_counter()
    rows = []
    for index, item in enumerate(cohort["roots"], 1):
        if time.perf_counter() - started > 14_400:
            raise TimeoutError("M713 split exceeded 14,400-second cap")
        row = analyze_root(item, lexicon)
        if any(m["evaluations"] != 768 or m["counts"] != [64] * CANDIDATES
               for m in row["methods"].values()):
            raise ValueError("M713 discovery method violated equal 64-world/action budget")
        rows.append(row)
        print(f"M713 {stage}: root {index}/{QUOTA} complete; "
              f"elapsed={time.perf_counter()-started:.1f}s", flush=True)
    payload = {"experiment": "M713", "status": "COMPLETE", "stage": stage,
               "implementation_freeze_sha256": sha(FREEZE),
               "cohort_sha256": cohort["cohort_sha256"],
               "roots_complete": len(rows), "discovery_worlds_per_action": 64,
               "holdout_worlds_per_action": 256, "elapsed_seconds": time.perf_counter()-started,
               "stream_contract": "SHA256-labeled disjoint discovery/holdout streams; paired arms share sampled worlds and transition seeds",
               "roots": rows}
    payload["results_sha256"] = hashlib.sha256(
        json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    tmp = out.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(payload, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    tmp.replace(out)
    print(json.dumps({"status": payload["status"], "stage": stage,
                      "roots_complete": len(rows), "elapsed_seconds": payload["elapsed_seconds"],
                      "results_sha256": payload["results_sha256"]}, indent=2))


if __name__ == "__main__":
    main()
