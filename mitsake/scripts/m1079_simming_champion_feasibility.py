"""Seedless preflight and one seat-swapped Macondo SIMMING feasibility pair."""
from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
ID = "M1079"
SEED = 20301637
CLOCK_MS = 60_000.0
PREREG = EXP / f"{ID}_simming_champion_feasibility_preregistration.md"
PROBE = EXP / "M1077_simming_contract_probe.json"
M1074_PILOT = EXP / "M1074_seedless_runner_preflight.json"
M1074_FREEZE = EXP / "M1074_source_freeze.json"
PILOT = EXP / f"{ID}_seedless_preflight.json"
FREEZE = EXP / f"{ID}_source_freeze.json"
GAMES = EXP / f"{ID}_game_progress.jsonl"
TURNS = EXP / f"{ID}_turn_progress.jsonl"
SUMMARY = EXP / f"{ID}_feasibility_summary.json"
STOP = EXP / f"{ID}_integrity_stop.json"
LEDGER = REPO / "docs" / "plan" / "benchmark-seeds.md"
M1074_SCRIPT = ROOT / "scripts" / "m1074_simming_clocked_panel.py"


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _load_panel():
    spec = importlib.util.spec_from_file_location("m1074_panel_for_m1078", M1074_SCRIPT)
    if spec is None or spec.loader is None:
        raise RuntimeError("cannot load frozen M1074 actor-clock harness")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def _probe_checks(panel) -> dict:
    if not PROBE.is_file() or not M1074_PILOT.is_file() or not M1074_FREEZE.is_file():
        raise RuntimeError("M1077/M1074 seedless evidence is missing")
    probe = json.loads(PROBE.read_text(encoding="utf-8"))
    prior = json.loads(M1074_PILOT.read_text(encoding="utf-8"))
    if prior.get("status") != "PASS" or probe.get("bot_code") != "SIMMING_BOT":
        raise RuntimeError("pinned SIMMING or clock harness preflight did not pass")
    cases = {row["case"]: row for row in probe.get("cases", [])}
    cold = cases.get("cold_ordinary", {})
    late = cases.get("bag_empty_late", {})
    passed = cases.get("public_pass", {})
    cold_metric = cold.get("metric") or {}
    cold_rank1 = panel._rank1_from_details(cold_metric.get("details", ""))
    lexicon = panel.get_cached_lexicon(panel.default_lexicon_path())
    # The actual emitted ordinary action is stored separately as `lines`.
    cold_view = panel._preflight_views()["ordinary"][1]
    cold_board = panel._board_from_view(cold_view)
    late_view = panel._preflight_views()["bag_empty_play"][1]
    late_is_exact = int(late_view["bag_count"]) + int(late_view["opponent_rack_size"]) <= 7
    cold_matches = bool(cold.get("lines")) and panel._same_macondo_action(
        cold_board, lexicon, cold_rank1, cold["lines"][0]
    )
    checks = {
        "pinned_assets_verified": bool(panel._verify_assets()),
        "cold_ordinary_has_one_metric_legal_rank1_completed_work": (
            cold.get("metric_count") == 1 and cold_metric.get("context_error") == "context deadline exceeded"
            and (panel._iterations_from_details(cold_metric.get("details", "")) or 0) > 0
            and cold.get("legal") is True and cold_matches
        ),
        "late_exact_completed_uncapped_and_legal": (
            late.get("metric_count") == 1 and late_is_exact and late.get("bag_count") == 0
            and bool(late.get("metric")) and not late["metric"].get("context_error") and late.get("legal") is True
        ),
        "pass_completed_uncapped_and_legal": (
            passed.get("metric_count") == 1 and bool(passed.get("metric"))
            and not passed["metric"].get("context_error") and passed.get("legal") is True
            and passed.get("lines") == ["PASS"]
        ),
        "prior_actor_clock_and_exact_timeout_rules_passed": all(prior.get("checks", {}).values()),
    }
    if not all(checks.values()):
        raise RuntimeError(f"M1079 seedless SIMMING checks failed: {[k for k,v in checks.items() if not v]}")
    if not panel.rust_engine_enabled():
        raise RuntimeError("native Rust Mitsake engine unavailable")
    lex = panel.get_cached_lexicon(panel.default_lexicon_path())
    from scrabble_engine.game import Game
    game = Game.new(lex, seed=0, endgame_mode="wespa_double")
    agent = panel._make_search_agent("champion", 10780001)
    move = agent.choose(game.public_view(0))
    game.apply(move)
    if game.turn != 1 or agent.last_stats is None:
        raise RuntimeError("native champion seedless legal/telemetry smoke failed")
    checks["native_champion_legal_and_instrumented"] = True
    return {"experiment_id": ID, "status": "PASS", "seedless_only": True,
            "opponent": "macondo-v0.13.9-SIMMING_BOT", "clock_ms_per_side": CLOCK_MS,
            "probe_sha256": _sha(PROBE), "checks": checks,
            "probe_summary": {name: {"metric": row.get("metric"), "legal": row.get("legal"),
                                     "outer_wall_ms": row.get("outer_wall_ms"), "lines": row.get("lines")}
                              for name, row in cases.items()}}


