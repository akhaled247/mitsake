"""M1455: outcome-blind depth2 cap and latency profile on fresh roots."""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import math
import os
import platform
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import scrabble_native
import m1453_one_root_shared_decision as m1453
import m1454_depth2_clock_attribution as m1454
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.native_bridge import native_list_plays

EXP = REPO / "ai-vault-scrabble/AI_Vault/experiments"
PREREG = EXP / "M1455_depth2_budget_tail_profile_preregistration.md"
FREEZE = EXP / "M1455_source_freeze.json"
PROGRESS = EXP / "M1455_progress.jsonl"
RESULT = EXP / "M1455_depth2_budget_tail_profile.json"
SEED_START = 20303718
ROOTS = 12


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def environment(helper: Path) -> dict:
    return {
        "python": sys.version, "platform": sys.platform,
        "platform_release": platform.platform(), "machine": platform.machine(),
        "macondo_cgp_bot_timeout_sim": os.environ.get("MACONDO_CGP_BOT_TIMEOUT_SIM"),
        "macondo_helper": str(helper),
    }


def frozen_paths(cwd: Path, exe: Path, helper: Path) -> list[Path]:
    paths = [
        Path(__file__).resolve(), PREREG, Path(m1453.__file__).resolve(),
        Path(m1453.shared.__file__).resolve(), Path(m1454.__file__).resolve(),
        REPO / "docs/plan/benchmark-seeds.md",
        ROOT / "scrabble_engine/agents.py", ROOT / "scrabble_engine/search_stats.py",
        ROOT / "scrabble_engine/game.py", ROOT / "scrabble_engine/macondo_match.py",
        ROOT / "scrabble_engine/macondo_opponents.py", ROOT / "scrabble_engine/native_bridge.py",
        ROOT / "scrabble_native/src/lib.rs", ROOT / "scrabble_native/src/search.rs",
        Path(scrabble_native.__file__).resolve(), Path(scrabble_native.scrabble_native.__file__).resolve(),
        default_lexicon_path(), exe, helper,
        REPO / ".tools/cgp-helper-v108-build/main.go",
        REPO / ".tools/cgp-helper-v108-build/go.mod",
        REPO / ".tools/cgp-helper-v108-build/go.sum",
    ]
    paths.extend(sorted(p for p in (cwd / "data").rglob("*") if p.is_file()))
    return paths


def freeze(cwd: Path, exe: Path, helper: Path) -> None:
    hashes = {str(p.relative_to(REPO)) if p.is_relative_to(REPO) else str(p): sha(p)
              for p in frozen_paths(cwd, exe, helper)}
    if FREEZE.exists():
        raise FileExistsError(FREEZE)
    FREEZE.write_text(json.dumps({"experiment": "M1455", "sha256": hashes,
                                  "environment": environment(helper)}, indent=2) + "\n",
                      encoding="utf-8")
    print(json.dumps({"frozen_files": len(hashes)}))


def verify(cwd: Path, exe: Path, helper: Path) -> None:
    data = json.loads(FREEZE.read_text(encoding="utf-8"))
    actual = {str(p.relative_to(REPO)) if p.is_relative_to(REPO) else str(p): sha(p)
              for p in frozen_paths(cwd, exe, helper)}
    if actual != data["sha256"] or environment(helper) != data["environment"]:
        raise RuntimeError("M1455 frozen input or environment mismatch")


