"""M-977 only: one-binary, paired whole-decision runtime diagnostic."""

from __future__ import annotations

import argparse
import hashlib
import importlib
import json
import math
import os
import platform
import random
import statistics
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PKG = ROOT / "mitsake"
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
POSITIONS = EXP / "M-957" / "positions.jsonl"
META = EXP / "M-957" / "positions.meta.json"
LEX = PKG / "lexicons" / "nwl23.txt"
PREREG = EXP / "M-977_native_draw_order_decision_profile_preregistration.md"
FREEZE = EXP / "M-977_source_freeze.json"
RESULT = EXP / "M-977_native_draw_order_profile.json"
POSITION_SHA = "12919df313839bb4f546f69e171b3db8100e8e080bd8042e8fc3332ff05bbd68"
LEX_SHA = "fe303b9bee29cfe56415913e8c16bdc7c457631297bb1b74d242b16461dd540b"
os.environ["SCRABBLE_ENGINE"] = "rust"
sys.path.insert(0, str(PKG))


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def sources() -> list[Path]:
    crate = PKG / "scrabble_native"
    paths = [*crate.glob("src/**/*.rs"), crate / "Cargo.toml", crate / "Cargo.lock",
             PKG / "pyproject.toml", Path(__file__), PREREG, POSITIONS, META, LEX,
             PKG / "scripts" / "m950_common_world_stability.py"]
    paths.extend((PKG / "scrabble_engine").glob("**/*.py"))
    paths.extend((ROOT / ".cargo").glob("**/*") if (ROOT / ".cargo").exists() else [])
    paths.extend(crate.glob("build.rs"))
    return sorted(p for p in set(paths) if p.is_file())


def snapshot() -> dict[str, str]:
    return {str(p.relative_to(ROOT)).replace("\\", "/"): sha(p) for p in sources()}


def input_check() -> None:
    if sha(POSITIONS) != POSITION_SHA or sha(LEX) != LEX_SHA:
        raise RuntimeError("position or lexicon hash mismatch")
    meta = json.loads(META.read_text(encoding="utf-8"))
    if (meta["positions_sha256"], meta["lexicon_sha256"], meta["position_count"]) != (
        POSITION_SHA, LEX_SHA, 20
    ):
        raise RuntimeError("position metadata mismatch")
    if sum(bool(line.strip()) for line in POSITIONS.open(encoding="utf-8")) != 20:
        raise RuntimeError("position count mismatch")


def binary_path() -> Path:
    native = importlib.import_module("scrabble_native.scrabble_native")
    path = Path(native.__file__).resolve()
    if path.suffix.lower() != ".pyd" or PKG / ".venv" not in path.parents:
        raise RuntimeError(f"untrusted native extension location: {path}")
    return path


def verify(freeze: dict, *, binary: bool = True) -> None:
    input_check()
    if snapshot() != freeze["sources"]:
        raise RuntimeError("frozen source/input/lexicon changed")
    if freeze["python"] != sys.version or freeze["platform"] != platform.platform():
        raise RuntimeError("runtime changed")
    if freeze["build_env"] != {
        key: value for key, value in os.environ.items()
        if key.startswith(("CARGO", "RUST", "PYO3", "MATURIN", "PYTHON"))
    }:
        raise RuntimeError("frozen build/runtime environment changed")
    if binary and (str(binary_path()) != freeze["binary_path"]
                   or sha(binary_path()) != freeze["binary_sha256"]):
        raise RuntimeError("frozen native binary changed")


def freeze_source() -> None:
    if FREEZE.exists() or RESULT.exists():
        raise FileExistsError("M-977 freeze/result exists")
    input_check()
    freeze = {
        "sources": snapshot(), "python": sys.version, "platform": platform.platform(),
        "rustc": subprocess.check_output(["rustc", "--version"], text=True).strip(),
        "cargo": subprocess.check_output(["cargo", "--version"], text=True).strip(),
        "build_env": {key: value for key, value in os.environ.items()
                      if key.startswith(("CARGO", "RUST", "PYO3", "MATURIN", "PYTHON"))},
        "binary_path": None, "binary_sha256": None,
    }
    FREEZE.write_text(json.dumps(freeze, indent=2) + "\n", encoding="utf-8")
    print("SOURCE_FREEZE", len(freeze["sources"]), sha(FREEZE), flush=True)


def pin_binary() -> None:
    freeze = json.loads(FREEZE.read_text(encoding="utf-8"))
    if freeze["binary_sha256"] is not None or RESULT.exists():
        raise RuntimeError("binary already pinned or result exists")
    verify(freeze, binary=False)
    if (freeze["rustc"] != subprocess.check_output(["rustc", "--version"], text=True).strip()
            or freeze["cargo"] != subprocess.check_output(["cargo", "--version"], text=True).strip()):
        raise RuntimeError("compiler changed")
    path = binary_path()
    freeze["binary_path"], freeze["binary_sha256"] = str(path), sha(path)
    FREEZE.write_text(json.dumps(freeze, indent=2) + "\n", encoding="utf-8")
    print("BINARY_FREEZE", freeze["binary_sha256"], flush=True)