def _source_paths(panel) -> list[Path]:
    paths = panel._source_files()
    paths.extend([Path(__file__).resolve(), M1074_SCRIPT, PROBE, M1074_PILOT, M1074_FREEZE, PREREG, PILOT])
    return sorted(set(paths))


def _make_freeze(panel, pilot: dict) -> dict:
    import scrabble_native
    native = Path(scrabble_native.__file__).resolve()
    files = {}
    for path in _source_paths(panel) + [native]:
        rel = str(path.relative_to(REPO)).replace("\\", "/")
        files[rel] = {"sha256": _sha(path), "bytes": path.stat().st_size}
    m1074 = json.loads(M1074_FREEZE.read_text(encoding="utf-8"))
    for rel, expected in panel.PINNED.items():
        path = REPO / rel
        if not path.is_file() or _sha(path) != expected:
            raise RuntimeError(f"M1074 pinned asset changed: {rel}")
        files[rel] = {"sha256": expected, "bytes": path.stat().st_size}
    for text, item in m1074.get("pinned_runtime_source", {}).items():
        path = Path(text)
        if not path.is_file() or _sha(path) != item["sha256"]:
            raise RuntimeError(f"pinned Macondo runtime source changed: {text}")
    return {"experiment_id": ID, "status": "FROZEN_AFTER_SEEDLESS_PREFLIGHT_BEFORE_GAMES",
            "git_head": subprocess.run(["git", "rev-parse", "HEAD"], cwd=REPO, capture_output=True,
                                        text=True, check=True).stdout.strip(),
            "seed": SEED, "clock_ms_per_side": CLOCK_MS, "pilot": pilot,
            "files": files, "pinned_runtime_source": m1074.get("pinned_runtime_source", {}),
            "worker_config": "Macondo helper 1; GOMAXPROCS=1; Mitsake search workers=1"}


def _set_seed_status(status: str) -> None:
    text = LEDGER.read_text(encoding="utf-8")
    old = f"| {SEED} | 1 | {SEED} | RESERVED_NOT_INVOKED | M1079"
    new = f"| {SEED} | 1 | {SEED} | {status} | M1079"
    if text.count(old) == 1:
        LEDGER.write_text(text.replace(old, new, 1), encoding="utf-8")
    elif text.count(new) != 1:
        raise RuntimeError(f"M1079 seed row not in expected state for {status}")


def _verify_freeze() -> dict:
    freeze = json.loads(FREEZE.read_text(encoding="utf-8"))
    if _sha(PREREG) != freeze["files"][str(PREREG.relative_to(REPO)).replace("\\", "/")]["sha256"]:
        raise RuntimeError("M1079 preregistration changed after freeze")
    if json.loads(PILOT.read_text(encoding="utf-8")).get("status") != "PASS":
        raise RuntimeError("M1079 seedless preflight missing or failed")
    for rel, item in freeze["files"].items():
        path = REPO / rel
        if not path.is_file() or path.stat().st_size != item["bytes"] or _sha(path) != item["sha256"]:
            raise RuntimeError(f"frozen M1079 input changed: {rel}")
    return freeze