def profile_root(seed: int, lex, spec, exe: Path, cwd: Path, helper: Path) -> dict:
    game = Game.new(lex, seed=seed)
    policy = m1453.agent(seed, 1)
    prefix_plies = 0
    for ply in range(240):
        if game.over:
            return {"seed": seed, "eligible_root_found": False,
                    "reason": "terminal_before_eligible_root", "prefix_plies": prefix_plies}
        actor = game.turn
        if actor == 0 and 7 <= len(game.bag) <= 14:
            control = copy.deepcopy(policy)
            candidate = copy.deepcopy(policy)
            candidate.rollout_depth = 2
            candidate.rollout_depth_ms_cap = m1453.DEPTH2_CAP_MS
            started = time.perf_counter()
            control.choose(game.public_view(actor))
            control_ms = (time.perf_counter() - started) * 1000.0
            started = time.perf_counter()
            candidate.choose(game.public_view(actor))
            candidate_ms = (time.perf_counter() - started) * 1000.0
            stats = candidate.last_stats
            stat_fields = (
                "root_movegen_ms", "native_search_call_ms", "full_decision_wall_ms",
                "rollout_elapsed_ms", "depth2_cap_hit", "depth2_effective_cap_ms",
                "depth2_cap_meter_elapsed_ms", "depth2_trials_full",
                "depth2_trials_fallback_depth1", "root_movegen_interrupted",
                "decision_deadline_overrun_ms",
            )
            legal_root_count = len(native_list_plays(game.board, game.racks[actor], lex))
            return {
                "seed": seed, "eligible_root_found": True, "ply": ply,
                "bag_count": len(game.bag), "shared_prefix_plies": prefix_plies,
                "control_depth1_external_ms": control_ms,
                "candidate_depth2_external_ms": candidate_ms,
                "legal_root_count_after_timing": legal_root_count,
                "candidate_stats": {key: getattr(stats, key) for key in stat_fields},
                "action_or_outcome_data_recorded": False,
            }
        if actor == 0:
            move = policy.choose(game.public_view(actor))
        else:
            move, _ = m1453.macondo_move(game, spec, exe, cwd, helper)
        game.apply(move)
        prefix_plies += 1
    return {"seed": seed, "eligible_root_found": False,
            "reason": "turn_bound", "prefix_plies": prefix_plies}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=("freeze", "run"), required=True)
    parser.add_argument("--macondo-dir", type=Path, default=m1453.shared.DEFAULT_MACONDO)
    args = parser.parse_args()
    spec, exe, cwd, helper = m1453.setup(args.macondo_dir)
    if args.mode == "freeze":
        freeze(cwd, exe, helper)
        return 0
    verify(cwd, exe, helper)
    if PROGRESS.exists() or RESULT.exists():
        raise FileExistsError("M1455 outputs already exist")
    lex = get_cached_lexicon(str(default_lexicon_path()))
    rows = []
    with PROGRESS.open("x", encoding="utf-8", newline="\n") as progress:
        for offset in range(ROOTS):
            row = profile_root(SEED_START + offset, lex, spec, exe, cwd, helper)
            rows.append(row)
            progress.write(json.dumps(row, separators=(",", ":")) + "\n")
            progress.flush()
    times = [float(r["candidate_depth2_external_ms"]) for r in rows if r.get("eligible_root_found")]
    stats = [r["candidate_stats"] for r in rows if r.get("eligible_root_found")]
    sorted_times = sorted(times)
    p95 = sorted_times[math.ceil(0.95 * len(sorted_times)) - 1] if sorted_times else None
    result = {
        "experiment": "M1455", "stage": "clock_profile_complete",
        "roots_scheduled": ROOTS, "eligible_roots": len(times),
        "candidate_depth2_median_ms": statistics.median(times) if times else None,
        "candidate_depth2_p95_ms": p95,
        "candidate_depth2_max_ms": max(times) if times else None,
        "over_2050ms": sum(t > 2050 for t in times),
        "native_cap_hits": sum(bool(s["depth2_cap_hit"]) for s in stats),
        "native_fallback_trial_calls": sum(int(s["depth2_trials_fallback_depth1"]) for s in stats),
        "native_full_trial_count": sum(int(s["depth2_trials_full"]) for s in stats),
        "no_policy_quality_or_outcome_analysis": True,
        "seed_rows": rows,
    }
    RESULT.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k != "seed_rows"}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
