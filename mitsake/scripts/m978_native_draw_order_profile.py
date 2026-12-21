"""M-978 one-binary, outcome-blind development workload profile."""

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
PREREG = EXP / "M-978_native_draw_order_decision_profile_preregistration.md"
OLD_FREEZE = EXP / "M-977_source_freeze.json"
FREEZE = EXP / "M-978_source_freeze.json"
RESULT = EXP / "M-978_native_draw_order_profile.json"
EXPECTED_BINARY = "0bff3ce7b4a37893170e0bbb69c02f4c6c56f749ae71c5e4545ba7e3f4c21331"
POSITION_SHA = "12919df313839bb4f546f69e171b3db8100e8e080bd8042e8fc3332ff05bbd68"
META_SHA = "d5dcd3f085d00a71b1467347439494a4c3a4526236bc6a425b9c702dda40b8e9"
LEX_SHA = "fe303b9bee29cfe56415913e8c16bdc7c457631297bb1b74d242b16461dd540b"
OLD_ONLY = {
    "mitsake/scripts/m977_native_draw_order_profile.py",
    "ai-vault-scrabble/AI_Vault/experiments/M-977_native_draw_order_decision_profile_preregistration.md",
}
os.environ["SCRABBLE_ENGINE"] = "rust"
sys.path.insert(0, str(PKG))


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def env() -> dict[str, str]:
    return {k: v for k, v in os.environ.items()
            if k.startswith(("CARGO", "RUST", "PYO3", "MATURIN", "PYTHON"))}


def source_snapshot() -> dict[str, str]:
    old = json.loads(OLD_FREEZE.read_text(encoding="utf-8"))
    if old["binary_sha256"] != EXPECTED_BINARY or OLD_ONLY - old["sources"].keys():
        raise RuntimeError("M-977 binary or source manifest mismatch")
    current = {
        rel: sha(ROOT / rel) for rel in old["sources"] if rel not in OLD_ONLY
    }
    changed = {rel: (old["sources"][rel], digest) for rel, digest in current.items()
               if old["sources"][rel] != digest}
    if changed:
        raise RuntimeError(f"M-977 compilation/runtime source mismatch: {changed}")
    # Also reject new native/Python compilation inputs not covered by the old manifest.
    crate = PKG / "scrabble_native"
    actual = {p.relative_to(ROOT).as_posix() for p in crate.glob("src/**/*.rs")}
    actual |= {p.relative_to(ROOT).as_posix()
               for p in (PKG / "scrabble_engine").glob("**/*.py")}
    expected = {p for p in old["sources"] if p.startswith(
        ("mitsake/scrabble_native/src/", "mitsake/scrabble_engine/"))}
    if actual != expected:
        raise RuntimeError(f"source census changed: added={actual - expected}, removed={expected - actual}")
    current[PREREG.relative_to(ROOT).as_posix()] = sha(PREREG)
    current[Path(__file__).relative_to(ROOT).as_posix()] = sha(Path(__file__))
    return dict(sorted(current.items()))


def inputs() -> None:
    if (sha(POSITIONS), sha(META), sha(LEX)) != (POSITION_SHA, META_SHA, LEX_SHA):
        raise RuntimeError("position/metadata/lexicon hash mismatch")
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
        raise RuntimeError(f"untrusted extension location: {path}")
    return path


def verify(freeze: dict) -> None:
    inputs()
    if (source_snapshot() != freeze["sources"]
            or freeze["python"] != sys.version
            or freeze["platform"] != platform.platform()
            or freeze["build_env"] != env()
            or freeze["rustc"] != subprocess.check_output(["rustc", "--version"], text=True).strip()
            or freeze["cargo"] != subprocess.check_output(["cargo", "--version"], text=True).strip()
            or str(binary_path()) != freeze["binary_path"]
            or sha(binary_path()) != freeze["binary_sha256"]):
        raise RuntimeError("M-978 freeze mismatch")


def preflight() -> None:
    if FREEZE.exists() or RESULT.exists():
        raise FileExistsError("M-978 freeze/result exists")
    inputs()
    sources = source_snapshot()
    old = json.loads(OLD_FREEZE.read_text(encoding="utf-8"))
    path = binary_path()
    if str(path) != old["binary_path"] or sha(path) != EXPECTED_BINARY:
        raise RuntimeError("M-977 release extension changed: stop before timing")
    import scrabble_native
    if not callable(getattr(scrabble_native, "_diagnostic_m977_repeated_serial_shuffle", None)):
        raise RuntimeError("private control absent: stop before timing")
    freeze = {
        "sources": sources, "python": sys.version, "platform": platform.platform(),
        "rustc": subprocess.check_output(["rustc", "--version"], text=True).strip(),
        "cargo": subprocess.check_output(["cargo", "--version"], text=True).strip(),
        "build_env": env(), "binary_path": str(path), "binary_sha256": sha(path),
        "m977_freeze_sha256": sha(OLD_FREEZE),
        "command": r"cd C:\GitHub\scrabble\mitsake; .\.venv\Scripts\python.exe scripts\m978_native_draw_order_profile.py --run",
    }
    verify(freeze)
    FREEZE.write_text(json.dumps(freeze, indent=2) + "\n", encoding="utf-8")
    print("M-978 FREEZE", sha(FREEZE), len(sources), flush=True)


