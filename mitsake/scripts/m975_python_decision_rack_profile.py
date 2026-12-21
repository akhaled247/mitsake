"""M-975: paired whole-decision Python search profile on frozen public positions."""

from __future__ import annotations

import hashlib
import json
import math
import os
import platform
import random
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PACKAGE = ROOT / "mitsake"
sys.path.insert(0, str(PACKAGE))
os.environ["SCRABBLE_ENGINE"] = "python"

from scripts.m950_common_world_stability import restore
from scrabble_engine.agents import SearchAgent
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import notation
from scrabble_engine.native_bridge import _ensure_trie
from scrabble_engine import search_sampling
from scrabble_engine.tiles import Tile

EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
POSITIONS = EXP / "M-950" / "public_positions.jsonl"
OUTPUT = EXP / "M-975_python_decision_rack_profile.json"
PREREG = EXP / "M-975_python_decision_rack_sampling_preregistration.md"
EXPECTED_POSITIONS = "3d46d7ce01c4a7060fffcfbf90694d87dc65b170b53777d7efe187f0fe4bf191"
EXPECTED_LEXICON = "5254d44586c3af6a8530427b14ef0251af5aa47906ce32a45e4c229261b1456b"
PARTIAL_DRAW = search_sampling.sample_opponent_rack


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def full_shuffle(unseen: dict[str, int], size: int, rng: random.Random) -> list[Tile]:
    """Exact pre-M-974 draw path; isolated in this runner, never installed on disk."""
    pool: list[str] = []
    for letter, count in sorted(unseen.items()):
        pool.extend([letter] * count)
    if size > len(pool):
        raise ValueError(f"cannot sample {size} tiles from pool of {len(pool)}")
    if size < 0:
        raise ValueError(size)
    rng.shuffle(pool)
    tiles: list[Tile] = []
    for letter in pool[:size]:
        if letter == "?":
            tiles.append(Tile("?", True))
        else:
            tiles.append(Tile(letter, False))
    return tiles


def confidence_interval(position_log_ratios: list[float]) -> tuple[float, float]:
    rng = random.Random(975)
    n = len(position_log_ratios)
    draws = sorted(
        math.exp(statistics.mean(position_log_ratios[rng.randrange(n)] for _ in range(n)))
        for _ in range(10_000)
    )
    return draws[249], draws[9749]


def run_arm(view, position_index: int, repeat: int, arm: str) -> dict:
    draw = full_shuffle if arm == "control" else PARTIAL_DRAW
    if search_sampling.sample_opponent_rack is not PARTIAL_DRAW:
        raise RuntimeError("sampling function was modified before arm")
    search_sampling.sample_opponent_rack = draw
    try:
        agent = SearchAgent(
            seed=975000 + position_index * 10 + repeat,
            candidates=12,
            trials=8,
            rollout_depth=2,
            rollout_depth_ms_cap=120000.0,
            exact_endgame=False,
            candidate_pool="equity",
            depth2_inner_eval="score",
            depth2_objective="spread",
            depth2_transition="legacy",
            search_depth2_allocator="uniform",
            isolated_trial_sampling=True,
            pair_trial_samples=False,
            decision_trace=True,
        )
        started = time.perf_counter_ns()
        move = agent.choose(view)
        wall_ns = time.perf_counter_ns() - started
        stats = agent.last_stats
        diag = agent.last_decision_diagnostics
    finally:
        search_sampling.sample_opponent_rack = PARTIAL_DRAW

    if stats is None or diag is None or diag.get("schema") != "depth2-root-decision-v1":
        raise RuntimeError("Python depth-2 decision trace absent")
    candidates = diag["candidates"]
    selected = candidates[diag["selected_index"]]
    chosen_notation = notation(view.board, move)
    if (
        len(candidates) != 12
        or any(c["planned_trials"] != 8 or c["observed_trials"] != 8
               or c["completed_depth2_trials"] != 8 or c["fallback_depth1_trials"] != 0
               for c in candidates)
        or stats.simulations != 96
        or stats.sample_draws != 96
        or stats.depth2_trials_full != 96
        or stats.depth2_trials_fallback_depth1 != 0
        or stats.depth2_cap_hit
        or diag["cap_hit"]
        or chosen_notation != selected["notation"]
        or chosen_notation != diag["selected_notation"]
        or int(move.score) != selected["score"]
        or wall_ns <= 0
        or not math.isfinite(stats.sampling_seconds)
    ):
        raise RuntimeError(f"invalid decision work/action: position={position_index} repeat={repeat} arm={arm}")
    return {
        "arm": arm,
        "seed": 975000 + position_index * 10 + repeat,
        "wall_ns": wall_ns,
        "sampling_seconds": stats.sampling_seconds,
        "simulations": stats.simulations,
        "sample_draws": stats.sample_draws,
        "full_trials": stats.depth2_trials_full,
        "fallback_trials": stats.depth2_trials_fallback_depth1,
        "cap_hit": bool(stats.depth2_cap_hit),
        "candidate_ids": [c["stable_id"] for c in candidates],
        "candidate_visits": [c["observed_trials"] for c in candidates],
        "chosen_notation": chosen_notation,
        "chosen_score": int(move.score),
        "selected_sampled_mean_utility": selected["mean_utility"],
    }