def _contains_hidden(value) -> bool:
    forbidden = {"opponent_rack", "opponent_rack_tiles", "bag_tiles", "bag_order", "hidden_rack", "future_state", "actual_rack", "ordered_bag"}
    if isinstance(value, dict):
        return bool(forbidden.intersection(value)) or any(_contains_hidden(v) for v in value.values())
    if isinstance(value, list):
        return any(_contains_hidden(v) for v in value)
    return False


def _is_frozen_no_proof(event: dict) -> bool:
    provenance = event.get("decision_provenance") or {}
    mode = provenance.get("bestplay_mode")
    expected_reason = "exact_endgame_no_proven_result" if mode == "exact_endgame" else (
        "preendgame_no_proven_result" if mode == "preendgame" else None
    )
    return bool(
        event.get("event_type") == "decision_error"
        and expected_reason
        and event.get("forfeit_reason") == expected_reason
        and event.get("action_applied") is False
        and provenance.get("helper_context_error") == "context deadline exceeded"
        and provenance.get("helper_bestplay_metric_emitted") is True
        and provenance.get("fallback_reason") is None
    )


def run_pair(panel) -> None:
    if any(p.exists() for p in (GAMES, TURNS, SUMMARY, STOP)):
        raise RuntimeError("M1079 outputs exist; invocation is one-shot")
    freeze = _verify_freeze()
    _set_seed_status("INVOKED_RETIRED")
    panel._set_helper_env()
    os.environ.update({"SCRABBLE_ENGINE": "rust", "MITSAKE_SEARCH_PARALLEL_WORKERS": "1"})
    rows = []
    try:
        with GAMES.open("x", encoding="utf-8") as game_stream, TURNS.open("x", encoding="utf-8") as turn_stream:
            for game_index in (0, 1):
                persisted = []
                def persist(event):
                    rec = {"experiment_id": ID, "opponent_id": "macondo-elite", "seed": SEED,
                           "arm": "champion", "game_index": game_index, **event}
                    turn_stream.write(json.dumps(rec, sort_keys=True) + "\n")
                    turn_stream.flush()
                    os.fsync(turn_stream.fileno())
                    persisted.append(rec)
                row = panel._play_game("champion", SEED, game_index, persist)
                row.update({"experiment_id": ID, "opponent_id": "macondo-elite", "seed": SEED,
                            "arm": "champion", "game_index": game_index, "source_freeze_sha256": _sha(FREEZE)})
                row.pop("turns", None)
                row["turn_event_count"] = len(persisted)
                row["turn_event_digest"] = hashlib.sha256("\n".join(json.dumps(e, sort_keys=True) for e in persisted).encode()).hexdigest()
                game_stream.write(json.dumps(row, sort_keys=True) + "\n")
                game_stream.flush()
                os.fsync(game_stream.fileno())
                rows.append(row)
                print(json.dumps({"game_index": game_index, "search_seat": row["search_seat"],
                                  "result": row["result"], "end_reason": row["end_reason"],
                                  "forfeit": row.get("forfeit")}, sort_keys=True), flush=True)
                unexpected_errors = [e for e in persisted if e.get("event_type") == "decision_error" and not _is_frozen_no_proof(e)]
                if unexpected_errors:
                    raise RuntimeError("unclassified decision_error integrity stop")
    except Exception as exc:
        count = sum(1 for line in TURNS.read_text(encoding="utf-8").splitlines() if line.strip()) if TURNS.exists() else 0
        STOP.write_text(json.dumps({"experiment_id": ID, "status": "INTEGRITY_STOP_NO_INFERENCE",
                                    "games_durable": len(rows), "turn_events": count,
                                    "error_type": type(exc).__name__, "error": str(exc)[:1000],
                                    "seed_disposition": "INVOKED_RETIRED"}, indent=2) + "\n", encoding="utf-8")
        raise
    turns = [json.loads(line) for line in TURNS.read_text(encoding="utf-8").splitlines() if line.strip()]
    checks = {
        "two_seat_swapped_games": len(rows) == 2 and [r["search_seat"] for r in rows] == [0, 1],
        "terminal_or_frozen_clock_adjudicated": all(r.get("end_reason") and r["end_reason"] != "turn_limit" for r in rows),
        "all_completed_actions_applied_or_frozen_forfeit": all(
            e.get("action_applied") is True or e.get("forfeit_reason") is not None
            for e in turns if e.get("event_type") == "completed_decision"
        ),
        "all_decision_errors_are_frozen_no_proof_forfeits": all(
            e.get("event_type") != "decision_error" or _is_frozen_no_proof(e) for e in turns
        ),
        "search_views_public_and_present": all(e.get("public_view_before") for e in turns if e.get("agent_id") == "search"),
        "no_hidden_state": not _contains_hidden(turns),
        "all_macondo_calls_have_metric": all((e.get("decision_provenance") or {}).get("helper_bestplay_metric_emitted") is True for e in turns if e.get("agent_id") == "macondo-elite"),
    }
    for row in rows:
        events = [e for e in turns if e["game_index"] == row["game_index"]]
        digest = hashlib.sha256("\n".join(json.dumps(e, sort_keys=True) for e in events).encode()).hexdigest()
        search = int(row["search_seat"])
        used_search = sum(float(e.get("charged_ms", 0.0)) for e in events if int(e["player"]) == search)
        used_macondo = sum(float(e.get("charged_ms", 0.0)) for e in events if int(e["player"]) != search)
        checks[f"trace_digest_{row['game_index']}"] = len(events) == row["turn_event_count"] and digest == row["turn_event_digest"]
        checks[f"bilateral_clock_reconciles_{row['game_index']}"] = abs(used_search-row["clock_used_search_ms"]) < .1 and abs(used_macondo-row["clock_used_macondo_ms"]) < .1
    checks["no_operational_forfeit"] = all(r.get("forfeit") is None for r in rows)
    integrity_failed = [k for k, ok in checks.items() if not ok and k != "no_operational_forfeit"]
    if integrity_failed:
        stop = {"experiment_id": ID, "status": "INTEGRITY_STOP_NO_INFERENCE", "games_durable": len(rows),
                "turn_events": len(turns), "failed_checks": integrity_failed,
                "seed_disposition": "INVOKED_RETIRED"}
        STOP.write_text(json.dumps(stop, indent=2) + "\n", encoding="utf-8")
        SUMMARY.write_text(json.dumps({"experiment_id": ID, "status": stop["status"],
                                       "games_durable": len(rows), "failed_checks": integrity_failed}, indent=2) + "\n", encoding="utf-8")
        raise RuntimeError(f"M1079 integrity audit failed: {integrity_failed}")
    summary = {"experiment_id": ID, "status": "FEASIBILITY_PASS_NO_STRENGTH_INFERENCE" if all(checks.values()) else "FEASIBILITY_FAIL_NO_STRENGTH_INFERENCE",
               "seed": SEED, "games": len(rows), "opponent": "macondo-v0.13.9-SIMMING_BOT",
               "checks": checks, "game_records": rows, "turn_trace": str(TURNS.relative_to(REPO)).replace("\\", "/"),
               "frozen_exact_no_proof_adjudications": sum(_is_frozen_no_proof(e) for e in turns),
               "results_descriptive_only": True, "m1038": "RESERVED_NOT_INVOKED preserved"}
    SUMMARY.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    if len(rows) == 2 and all(checks[k] for k in checks if k != "no_operational_forfeit"):
        _set_seed_status("CONSUMED")
    print(json.dumps({"experiment_id": ID, "status": summary["status"], "games": len(rows),
                      "failed_checks": [k for k,v in checks.items() if not v]}, sort_keys=True), flush=True)


def main() -> None:
    panel = _load_panel()
    panel._set_helper_env()
    if len(sys.argv) == 2 and sys.argv[1] == "--pilot":
        pilot = _probe_checks(panel)
        PILOT.write_text(json.dumps(pilot, indent=2) + "\n", encoding="utf-8")
        FREEZE.write_text(json.dumps(_make_freeze(panel, pilot), indent=2) + "\n", encoding="utf-8")
        print(json.dumps({"status": pilot["status"], "checks": pilot["checks"]}, sort_keys=True), flush=True)
    elif len(sys.argv) == 1:
        run_pair(panel)
    else:
        raise SystemExit("usage: m1078_simming_champion_feasibility.py [--pilot]")


if __name__ == "__main__":
    main()
