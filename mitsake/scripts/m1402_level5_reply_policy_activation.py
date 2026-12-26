"""Outcome-blind M1402 activation screen for the M1386 LEVEL5 reply policy."""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
PREREG = EXP / "M1402_macondo_level5_reply_policy_preregistration.md"
MODEL = EXP / "M1386_validation.json"
sys.path.insert(0, str(ROOT / "mitsake"))
from scrabble_engine.agents import SearchAgent  # noqa: E402
from scrabble_engine.game import Game  # noqa: E402
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon  # noqa: E402
from scrabble_engine.moves import notation, pass_move  # noqa: E402
from scrabble_engine.native_bridge import native_best_play, native_list_plays  # noqa: E402

SMOKE_SEED, START, COUNT = 14029004, 14020001, 20
CAP_MS = 2000.0

def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()

def fixture(seed: int, lexicon):
    game = Game.new(lexicon, seed=seed, endgame_mode="wespa_double")
    for ply in range(120):
        if game.over:
            return None
        view = game.public_view()
        if view.player == 0 and 20 <= view.bag_count <= 45 and view.board.tile_count() >= 10:
            return ply, view
        best = native_best_play(view.board, view.rack, lexicon).best
        game.apply(best if best is not None else pass_move())
    return None

def run_root(seed: int, lexicon) -> dict | None:
    root = fixture(seed, lexicon)
    if root is None:
        return None
    ply, view = root
    rows = []
    for policy in ("max_score", "level5_mix"):
        agent = SearchAgent(
            seed=seed * 101 + ply, candidates=6, trials=4, rollout_depth=1,
            candidate_pool="equity", reply_eval=policy, rollout_utility="legacy",
            total_decision_deadline_ms=CAP_MS,
            search_cooperative_movegen_deadline=True,
            search_decision_deadline_reserve_ms=20.0,
        )
        started = time.perf_counter()
        move = agent.choose(view)
        wall = (time.perf_counter() - started) * 1000.0
        stats = agent.last_stats
        legal_keys = {m.placement_key() for m in native_list_plays(view.board, view.rack, view.lexicon)}
        native_ms = float(getattr(stats, "native_search_call_ms", 0.0)) if stats else 0.0
        rows.append({
            "policy": policy,
            "action": notation(view.board, move) if move is not None else None,
            "legal": bool(move is not None and move.placement_key() in legal_keys),
            "wall_ms": wall,
            "trials": int(getattr(stats, "simulations", 0)) if stats else 0,
            "route": "native" if native_ms > 0 else "python-reference",
            "native_ms": native_ms,
        })
    return {"seed": seed, "ply": ply, "bag": view.bag_count,
            "roots": rows, "action_changed": rows[0]["action"] != rows[1]["action"]}

def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    import scrabble_native
    freeze = {
        "experiment": "M1402", "stage": "PREINVOCATION_SOURCE_AND_DATA_FREEZE",
        "git_head": subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, check=True,
                                    capture_output=True, text=True).stdout.strip(),
        "files": {},
    }
    paths = [Path(__file__).resolve(), PREREG, MODEL,
             ROOT / "mitsake/scrabble_engine/agents.py",
             ROOT / "mitsake/scrabble_engine/native_bridge.py",
             ROOT / "mitsake/scrabble_native/src/lib.rs",
             default_lexicon_path(), Path(scrabble_native.__file__).resolve()]
    for path in paths:
        freeze["files"][str(path.relative_to(ROOT)) if path.is_relative_to(ROOT) else str(path)] = sha(path)
    freeze_path = EXP / ("M1402_source_freeze04.json" if args.smoke else "M1402_source_freeze05.json")
    if freeze_path.exists():
        raise FileExistsError(freeze_path)
    freeze_path.write_text(json.dumps(freeze, indent=2) + "\n", encoding="utf-8")
    lexicon = get_cached_lexicon(default_lexicon_path())
    seeds = [SMOKE_SEED] if args.smoke else list(range(START, START + COUNT))
    rows, started = [], time.perf_counter()
    for seed in seeds:
        row = run_root(seed, lexicon)
        if row is None:
            rows.append({"seed": seed, "fixture": False})
            if not args.smoke:
                break
            continue
        rows.append(row)
        if args.smoke or any(not arm["legal"] or arm["trials"] != 24 or arm["wall_ms"] > 2050 for arm in row["roots"]):
            if args.smoke or not args.smoke:
                break
    payload = {
        "experiment": "M1402", "stage": "SMOKE" if args.smoke else "OUTCOME_BLIND_ACTION_SCREEN",
        "seed_start": seeds[0], "requested_roots": len(seeds), "roots_completed": sum("roots" in r for r in rows),
        "changed": sum(bool(r.get("action_changed")) for r in rows), "rows": rows,
        "elapsed_seconds": time.perf_counter() - started,
        "preregistration_sha256": sha(PREREG), "M1386_validation_sha256": sha(MODEL),
        "source_freeze_sha256": sha(freeze_path),
        "git_head": subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, check=True,
                                    capture_output=True, text=True).stdout.strip(),
        "advance": False if args.smoke else len(rows) == len(seeds) and all(
            "roots" in r and all(a["legal"] and a["trials"] == 24 and a["wall_ms"] <= 2050 for a in r["roots"])
            for r in rows) and sum(bool(r.get("action_changed")) for r in rows) >= 4,
    }
    target = EXP / ("M1402_activation_smoke.json" if args.smoke else "M1402_activation_screen.json")
    if target.exists():
        raise FileExistsError(target)
    target.write_text(json.dumps(payload, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps({k: payload[k] for k in ("stage", "roots_completed", "changed", "elapsed_seconds", "advance")}, indent=2))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
