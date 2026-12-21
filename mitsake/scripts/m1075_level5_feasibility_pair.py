"""One registered seat-swapped feasibility pair against pinned Macondo level 5."""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import random
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scrabble_engine import macondo_match
from scrabble_engine.agents import rust_engine_enabled
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.macondo_opponents import get_macondo_opponent, require_cgp_bot_helper

EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
ID = "M1075"
SEED = 20301615
CLOCK_MS = 60_000.0
PREREG = EXP / f"{ID}_level5_feasibility_preregistration.md"
PREFLIGHT = EXP / f"{ID}_level5_seedless_preflight.json"
DIAGNOSTIC = EXP / f"{ID}_exact_endgame_seedless_diagnostic.json"
FREEZE = EXP / f"{ID}_level5_source_freeze.json"
GAMES = EXP / f"{ID}_level5_feasibility_games.jsonl"
TURNS = EXP / f"{ID}_level5_feasibility_turns.jsonl"
SUMMARY = EXP / f"{ID}_level5_feasibility_summary.json"
LEDGER = REPO / "docs" / "plan" / "benchmark-seeds.md"
M1074_SCRIPT = ROOT / "scripts" / "m1074_simming_clocked_panel.py"


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _load_m1074():
    spec = importlib.util.spec_from_file_location("m1074_panel", M1074_SCRIPT)
    if spec is None or spec.loader is None:
        raise RuntimeError("cannot load frozen clock harness")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def _set_env(panel) -> None:
    panel._set_helper_env()
    os.environ["EX043_OPPONENT_VERSION"] = (
        "v0.13.9+8a2a24b+NWL23.kwg+NWL23.klv2+"
        "cgp-bot-context-bound-m964+LEVEL5_PROBABILISTIC"
    )
    for key in ("MACONDO_BOT_SEED", "MACONDO_BOT_MASTER_SEED"):
        os.environ.pop(key, None)


def _seedless_pilot(panel) -> dict:
    if not PREFLIGHT.is_file() or not DIAGNOSTIC.is_file():
        raise RuntimeError("M1075 seedless helper preflight artifacts are required")
    preflight = json.loads(PREFLIGHT.read_text(encoding="utf-8"))
    diagnostic = json.loads(DIAGNOSTIC.read_text(encoding="utf-8"))
    if preflight.get("status") != "PASS" or len(preflight.get("cases", [])) < 4:
        raise RuntimeError("LEVEL5 seedless probe did not pass all four positions")
    if diagnostic.get("status") != "SEEDLESS_DIAGNOSTIC_ONLY":
        raise RuntimeError("exact-endgame diagnostic disposition is missing")
    if any(
        case.get("status") != "completed"
        or case.get("legal") is not True
        or len(case.get("metrics", [])) != 1
        or case["metrics"][0].get("context_error")
        for case in preflight["cases"]
    ):
        raise RuntimeError("LEVEL5 policy has an incomplete, capped, or illegal preflight result")
    spec = get_macondo_opponent("macondo-level5-prob")
    if spec.bot_code != "LEVEL5_PROBABILISTIC" or not spec.cgp_feasible:
        raise RuntimeError("registered Level 5 route is not CGP-feasible")
    helper = require_cgp_bot_helper(panel.MACONDO_DIR)
    if helper.resolve() != panel.HELPER.resolve():
        raise RuntimeError("helper resolver differs from the pinned M1074 helper")
    if not rust_engine_enabled():
        raise RuntimeError("current native Mitsake engine is unavailable")
    lexicon = get_cached_lexicon(default_lexicon_path())
    game = Game.new(lexicon, seed=0, endgame_mode="wespa_double")
    champion = panel._make_search_agent("champion", 10750001)
    move = champion.choose(game.public_view(0))
    game.apply(move)
    if game.turn != 1:
        raise RuntimeError("native champion failed seedless legal opening application")
    if champion.last_stats is None:
        raise RuntimeError("native champion did not emit decision telemetry")
    return {
        "experiment_id": ID,
        "status": "PASS",
        "purpose": "seedless runner/policy/native preflight; no registered game seed",
        "no_game_seed_used": True,
        "opponent_id": spec.opponent_id,
        "bot_code": spec.bot_code,
        "late_turn_cases": sum(c["bag_count"] == 0 for c in preflight["cases"]),
        "level5_cases": len(preflight["cases"]),
        "helper_metrics_and_legal_actions": True,
        "champion_seedless_legal_move": True,
        "champion_emitted_search_stats": True,
        "exact_simming_hold_preserved": True,
    }


def _source_paths(panel) -> list[Path]:
    paths = panel._source_files()
    paths.append(ROOT / "scripts" / "m1075_level5_feasibility_pair.py")
    paths.append(ROOT / "scripts" / "m1074_simming_clocked_panel.py")
    return sorted(set(paths))


