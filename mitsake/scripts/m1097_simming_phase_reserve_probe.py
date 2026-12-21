"""Seedless M1097 probe of a phase-aware SIMMING budget and legal fallback."""
from __future__ import annotations

import hashlib
import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
TURNS = EXP / "M1074_turn_progress.jsonl"
OUT = EXP / "M1097_simming_phase_reserve_seedless.json"
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.macondo_client import macondo_bot_play
from scrabble_engine.macondo_opponents import get_macondo_opponent, require_cgp_bot_helper
from m1074_simming_clocked_panel import (
    HELPER, MACONDO_DIR, PINNED, _board_from_view, _legal_macondo_action,
    _rank1_from_details, _same_macondo_action, _set_helper_env, _view_to_cgp,
)
from scrabble_engine.tiles import Tile


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def select_views() -> dict[str, tuple[dict, dict]]:
    wanted = {
        "ordinary": (20301614, 1, 17),
        "exact_a": (20301614, 1, 19),
        "exact_b": (20301612, 1, 21),
    }
    selected = {}
    for line in TURNS.open(encoding="utf-8"):
        event = json.loads(line)
        key = (event.get("seed"), event.get("game_index"), event.get("turn_index"))
        for name, target in wanted.items():
            if key == target and event.get("agent_id") == "search" and event.get("event_type") == "completed_decision":
                view = event.get("public_view_before")
                if not view or view.get("bag_count") != (0 if name.startswith("exact") else 7):
                    continue
                selected[name] = event, view
    if set(selected) != set(wanted):
        raise RuntimeError(f"missing frozen archived views: {set(wanted)-set(selected)}")
    return selected


def call(name: str, event: dict, view: dict, bot_code: str, cap_sec: float) -> dict:
    os.environ["MACONDO_BOT_DECISION_TIMEOUT_SEC"] = str(cap_sec)
    os.environ["MACONDO_CGP_BOT_TIMEOUT_SIM"] = str(max(10, int(cap_sec + 8)))
    metrics = []
    start = time.perf_counter()
    error = None
    lines = []
    try:
        lines = macondo_bot_play(
            _view_to_cgp(view), bot_code=bot_code, cgp_bot_exe=HELPER,
            macondo_data_dir=MACONDO_DIR, timeout=max(10, int(cap_sec + 8)),
            on_bestplay_metrics=metrics.append,
        )
    except Exception as exc:
        error = f"{type(exc).__name__}: {exc}"
    outer_ms = (time.perf_counter() - start) * 1000
    record = {
        "name": name, "bot_code": bot_code, "cap_sec": cap_sec,
        "source": {k: event.get(k) for k in ("seed", "game_index", "turn_index")},
        "bag_count": view["bag_count"], "rack": "".join(view["rack"]),
        "score_gap": abs(view["scores"][0]-view["scores"][1]),
        "opponent_rack_size": view["opponent_rack_size"],
        "metric_count": len(metrics), "metric": metrics[0] if len(metrics) == 1 else None,
        "candidate_lines": lines, "helper_error": error, "helper_outer_wall_ms": outer_ms,
        "public_cgp_hides_opponent_rack": _view_to_cgp(view).split()[1].endswith("/"),
    }
    if len(lines) == 1:
        board = _board_from_view(view)
        rack = tuple(Tile("?" if str(t) == "?" else str(t).upper(), is_blank=str(t) == "?" or str(t).islower()) for t in view["rack"])
        move, legal = _legal_macondo_action(board, rack, get_cached_lexicon(default_lexicon_path()), int(view["bag_count"]), lines[0])
        record["legal"] = legal
        record["action_kind"] = move.kind
        details = metrics[0]["details"] if len(metrics) == 1 else ""
        record["rank1"] = _rank1_from_details(details)
        record["emitted_matches_rank1"] = bool(record["rank1"] and _same_macondo_action(board, get_cached_lexicon(default_lexicon_path()), record["rank1"], lines[0]))
    return record


def main() -> int:
    _set_helper_env()
    spec = get_macondo_opponent("macondo-elite")
    if spec.bot_code != "SIMMING_BOT":
        raise RuntimeError(f"unexpected pinned policy: {spec.bot_code}")
    resolved = require_cgp_bot_helper(MACONDO_DIR).resolve()
    if resolved != HELPER.resolve():
        raise RuntimeError("helper resolver mismatch")
    views = select_views()
    ordinary_event, ordinary_view = views["ordinary"]
    results = [call("ordinary_control", ordinary_event, ordinary_view, "SIMMING_BOT", 2.5)]
    for name in ("exact_a", "exact_b"):
        event, view = views[name]
        remaining_sec = 60.0
        cap = min(20.0, max(0.0, remaining_sec - 15.0))
        exact = call(name + "_exact", event, view, "SIMMING_BOT", cap)
        exact["simulated_clock_before_sec"] = remaining_sec
        exact["simulated_clock_after_sec"] = remaining_sec - exact["helper_outer_wall_ms"] / 1000.0
        exact["clock_reserve_preserved"] = exact["simulated_clock_after_sec"] >= 15.0
        results.append(exact)
        if exact.get("metric") and not exact["metric"].get("context_error") and exact.get("legal") is True:
            exact["proof_accepted"] = True
        else:
            exact["proof_accepted"] = False
            results.append(call(name + "_no_eg_fallback", event, view, "SIMMING_BOT_NO_EG", 2.5))
    for item in results:
        item["rank1_completed_work"] = bool(item.get("metric") and item["metric"].get("details") and "iters =" in item["metric"]["details"] and item.get("emitted_matches_rank1"))
    checks = {
        "ordinary_control_legal_completed_work": results[0].get("legal") is True and results[0].get("rank1_completed_work"),
        "exact_cap_strictly_below_60s": all(x["cap_sec"] < 60 for x in results if x["name"].endswith("_exact")),
        "all_outputs_legal": all(x.get("legal") is True for x in results if x.get("candidate_lines")),
        "fallbacks_completed_rank1_work": all(x.get("rank1_completed_work") and not x.get("metric", {}).get("context_error", "") for x in results if x["name"].endswith("_fallback")),
        "at_least_one_uncancelled_exact": any(x.get("proof_accepted") for x in results if x["name"].endswith("_exact")),
        "reserve_preserved": all(x.get("clock_reserve_preserved") for x in results if x["name"].endswith("_exact")),
    }
    artifact = {
        "experiment_id": "M1097", "status": "PASS" if all(checks.values()) else "BLOCKED",
        "policy": "v0.13.9 SIMMING_BOT; 2.5s ordinary cap; max 20s exact cap with 15s simulated cumulative-clock reserve; SIMMING_BOT_NO_EG 2.5s fallback",
        "assets": {rel: {"sha256": sha(REPO / rel), "expected": expected} for rel, expected in PINNED.items()},
        "helper_resolved": str(resolved), "helper_sha256": sha(HELPER),
        "runtime_macondo_sha256": sha(MACONDO_DIR / "macondo.exe"),
        "checks": checks, "cases": results,
    }
    OUT.write_text(json.dumps(artifact, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"status": artifact["status"], "checks": checks, "cases": [{k:x.get(k) for k in ("name","cap_sec","metric_count","metric","candidate_lines","helper_error","helper_outer_wall_ms","legal","rank1_completed_work","proof_accepted","simulated_clock_after_sec")} for x in results]}, indent=2))
    return 0 if artifact["status"] == "PASS" else 2


if __name__ == "__main__":
    raise SystemExit(main())
