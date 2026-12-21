"""Difficult seedless M1097 45-second exact proof check."""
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
from m1074_simming_clocked_panel import HELPER, MACONDO_DIR, PINNED, _board_from_view, _legal_macondo_action, _set_helper_env, _view_to_cgp
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.macondo_client import macondo_bot_play
from scrabble_engine.macondo_opponents import get_macondo_opponent, require_cgp_bot_helper
from scrabble_engine.tiles import Tile

EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
TURNS = EXP / "M1074_turn_progress.jsonl"
OUT = EXP / "M1097_simming_phase_reserve_stage3.json"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    _set_helper_env()
    target = (20301607, 1, 19)
    event = None
    for line in TURNS.open(encoding="utf-8"):
        item = json.loads(line)
        if (item.get("seed"), item.get("game_index"), item.get("turn_index")) != target or item.get("agent_id") != "search" or item.get("event_type") != "completed_decision":
            continue
        view = item.get("public_view_before") or {}
        if view.get("bag_count") == 0 and "".join(view.get("rack", [])) == "AAELPVZ" and view.get("scores") == [383, 333] and view.get("opponent_rack_size") == 7:
            event = item
            break
    if event is None:
        raise RuntimeError("frozen stage-3 difficult public view unavailable or changed")
    view = event["public_view_before"]
    spec = get_macondo_opponent("macondo-elite")
    resolved = require_cgp_bot_helper(MACONDO_DIR).resolve()
    if spec.bot_code != "SIMMING_BOT" or resolved != HELPER.resolve():
        raise RuntimeError("pinned Macondo SIMMING/helper route changed")
    cases = []
    for name, code, cap in (("exact", "SIMMING_BOT", 45.0), ("static_fallback", "SIMMING_BOT_NO_EG", 2.5)):
        if name == "static_fallback" and cases[0].get("exact_proof"):
            break
        os.environ["MACONDO_BOT_DECISION_TIMEOUT_SEC"] = str(cap)
        os.environ["MACONDO_CGP_BOT_TIMEOUT_SIM"] = str(int(cap + 8))
        metrics, lines, error = [], [], None
        t0 = time.perf_counter()
        try:
            lines = macondo_bot_play(_view_to_cgp(view), bot_code=code, cgp_bot_exe=HELPER,
                                     macondo_data_dir=MACONDO_DIR, timeout=int(cap + 8),
                                     on_bestplay_metrics=metrics.append)
        except Exception as exc:
            error = f"{type(exc).__name__}: {exc}"
        outer_ms = (time.perf_counter()-t0)*1000
        rec = {"name": name, "bot_code": code, "cap_sec": cap,
               "metric_count": len(metrics), "metric": metrics[0] if len(metrics)==1 else None,
               "line": lines[0] if len(lines)==1 else None, "error": error,
               "helper_outer_wall_ms": outer_ms, "clock_remaining_after_sec": 60-outer_ms/1000,
               "reserve_15s_preserved": 60-outer_ms/1000>=15}
        if len(lines)==1:
            rack = tuple(Tile("?" if str(t)=="?" else str(t).upper(), is_blank=str(t)=="?" or str(t).islower()) for t in view["rack"])
            move, legal = _legal_macondo_action(_board_from_view(view), rack, get_cached_lexicon(default_lexicon_path()), 0, lines[0])
            rec.update({"legal": legal, "action_kind": move.kind})
        if name == "exact":
            rec["exact_proof"] = bool(len(metrics)==1 and not metrics[0]["context_error"] and rec.get("legal") is True)
        else:
            rec["provenance"] = "Macondo v0.13.9 ai/bot/elite.go endGameBest returns p.GenerateMoves(1)[0] when HasEndgame is false"
            rec["static_legal_fallback"] = bool(len(metrics)==1 and not metrics[0]["context_error"] and rec.get("legal") is True)
        cases.append(rec)
    checks = {"exact_proof_on_difficult_14_tile_view": any(c.get("exact_proof") for c in cases),
              "all_emitted_actions_legal": all(c.get("legal") is True for c in cases),
              "15s_clock_reserve": all(c.get("reserve_15s_preserved") for c in cases),
              "capped_case_has_static_legal_fallback": any(c.get("static_legal_fallback") for c in cases) if any(c.get("name")=="static_fallback" for c in cases) else True}
    asset_hashes = {rel: {"actual": sha(REPO/rel), "expected": expected} for rel, expected in PINNED.items()}
    artifact = {"experiment_id":"M1097", "stage":3, "status":"PASS" if all(checks.values()) else "BLOCKED",
                "source_view":{"seed":target[0],"game":target[1],"turn":target[2],"bag":0,"rack":"AAELPVZ","opponent_rack_size":7,"scores":[383,333]},
                "policy":"45-second maximum exact slice from 60-second actor bank; 15-second reserve; static legal fallback only",
                "helper_sha256":sha(HELPER),"macondo_sha256":sha(MACONDO_DIR/"macondo.exe"),"asset_hashes":asset_hashes,
                "checks":checks,"cases":cases}
    OUT.write_text(json.dumps(artifact,indent=2,sort_keys=True)+"\n",encoding="utf-8")
    print(json.dumps({"status":artifact["status"],"checks":checks,"cases":cases},indent=2))
    return 0 if artifact["status"]=="PASS" else 2


if __name__ == "__main__":
    raise SystemExit(main())