def _freeze(panel, pilot: dict) -> dict:
    import scrabble_native

    assets = {}
    for rel in panel.PINNED:
        path = REPO / rel
        if not path.is_file() or _sha(path) != panel.PINNED[rel]:
            raise RuntimeError(f"pinned Macondo asset mismatch: {rel}")
        assets[rel] = {"sha256": _sha(path), "bytes": path.stat().st_size}
    source = {}
    for path in _source_paths(panel):
        rel = str(path.relative_to(REPO)).replace("\\", "/")
        source[rel] = {"sha256": _sha(path), "bytes": path.stat().st_size}
    native = Path(scrabble_native.__file__).resolve()
    source[str(native.relative_to(REPO)).replace("\\", "/")] = {
        "sha256": _sha(native), "bytes": native.stat().st_size
    }
    for rel, record in assets.items():
        source[rel] = record
    for path in sorted(p for p in panel.MACONDO_DIR.joinpath("data").rglob("*") if p.is_file()):
        rel = str(path.relative_to(REPO)).replace("\\", "/")
        source[rel] = {"sha256": _sha(path), "bytes": path.stat().st_size}
    prereg_rel = str(PREREG.relative_to(REPO)).replace("\\", "/")
    preflight_rel = str(PREFLIGHT.relative_to(REPO)).replace("\\", "/")
    return {
        "experiment_id": ID,
        "status": "FROZEN_AFTER_SEEDLESS_PREFLIGHT_BEFORE_GAMES",
        "git_head": subprocess.run(
            ["git", "rev-parse", "HEAD"], cwd=REPO, capture_output=True,
            text=True, check=True,
        ).stdout.strip(),
        "dirty_worktree": True,
        "seed": SEED,
        "clock_ms_per_side": CLOCK_MS,
        "preflight": preflight_rel,
        "preflight_sha256": _sha(PREFLIGHT),
        "diagnostic_sha256": _sha(DIAGNOSTIC),
        "preregistration": prereg_rel,
        "preregistration_sha256": _sha(PREREG),
        "pilot": pilot,
        "assets": source,
        "pinned_runtime_source": {
            str(p): {"sha256": _sha(p), "bytes": p.stat().st_size}
            for p in (
                Path(r"C:\GitHub\scrabble-wt-m964-helper-deadline\mitsake\cmd\macondo-cgp-bot-v0.13.9-context-bound\main.go"),
                Path(r"C:\Users\abdul\go\pkg\mod\github.com\domino14\macondo@v0.13.9\montecarlo\montecarlo.go"),
            )
        },
        "config": {
            "opponent": "Macondo v0.13.9 LEVEL5_PROBABILISTIC/macondo-level5-prob",
            "champion": "M1074 frozen native champion config",
            "seat_assignments": [0, 1],
            "cumulative_clock_ms_per_side": CLOCK_MS,
            "no_strength_claim": True,
            "simming_exact_proof_gate_unchanged": True,
        },
    }


def _mark_seed(status: str) -> None:
    text = LEDGER.read_text(encoding="utf-8")
    old = f"| {SEED} | 1 | {SEED} | RESERVED_NOT_INVOKED | M1075"
    new = f"| {SEED} | 1 | {SEED} | {status} | M1075"
    if text.count(old) == 1:
        LEDGER.write_text(text.replace(old, new, 1), encoding="utf-8")
    elif text.count(new) != 1:
        raise RuntimeError(f"M1075 seed row is not in expected state for {status}")


def _contains_hidden(value) -> bool:
    forbidden = {"opponent_rack", "bag_tiles", "hidden_rack", "future_state", "bag_order", "opponent_rack_tiles"}
    if isinstance(value, dict):
        return bool(forbidden.intersection(value)) or any(_contains_hidden(v) for v in value.values())
    if isinstance(value, list):
        return any(_contains_hidden(v) for v in value)
    return False