def run() -> None:
    if RESULT.exists():
        raise FileExistsError(RESULT)
    freeze = json.loads(FREEZE.read_text(encoding="utf-8"))
    verify(freeze)
    if freeze["binary_sha256"] is None:
        raise RuntimeError("binary not pinned")
    import scrabble_native
    from scripts.m950_common_world_stability import restore
    from scrabble_engine.agents import SearchAgent
    from scrabble_engine.lexicon import get_cached_lexicon
    from scrabble_engine.native_bridge import _ensure_trie
    from scrabble_engine.moves import notation

    switch = getattr(scrabble_native, "_diagnostic_m977_repeated_serial_shuffle", None)
    if switch is None:
        raise RuntimeError("M-977 private diagnostic control absent")
    lex = get_cached_lexicon(str(LEX))
    _ensure_trie(lex)
    rows = [json.loads(line) for line in POSITIONS.read_text(encoding="utf-8").splitlines()]
    if len(rows) != 20:
        raise RuntimeError("position count changed")
    views = [restore(row, lex) for row in rows]
    verify(freeze)
    result = {
        "id": "M-977", "status": "RUNNING",
        "command": r"cd C:\GitHub\scrabble\mitsake; .\.venv\Scripts\python.exe scripts\m977_native_draw_order_profile.py --run",
        "freeze_sha256": sha(FREEZE), "source_sha256": freeze["sources"],
        "binary_sha256": freeze["binary_sha256"], "pairs": [],
    }
    try:
        for i, view in enumerate(views):
            for repeat in range(3):
                order = ("control", "treatment") if repeat % 2 == 0 else ("treatment", "control")
                pair = {"position_index": i, "repeat": repeat, "order": order}
                for arm in order:
                    verify(freeze)
                    switch(arm == "control")
                    try:
                        agent = SearchAgent(
                            seed=977000 + i * 10 + repeat, candidates=12, trials=8,
                            rollout_depth=2, candidate_pool="equity_score_union",
                            rollout_depth_ms_cap=120000.0, exact_endgame=False,
                            depth2_inner_eval="score", depth2_transition="legacy",
                            depth2_objective="spread", search_depth2_allocator="uniform",
                            pair_trial_samples=False, search_parallel_rollouts=False,
                            isolated_trial_sampling=True,
                        )
                        start = time.perf_counter_ns()
                        move = agent.choose(view)
                        wall = time.perf_counter_ns() - start
                    finally:
                        switch(False)
                    stats = agent.last_stats
                    if stats is None or wall <= 0 or stats.depth2_cap_hit or (
                        stats.depth2_trials_full != 96
                        or stats.depth2_trials_fallback_depth1 != 0
                        or stats.simulations != 96
                        or len(stats.depth2_candidate_visits) != 12
                        or stats.depth2_candidate_visits != [8] * 12
                    ):
                        raise RuntimeError(f"incomplete/capped decision position={i} repeat={repeat} arm={arm}")
                    pair[arm] = {
                        "wall_ns": wall, "full_trials": stats.depth2_trials_full,
                        "candidate_visits": stats.depth2_candidate_visits,
                        "root_ids": stats.depth2_candidate_root_ids,
                        "action": notation(view.board, move),
                    }
                    verify(freeze)
                if pair["control"]["root_ids"] != pair["treatment"]["root_ids"]:
                    raise RuntimeError(f"candidate roots mismatch position={i} repeat={repeat}")
                result["pairs"].append(pair)
            print(f"position {i + 1}/20 complete", flush=True)
        verify(freeze)
        logs = [
            statistics.median(
                math.log(p["treatment"]["wall_ns"] / p["control"]["wall_ns"])
                for p in result["pairs"] if p["position_index"] == i
            ) for i in range(20)
        ]
        rng = random.Random(977)
        boots = sorted(math.exp(statistics.mean(logs[rng.randrange(20)] for _ in range(20)))
                       for _ in range(10_000))
        ratio = math.exp(statistics.mean(logs))
        result["summary"] = {
            "n_positions": 20, "n_pairs": 60,
            "position_ratios": [math.exp(v) for v in logs],
            "geometric_wall_ratio": ratio,
            "position_bootstrap_ci95": [boots[249], boots[9749]],
            "total_wall_ns_by_arm": {
                arm: sum(p[arm]["wall_ns"] for p in result["pairs"])
                for arm in ("control", "treatment")
            },
            "action_agreement_pairs": sum(p["control"]["action"] == p["treatment"]["action"]
                                          for p in result["pairs"]),
            "verdict": ("EVALUATE_MORE" if ratio <= 0.95 and boots[9749] < 1
                        else "NO_SUPPORT_FOR_MEANINGFUL_DECISION_TIME_GAIN"),
        }
        result["status"] = "COMPLETE"
    except Exception as exc:
        result["status"] = "INTEGRITY_STOP"
        result["error"] = repr(exc)
        raise
    finally:
        switch(False)
        RESULT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result["summary"], indent=2), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    modes = parser.add_mutually_exclusive_group(required=True)
    for mode in ("freeze-source", "pin-binary", "run"):
        modes.add_argument("--" + mode, action="store_true")
    args = parser.parse_args()
    if args.freeze_source:
        freeze_source()
    elif args.pin_binary:
        pin_binary()
    else:
        run()