def summarize(pairs: list[dict]) -> dict:
    positions = []
    for index in range(12):
        rows = [p for p in pairs if p["position_index"] == index]
        if len(rows) != 3:
            raise RuntimeError(f"missing repeats for position {index}")
        positions.append({
            "position_index": index,
            "median_log_wall_ratio": statistics.median(
                math.log(p["treatment"]["wall_ns"] / p["control"]["wall_ns"])
                for p in rows
            ),
        })
    logs = [p["median_log_wall_ratio"] for p in positions]
    action_agreement = sum(
        p["control"]["chosen_notation"] == p["treatment"]["chosen_notation"] for p in pairs
    )
    score_deltas = [p["treatment"]["chosen_score"] - p["control"]["chosen_score"] for p in pairs]
    ratio = math.exp(statistics.mean(logs))
    ci = confidence_interval(logs)
    return {
        "position_medians": positions,
        "geometric_wall_ratio": ratio,
        "position_bootstrap_ci95": list(ci),
        "exact_action_agreement": action_agreement,
        "pair_count": len(pairs),
        "score_delta_treatment_minus_control": score_deltas,
        "score_delta_mean": statistics.mean(score_deltas),
        "score_delta_sign_counts": {
            "positive": sum(v > 0 for v in score_deltas),
            "zero": sum(v == 0 for v in score_deltas),
            "negative": sum(v < 0 for v in score_deltas),
        },
        "sample_time_fraction_by_arm": {
            arm: sum(p[arm]["sampling_seconds"] for p in pairs)
            / sum(p[arm]["wall_ns"] / 1e9 for p in pairs)
            for arm in ("control", "treatment")
        },
        "verdict": (
            "EVALUATE_MORE"
            if ratio <= 0.95 and ci[1] < 1 and action_agreement >= 27
            else "ABANDON_WHOLE_DECISION_CASE"
        ),
    }


def main() -> None:
    if OUTPUT.exists():
        raise FileExistsError(OUTPUT)
    lexicon_path = default_lexicon_path()
    position_hash, lexicon_hash = sha(POSITIONS), sha(lexicon_path)
    if position_hash != EXPECTED_POSITIONS or lexicon_hash != EXPECTED_LEXICON:
        raise RuntimeError(
            f"frozen hash mismatch: positions={position_hash} lexicon={lexicon_hash} "
            f"lexicon_path={lexicon_path}"
        )
    meta = json.loads(POSITIONS.with_suffix(".meta.json").read_text(encoding="utf-8"))
    if meta["positions_sha256"] != EXPECTED_POSITIONS or meta["lexicon_sha256"] != EXPECTED_LEXICON:
        raise RuntimeError("position metadata mismatch")
    rows = [json.loads(line) for line in POSITIONS.read_text(encoding="utf-8").splitlines()]
    if len(rows) != 20:
        raise RuntimeError("frozen position count mismatch")
    lex = get_cached_lexicon(str(lexicon_path))
    _ensure_trie(lex)
    views = [restore(row, lex) for row in rows[:12]]
    provenance = {
        "id": "M-975",
        "command": r"cd C:\GitHub\scrabble\mitsake; .\.venv\Scripts\python.exe scripts\m975_python_decision_rack_profile.py",
        "python": sys.version,
        "platform": platform.platform(),
        "processor": platform.processor(),
        "logical_cpus": os.cpu_count(),
        "backend": os.environ["SCRABBLE_ENGINE"],
        "positions_sha256": sha(POSITIONS),
        "lexicon_path": str(lexicon_path),
        "lexicon_sha256": sha(lexicon_path),
        "lexicon_words": len(lex),
        "prereg_sha256": sha(PREREG),
        "runner_sha256": sha(Path(__file__)),
        "sampling_source_sha256": sha(PACKAGE / "scrabble_engine" / "search_sampling.py"),
        "agents_source_sha256": sha(PACKAGE / "scrabble_engine" / "agents.py"),
        "native_extension": {
            str(p): sha(p) for p in (PACKAGE / ".venv" / "Lib" / "site-packages").glob("scrabble_native*.pyd")
        },
        "pair_order": "control,treatment / treatment,control / control,treatment",
        "pairs": [],
    }
    try:
        for index, view in enumerate(views):
            for repeat in range(3):
                order = ("control", "treatment") if repeat % 2 == 0 else ("treatment", "control")
                arms = {arm: run_arm(view, index, repeat, arm) for arm in order}
                if arms["control"]["candidate_ids"] != arms["treatment"]["candidate_ids"]:
                    raise RuntimeError(f"candidate roots mismatch: position={index} repeat={repeat}")
                provenance["pairs"].append({"position_index": index, "repeat": repeat, "order": order, **arms})
            print(f"position {index + 1}/12 complete", flush=True)
        provenance["summary"] = summarize(provenance["pairs"])
        provenance["status"] = "COMPLETE"
    except Exception as exc:
        provenance["status"] = "INTEGRITY_STOP"
        provenance["error"] = repr(exc)
        OUTPUT.write_text(json.dumps(provenance, indent=2) + "\n", encoding="utf-8")
        raise
    OUTPUT.write_text(json.dumps(provenance, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(provenance["summary"], indent=2))


if __name__ == "__main__":
    main()