def run_pair(panel) -> None:
    if any(path.exists() for path in (GAMES, TURNS, SUMMARY)):
        raise RuntimeError("M1075 has durable outputs; invocation is one-shot")
    freeze = json.loads(FREEZE.read_text(encoding="utf-8"))
    if _sha(PREREG) != freeze["preregistration_sha256"]:
        raise RuntimeError("M1075 preregistration changed after freeze")
    if _sha(PREFLIGHT) != freeze["preflight_sha256"] or _sha(DIAGNOSTIC) != freeze["diagnostic_sha256"]:
        raise RuntimeError("M1075 seedless evidence changed after freeze")
    for rel, item in freeze["assets"].items():
        path = REPO / rel
        if not path.is_file() or path.stat().st_size != item["bytes"] or _sha(path) != item["sha256"]:
            raise RuntimeError(f"M1075 frozen source changed: {rel}")
    for path_text, item in freeze["pinned_runtime_source"].items():
        path = Path(path_text)
        if not path.is_file() or path.stat().st_size != item["bytes"] or _sha(path) != item["sha256"]:
            raise RuntimeError(f"M1075 pinned runtime source changed: {path_text}")
    _mark_seed("INVOKED_RETIRED")
    _set_env(panel)
    original_lookup = macondo_match.get_macondo_opponent
    level5 = original_lookup("macondo-level5-prob")
    macondo_match.get_macondo_opponent = lambda name: level5 if name == "macondo-elite" else original_lookup(name)
    game_rows = []
    try:
        with GAMES.open("x", encoding="utf-8") as game_stream, TURNS.open("x", encoding="utf-8") as turn_stream:
            for game_index in (0, 1):
                turn_rows = []

                def persist_turn(event):
                    row = {"experiment_id": ID, "opponent_id": level5.opponent_id, "seed": SEED, "game_index": game_index, **event}
                    turn_stream.write(json.dumps(row, sort_keys=True) + "\n")
                    turn_stream.flush()
                    os.fsync(turn_stream.fileno())
                    turn_rows.append(row)

                row = panel._play_game("champion", SEED, game_index, persist_turn)
                row["experiment_id"] = ID
                row["opponent_id"] = level5.opponent_id
                row.pop("turns", None)
                row["turn_event_count"] = len(turn_rows)
                row["turn_event_digest"] = hashlib.sha256(
                    "\n".join(json.dumps(e, sort_keys=True) for e in turn_rows).encode()
                ).hexdigest()
                game_stream.write(json.dumps(row, sort_keys=True) + "\n")
                game_stream.flush()
                os.fsync(game_stream.fileno())
                game_rows.append(row)
                print(json.dumps({"game_index": game_index, "search_seat": row["search_seat"], "result": row["result"], "end_reason": row["end_reason"]}, sort_keys=True), flush=True)
                if row.get("forfeit") is not None:
                    raise RuntimeError(f"feasibility game adjudicated by forfeit: {row['forfeit']}")
    finally:
        macondo_match.get_macondo_opponent = original_lookup

    turns = [json.loads(line) for line in TURNS.read_text(encoding="utf-8").splitlines() if line.strip()]
    checks = {
        "two_seat_swapped_games": len(game_rows) == 2 and [r["search_seat"] for r in game_rows] == [0, 1],
        "both_games_terminal": all(r.get("end_reason") and r.get("end_reason") != "turn_limit" for r in game_rows),
        "all_actions_applied": all(e.get("action_applied") is True for e in turns if e.get("event_type") == "completed_decision"),
        "no_decision_errors": all(e.get("event_type") != "decision_error" for e in turns),
        "all_search_turns_have_public_views": all(e.get("public_view_before") for e in turns if e.get("agent_id") == "search"),
        "trace_contains_no_hidden_state": not _contains_hidden(turns),
        "all_opponent_calls_have_metrics": all(
            (e.get("decision_provenance") or {}).get("helper_bestplay_metric_emitted") is True
            for e in turns if e.get("agent_id") == level5.opponent_id
        ),
    }
    for row in game_rows:
        events = [e for e in turns if e["game_index"] == row["game_index"]]
        checks[f"turn_digest_{row['game_index']}"] = (
            len(events) == row["turn_event_count"]
            and hashlib.sha256("\n".join(json.dumps(e, sort_keys=True) for e in events).encode()).hexdigest() == row["turn_event_digest"]
        )
        search_seat = row["search_seat"]
        used_search = sum(float(e.get("charged_ms", 0.0)) for e in events if int(e["player"]) == search_seat)
        used_opponent = sum(float(e.get("charged_ms", 0.0)) for e in events if int(e["player"]) != search_seat)
        checks[f"clock_reconciles_{row['game_index']}"] = (
            abs(used_search - row["clock_used_search_ms"]) < 0.1
            and abs(used_opponent - row["clock_used_macondo_ms"]) < 0.1
            and used_search < CLOCK_MS and used_opponent < CLOCK_MS
        )
    if not all(checks.values()):
        raise RuntimeError(f"M1075 feasibility integrity failed: {[k for k,v in checks.items() if not v]}")
    summary = {
        "experiment_id": ID,
        "status": "FEASIBILITY_PASS_NO_STRENGTH_INFERENCE",
        "seed": SEED,
        "games": 2,
        "opponent": level5.opponent_id,
        "checks": checks,
        "game_records": game_rows,
        "turn_trace": str(TURNS.relative_to(REPO)).replace("\\", "/"),
        "results_descriptive_only": True,
        "simming_remains_held": True,
        "large_panel_authorized": False,
    }
    SUMMARY.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    _mark_seed("CONSUMED")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    panel = _load_m1074()
    _set_env(panel)
    if args.pilot:
        pilot = _seedless_pilot(panel)
        pilot_path = EXP / f"{ID}_level5_runner_preflight.json"
        pilot_path.write_text(json.dumps(pilot, indent=2) + "\n", encoding="utf-8")
        FREEZE.write_text(json.dumps(_freeze(panel, pilot), indent=2) + "\n", encoding="utf-8")
        print(json.dumps(pilot, sort_keys=True), flush=True)
    else:
        run_pair(panel)


if __name__ == "__main__":
    main()