def audit(stats: object, wall: int, position: int, repeat: int, arm: str) -> dict:
    fields = {
        "position_index": position, "repeat": repeat, "arm": arm, "wall_ns": wall,
        "root_ids": list(getattr(stats, "depth2_candidate_root_ids", []) or []),
        "visits": list(getattr(stats, "depth2_candidate_visits", []) or []),
        "full_trials": getattr(stats, "depth2_trials_full", None),
        "simulations": getattr(stats, "simulations", None),
        "fallback": getattr(stats, "depth2_trials_fallback_depth1", None),
        "cap_hit": getattr(stats, "depth2_cap_hit", None),
    }
    n = len(fields["root_ids"])
    fields["root_count"] = n
    failures = []
    if stats is None:
        failures.append("stats_missing")
    if not n:
        failures.append("root_ids_empty")
    if len(fields["visits"]) != n:
        failures.append("visits_length")
    if any(v != 8 for v in fields["visits"]):
        failures.append("visits_not_eight")
    if fields["full_trials"] != 8 * n:
        failures.append("full_trials")
    if fields["simulations"] != 8 * n:
        failures.append("simulations")
    if fields["fallback"] != 0:
        failures.append("fallback")
    if fields["cap_hit"] is not False:
        failures.append("cap_hit")
    if not isinstance(wall, (int, float)) or not math.isfinite(wall) or wall <= 0:
        failures.append("wall_ns")
    fields["failed_fields"] = failures
    return fields


def run() -> None:
    if RESULT.exists():
        raise FileExistsError(RESULT)
    freeze = json.loads(FREEZE.read_text(encoding="utf-8"))
    verify(freeze)
    import scrabble_native
    from scripts.m950_common_world_stability import restore
    from scrabble_engine.agents import SearchAgent
    from scrabble_engine.lexicon import get_cached_lexicon
    from scrabble_engine.native_bridge import _ensure_trie
    from scrabble_engine.moves import notation

    switch = getattr(scrabble_native, "_diagnostic_m977_repeated_serial_shuffle", None)
    if not callable(switch):
        raise RuntimeError("private control absent")
    lex = get_cached_lexicon(str(LEX))
    _ensure_trie(lex)
    rows = [json.loads(line) for line in POSITIONS.read_text(encoding="utf-8").splitlines()]
    if len(rows) != 20:
        raise RuntimeError("position count changed")
    views = [restore(row, lex) for row in rows]
    verify(freeze)
    result = {
        "id": "M-978", "status": "RUNNING", "command": freeze["command"],
        "freeze_sha256": sha(FREEZE), "binary_sha256": freeze["binary_sha256"],
        "pairs": [], "failed_checks": [],
    }
    try:
        for i, view in enumerate(views):
            position_roots = None
            for repeat in range(3):
                order = ("control", "treatment") if repeat % 2 == 0 else ("treatment", "control")
                pair = {"position_index": i, "repeat": repeat, "order": order}
                for arm in order:
                    verify(freeze)
                    switch(arm == "control")
                    try:
                        agent = SearchAgent(
                            seed=978000 + i * 10 + repeat, candidates=12, trials=8,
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
                    check = audit(agent.last_stats, wall, i, repeat, arm)
                    expected = position_roots if position_roots is not None else (
                        pair["control"]["root_ids"] if "control" in pair else
                        pair["treatment"]["root_ids"] if "treatment" in pair else None
                    )
                    if expected is not None and check["root_ids"] != expected:
                        check["failed_fields"].append("root_ids_or_count_mismatch")
                        check["expected_root_ids"] = expected
                    if check["failed_fields"]:
                        result["failed_checks"].append(check)
                        raise RuntimeError(f"decision integrity: {check['failed_fields']}")
                    check["action"] = notation(view.board, move)
                    pair[arm] = check
                    if position_roots is None:
                        position_roots = check["root_ids"]
                    verify(freeze)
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
    modes.add_argument("--preflight", action="store_true")
    modes.add_argument("--run", action="store_true")
    args = parser.parse_args()
    if args.preflight:
        preflight()
    else:
        run()
