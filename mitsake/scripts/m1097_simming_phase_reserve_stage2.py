"""Disjoint seedless M1097 45-second exact-slice probe."""
from __future__ import annotations

import hashlib
import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from m1074_simming_clocked_panel import (
    HELPER, MACONDO_DIR, PINNED, _board_from_view, _legal_macondo_action,
    _rank1_from_details, _set_helper_env, _view_to_cgp,
)
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.macondo_client import macondo_bot_play
from scrabble_engine.macondo_opponents import get_macondo_opponent, require_cgp_bot_helper
from scrabble_engine.tiles import Tile

EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
TURNS = EXP / "M1074_turn_progress.jsonl"
OUT = EXP / "M1097_simming_phase_reserve_stage2.json"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    _set_helper_env()
    target = (20301607, 1, 21)
    event = None
    for line in TURNS.open(encoding="utf-8"):
        item = json.loads(line)
        if (item.get("seed"), item.get("game_index"), item.get("turn_index")) == target and item.get("agent_id") == "search" and item.get("event_type") == "completed_decision":
            view = item.get("public_view_before") or {}
            if view.get("bag_count") == 0 and "".join(view.get("rack", [])) == "ERR" and view.get("scores") == [331, 384]:
                event = item
                break
    if event is None:
        raise RuntimeError("frozen stage-2 public view unavailable or changed")
    view = event["public_view_before"]
    spec = get_macondo_opponent("macondo-elite")
    helper = require_cgp_bot_helper(MACONDO_DIR).resolve()
    if spec.bot_code != "SIMMING_BOT" or helper != HELPER.resolve():
        raise RuntimeError("pinned Macondo SIMMING/helper route changed")
    cap = 45.0
    cases = []
    for name, code, limit in (("exact", "SIMMING_BOT", cap), ("static_fallback", "SIMMING_BOT_NO_EG", 2.5)):
        if name == "static_fallback" and cases[0].get("exact_proof"):
            break
        os.environ["MACONDO_BOT_DECISION_TIMEOUT_SEC"] = str(limit)
        os.environ["MACONDO_CGP_BOT_TIMEOUT_SIM"] = str(int(limit + 8))
        metrics, lines, error = [], [], None
        t0 = time.perf_counter()
        try:
            lines = macondo_bot_play(
                _view_to_cgp(view), bot_code=code, cgp_bot_exe=HELPER,
                macondo_data_dir=MACONDO_DIR, timeout=int(limit + 8),
                on_bestplay_metrics=metrics.append,
            )
        except Exception as exc:
            error = f"{type(exc).__name__}: {exc}"
        outer_ms = (time.perf_counter() - t0) * 1000
        rec = {"name": name, "bot_code": code, "cap_sec": limit,
               "bestplay_metric": metrics[0] if len(metrics) == 1 else None,
               "metric_count": len(metrics), "line": lines[0] if len(lines) == 1 else None,
               "error": error, "outer_wall_ms": outer_ms,
               "remaining_clock_after_sec": 60.0 - outer_ms / 1000,
               "clock_reserve_15s_preserved": 60.0 - outer_ms / 1000 >= 15.0}
        if len(lines) == 1:
            rack = tuple(Tile("?" if str(t) == "?" else str(t).upper(), is_blank=str(t) == "?" or str(t).islower()) for t in view["rack"])
            move, legal = _legal_macondo_action(_board_from_view(view), rack, get_cached_lexicon(default_lexicon_path()), 0, lines[0])
            rec["legal"] = legal
            rec["action_kind"] = move.kind
        if name == "exact":
            rec["details"] = metrics[0]["details"] if len(metrics) == 1 else None
            rec["exact_proof"] = bool(len(metrics) == 1 and not metrics[0]["context_error"] and rec.get("legal") is True)
            rec["completed_depth_evidence"] = rec["details"]
        else:
            rec["fallback_provenance"] = "Macondo v0.13.9 ai/bot/elite.go endGameBest: when HasEndgame is false, returns p.GenerateMoves(1)[0]"
            rec["fallback_accepted_only_as_static_legal"] = rec.get("legal") is True and len(metrics) == 1 and not metrics[0]["context_error"]
        cases.append(rec)
    checks = {
        "ordinary_and_stage1_gates": json.loads((EXP / "M1097_simming_phase_reserve_seedless.json").read_text(encoding="utf-8"))["checks"]["ordinary_control_legal_completed_work"],
        "at_least_one_exact_proof": any(x.get("exact_proof") for x in cases),
        "all_returned_actions_legal": all(x.get("legal") is True for x in cases),
        "reserve_preserved": all(x.get("clock_reserve_15s_preserved") for x in cases),
        "static_fallback_is_not_mislabeled_as_search": all(x.get("fallback_accepted_only_as_static_legal") for x in cases if x["name"] == "static_fallback"),
    }
    artifact = {"experiment_id": "M1097", "stage": 2, "status": "PASS" if all(checks.values()) else "BLOCKED",
                "source_view": {"seed": target[0], "game": target[1], "turn": target[2], "bag": 0, "rack": "ERR", "scores": [331,384], "opponent_rack_size": 3},
                "clock_policy": "45-second maximum exact slice from 60-second actor bank; strict 15-second reserve; NO_EG static legal fallback only",
                "helper_sha256": sha(HELPER), "runtime_sha256": sha(MACONDO_DIR / "macondo.exe"),
                "asset_hashes": {rel: {"actual": sha(REPO / rel), "expected": expected} for rel, expected in PINNED.items()},
                "checks": checks, "cases": cases}
    OUT.write_text(json.dumps(artifact, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"status": artifact["status"], "checks": checks, "cases": cases}, indent=2))
    return 0 if artifact["status"] == "PASS" else 2


if __name__ == "__main__":
    raise SystemExit(main())
