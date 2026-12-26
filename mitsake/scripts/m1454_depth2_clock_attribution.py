"""M1454: identify the depth2 stages behind an observed clock overrun."""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import os
import platform
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import scrabble_native
import m1453_one_root_shared_decision as m1453
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon

EXP = REPO / "ai-vault-scrabble/AI_Vault/experiments"
PREREG = EXP / "M1454_depth2_clock_attribution_preregistration.md"
FREEZE = EXP / "M1454_source_freeze.json"
RESULT = EXP / "M1454_depth2_clock_attribution.json"
SEED = 20303717


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def frozen_paths(cwd: Path, exe: Path, helper: Path) -> list[Path]:
    paths = [
        Path(__file__).resolve(), PREREG, Path(m1453.__file__).resolve(),
        Path(m1453.shared.__file__).resolve(), REPO / "docs/plan/benchmark-seeds.md",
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


def env(helper: Path) -> dict:
    return {
        "python": sys.version, "platform": sys.platform,
        "platform_release": platform.platform(), "machine": platform.machine(),
        "macondo_cgp_bot_timeout_sim": os.environ.get("MACONDO_CGP_BOT_TIMEOUT_SIM"),
        "macondo_helper": str(helper),
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=("freeze", "run"), required=True)
    parser.add_argument("--macondo-dir", type=Path, default=m1453.shared.DEFAULT_MACONDO)
    args = parser.parse_args()
    spec, exe, cwd, helper = m1453.setup(args.macondo_dir)
    if args.mode == "freeze":
        hashes = {str(p.relative_to(REPO)) if p.is_relative_to(REPO) else str(p): sha(p)
                  for p in frozen_paths(cwd, exe, helper)}
        if FREEZE.exists():
            raise FileExistsError(FREEZE)
        FREEZE.write_text(json.dumps({"experiment": "M1454", "sha256": hashes,
                                      "environment": env(helper)}, indent=2) + "\n",
                          encoding="utf-8")
        print(json.dumps({"frozen_files": len(hashes)}))
        return 0

    frozen = json.loads(FREEZE.read_text(encoding="utf-8"))
    actual = {str(p.relative_to(REPO)) if p.is_relative_to(REPO) else str(p): sha(p)
              for p in frozen_paths(cwd, exe, helper)}
    if actual != frozen["sha256"] or env(helper) != frozen["environment"]:
        raise RuntimeError("M1454 frozen input or environment mismatch")
    if RESULT.exists():
        raise FileExistsError(RESULT)

    lex = get_cached_lexicon(str(default_lexicon_path()))
    game = Game.new(lex, seed=SEED)
    policy = m1453.agent(SEED, 1)
    for ply in range(240):
        if game.over:
            raise RuntimeError("M1454 seed ended before eligible root")
        actor = game.turn
        if actor == 0 and 7 <= len(game.bag) <= 14:
            control = copy.deepcopy(policy)
            candidate = copy.deepcopy(policy)
            candidate.rollout_depth = 2
            candidate.rollout_depth_ms_cap = m1453.DEPTH2_CAP_MS
            started = time.perf_counter()
            control.choose(game.public_view(actor))
            control_elapsed = (time.perf_counter() - started) * 1000.0
            started = time.perf_counter()
            candidate.choose(game.public_view(actor))
            candidate_elapsed = (time.perf_counter() - started) * 1000.0
            stats = candidate.last_stats
            fields = (
                "root_legal_moves", "root_movegen_ms", "native_search_call_ms",
                "full_decision_wall_ms", "rollout_elapsed_ms", "depth2_cap_hit",
                "depth2_effective_cap_ms", "depth2_cap_meter_elapsed_ms",
                "depth2_trials_full", "depth2_trials_fallback_depth1",
                "root_movegen_interrupted", "decision_deadline_overrun_ms",
            )
            result = {
                "experiment": "M1454", "stage": "one_root_clock_attribution",
                "seed": SEED, "ply": ply, "bag_count": len(game.bag),
                "outcomes_read_or_aggregated": False,
                "control_depth1_external_ms": control_elapsed,
                "candidate_depth2_external_ms": candidate_elapsed,
                "candidate_search_stats": {name: getattr(stats, name) for name in fields},
                "no_terminal_continuation": True,
                "strength_inference_permitted": False,
                "source_freeze_sha256": sha(FREEZE),
            }
            RESULT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
            print(json.dumps(result, sort_keys=True))
            return 0
        if actor == 0:
            move = policy.choose(game.public_view(actor))
        else:
            move, _ = m1453.macondo_move(game, spec, exe, cwd, helper)
        game.apply(move)
    raise RuntimeError("M1454 turn bound exceeded")


if __name__ == "__main__":
    raise SystemExit(main())
