"""One corrected M1098 phase-aware Macondo SIMMING feasibility pair."""
from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import re
import sys
import time
from dataclasses import replace
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
ID = "M1098"
SEED = 20301826
CLOCK_MS = 60_000.0
PREREG = EXP / "M1098_simming_phase_reserve_pair_preregistration.md"
PILOT = EXP / "M1098_phase_pair_preflight.json"
FREEZE = EXP / "M1098_phase_pair_source_freeze.json"
GAMES = EXP / "M1098_phase_pair_game_progress.jsonl"
TURNS = EXP / "M1098_phase_pair_turn_progress.jsonl"
SUMMARY = EXP / "M1098_phase_pair_summary.json"
STOP = EXP / "M1098_phase_pair_integrity_stop.json"
LEDGER = REPO / "docs" / "plan" / "benchmark-seeds.md"
PANEL_SCRIPT = ROOT / "scripts" / "m1074_simming_clocked_panel.py"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_panel():
    spec = importlib.util.spec_from_file_location("m1097_m1074_clock_harness", PANEL_SCRIPT)
    if spec is None or spec.loader is None:
        raise RuntimeError("cannot load the pinned actor-clock harness")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


panel = load_panel()


def cap_for(remaining_ms: float, exact: bool) -> float:
    remaining = max(0.0, remaining_ms / 1000.0)
    if exact:
        return min(20.0, max(0.0, remaining - 15.0))
    return min(2.5, max(0.0, remaining - 0.5))


class M1098ClockedAgent(panel._ClockedAgent):
    @property
    def last_turn_provenance(self):
        return getattr(self, "_m1097_provenance", None) or super().last_turn_provenance

    def _call_static_fallback(self, view):
        agent = self.agent
        while hasattr(agent, "_agent"):
            agent = agent._agent
        original_spec = agent._spec
        original_wall, original_errors = agent._bestplay_wall_ms, agent._bestplay_context_errors
        fallback_wall: list[float] = []
        fallback_errors: list[str] = []
        agent._spec = replace(original_spec, bot_code="SIMMING_BOT_NO_EG")
        agent._bestplay_wall_ms = fallback_wall
        agent._bestplay_context_errors = fallback_errors
        os.environ["MACONDO_BOT_DECISION_TIMEOUT_SEC"] = "2.5"
        os.environ["MACONDO_CGP_BOT_TIMEOUT_SIM"] = "10"
        started = time.perf_counter()
        try:
            move = self.agent.choose(view)
            fallback_prov = dict(agent.last_turn_provenance or {})
        finally:
            fallback_outer_ms = (time.perf_counter() - started) * 1000.0
            agent._spec = original_spec
            agent._bestplay_wall_ms = original_wall
            agent._bestplay_context_errors = original_errors
        return move, fallback_prov, fallback_outer_ms

    def choose(self, view):
        # The wrapper is also used for Mitsake's own agent; its normal clock path stays frozen.
        agent = self.agent
        while hasattr(agent, "_agent"):
            agent = agent._agent
        if not hasattr(agent, "_game") or not hasattr(agent, "_spec"):
            return super().choose(view)
        before_ms = self.state["remaining"][self.player]
        game = agent._game
        other = 1 - game.turn
        exact = len(game.bag) + len(game.racks[other]) <= 7
        cap = cap_for(before_ms, exact)
        if not exact:
            os.environ["MACONDO_BOT_DECISION_TIMEOUT_SEC"] = str(cap)
            os.environ["MACONDO_CGP_BOT_TIMEOUT_SIM"] = str(max(10, int(cap + 8)))
            move = super().choose(view)
            prov = dict(agent.last_turn_provenance or {})
            self._m1097_provenance = {"phase": "ordinary_simming", "simming": prov}
            self.last_charge.update({
                "phase_policy": "ordinary_completed_work_or_deadline_best_so_far",
                "phase_cap_seconds": cap,
                "macondo_metric_emitted": prov.get("helper_bestplay_metric_emitted"),
                "macondo_helper_elapsed_ms": prov.get("helper_bestplay_elapsed_ms"),
                "macondo_context_error": prov.get("helper_context_error"),
            })
            return move
        if exact and cap < 0.05:
            started = time.perf_counter()
            move, fallback_prov, fallback_ms = self._call_static_fallback(view)
            total_ms = (time.perf_counter() - started) * 1000.0
            self._charge_phase(total_ms, before_ms, "static_legal_fallback_no_exact_budget", cap, None, fallback_prov, fallback_ms, move)
            return move

        os.environ["MACONDO_BOT_DECISION_TIMEOUT_SEC"] = str(cap)
        os.environ["MACONDO_CGP_BOT_TIMEOUT_SIM"] = str(max(10, int(cap + 8)))
        started = time.perf_counter()
        move = self.agent.choose(view)
        first_outer_ms = (time.perf_counter() - started) * 1000.0
        first_prov = dict(agent.last_turn_provenance or {})
        context_cancelled = first_prov.get("helper_context_error") == "context deadline exceeded"
        if exact and context_cancelled:
            fallback_started = time.perf_counter()
            fallback_move, fallback_prov, fallback_ms = self._call_static_fallback(view)
            total_ms = (time.perf_counter() - started) * 1000.0
            self._m1097_provenance = {
                "phase": "exact_timeout_static_fallback", "exact_attempt": first_prov,
                "fallback": fallback_prov, "fallback_policy": "SIMMING_BOT_NO_EG_static_legal_best",
            }
            self._charge_phase(total_ms, before_ms, "exact_timeout_static_legal_fallback", cap,
                               first_prov, fallback_prov, fallback_ms, fallback_move)
            return fallback_move

        total_ms = first_outer_ms
        self._m1097_provenance = {"phase": "exact_proof" if exact else "ordinary_simming", "exact_attempt": first_prov}
        self._charge_phase(total_ms, before_ms, "exact_uncancelled_proof" if exact else "ordinary_completed_or_best_so_far",
                           cap, first_prov, None, 0.0, move)
        if exact and context_cancelled:
            raise panel._PanelForfeit(self.player, "exact_timeout_without_fallback", total_ms, move)
        return move

    def _charge_phase(self, elapsed_ms, before_ms, policy, cap, exact_prov, fallback_prov, fallback_ms, move):
        self.state["used"][self.player] += elapsed_ms
        after = max(0.0, before_ms - elapsed_ms)
        self.state["remaining"][self.player] = after
        self.last_charge = {
            "clock_before_ms": before_ms, "clock_after_ms": after, "charged_ms": elapsed_ms,
            "phase_policy": policy, "phase_cap_seconds": cap,
            "exact_context_error": (exact_prov or {}).get("helper_context_error"),
            "exact_helper_elapsed_ms": (exact_prov or {}).get("helper_bestplay_elapsed_ms"),
            "fallback_outer_wall_ms": fallback_ms,
            "fallback_policy": "SIMMING_BOT_NO_EG_static_legal_best" if fallback_prov is not None else None,
            "fallback_helper_elapsed_ms": (fallback_prov or {}).get("helper_bestplay_elapsed_ms"),
            "fallback_helper_context_error": (fallback_prov or {}).get("helper_context_error"),
            "macondo_metric_emitted": (exact_prov or fallback_prov or {}).get("helper_bestplay_metric_emitted"),
            "macondo_helper_elapsed_ms": (exact_prov or fallback_prov or {}).get("helper_bestplay_elapsed_ms"),
        }
        if elapsed_ms >= before_ms:
            self.last_charge.update({"forfeit_reason": "cumulative_game_clock", "selected_move_not_applied": str(move)})
            raise panel._PanelForfeit(self.player, "cumulative_game_clock", elapsed_ms, move)


def _hidden(value) -> bool:
    forbidden = {"opponent_rack", "opponent_rack_tiles", "bag_tiles", "bag_order", "hidden_rack", "future_state", "actual_rack", "ordered_bag"}
    if isinstance(value, dict):
        return bool(forbidden.intersection(value)) or any(_hidden(v) for v in value.values())
    if isinstance(value, list):
        return any(_hidden(v) for v in value)
    return False


def _replay_game(row: dict, events: list[dict]) -> tuple[bool, str | None]:
    from scrabble_engine.game import Game
    from scrabble_engine.lexicon import get_cached_lexicon, default_lexicon_path
    from scrabble_engine.macondo_move import parse_macondo_play_line
    from scrabble_engine.moves import notation
    lexicon = get_cached_lexicon(default_lexicon_path())
    game = Game.new(lexicon, seed=SEED)
    for event in events:
        if event.get("event_type") == "decision_error":
            if event.get("action_applied") is not False:
                return False, "error event applied an action"
            break
        if event.get("event_type") != "completed_decision" or event.get("action_applied") is not True:
            continue
        board_before = ["".join("." if tile is None else tile.token() for tile in line) for line in game.board.grid]
        if event.get("board_before") != board_before or event.get("scores_before") != game.scores or event.get("bag_count_before") != len(game.bag):
            return False, f"turn {event.get('turn_index')} pre-state mismatch"
        try:
            move = parse_macondo_play_line(game.board, event["move_notation"], lexicon)
            legal_move, legal = panel._legal_macondo_action(game.board, tuple(game.racks[game.turn]), lexicon, len(game.bag), event["move_notation"])
            if not legal or move != legal_move:
                return False, f"turn {event.get('turn_index')} action legality mismatch"
            game.apply(move)
        except Exception as exc:
            return False, f"turn {event.get('turn_index')} replay error: {type(exc).__name__}: {exc}"
        board_after = ["".join("." if tile is None else tile.token() for tile in line) for line in game.board.grid]
        if event.get("board_after") != board_after or event.get("scores_after") != game.scores or event.get("bag_count_after") != len(game.bag):
            return False, f"turn {event.get('turn_index')} post-state mismatch"
    return True, None


def _seed_row(status: str) -> None:
    text = LEDGER.read_text(encoding="utf-8")
    row_re = re.compile(rf"^\| {SEED} \| 1 \| {SEED} \| ([A-Z_]+) \| M1098 .*$", re.M)
    match = row_re.search(text)
    if not match or match.group(1) not in ({"RESERVED_NOT_INVOKED", "INVOKED_RETIRED", "CONSUMED"}):
        raise RuntimeError(f"M1098 seed ledger row missing or has unexpected state for {status}")
    if match.group(1) == status:
        return
    LEDGER.write_text(text[:match.start(1)] + status + text[match.end(1):], encoding="utf-8")


def _source_files() -> list[Path]:
    return [Path(__file__), PANEL_SCRIPT, REPO / "mitsake" / "scrabble_engine" / "macondo_match.py",
            REPO / "mitsake" / "scrabble_engine" / "macondo_client.py",
            REPO / "mitsake" / "scrabble_engine" / "macondo_opponents.py", PREREG,
            EXP / "M1097_phase_fallback_policy_addendum.md",
            EXP / "M1097_phase_pair_integrity_stop.json",
            EXP / "M1097_phase_pair_summary.json",
            EXP / "M1097_phase_pair_game_progress.jsonl",
            EXP / "M1097_phase_pair_turn_progress.jsonl",
            REPO / "mitsake" / "scripts" / "m1097_simming_phase_reserve_pair.py",
            EXP / "M1097_simming_phase_reserve_seedless.json",
            EXP / "M1097_simming_phase_reserve_stage2.json",
            EXP / "M1097_simming_phase_reserve_stage3.json",
            EXP / "M1097_simming_phase_reserve_stage3_preregistration.md"]


def preflight() -> dict:
    panel._set_helper_env()
    for path in (GAMES, TURNS, SUMMARY, STOP):
        if path.exists():
            raise RuntimeError(f"M1098 output exists; no invocation allowed: {path.name}")
    if not PREREG.is_file() or not (EXP / "M1097_phase_fallback_policy_addendum.md").is_file():
        raise RuntimeError("M1098 pair preregistration or inherited M1097 policy addendum missing")
    failed_prior = json.loads((EXP / "M1097_phase_pair_integrity_stop.json").read_text(encoding="utf-8"))
    if failed_prior.get("status") != "INTEGRITY_STOP_NO_INFERENCE":
        raise RuntimeError("M1097 retired runner stop is missing")
    assets = panel._verify_assets()
    stage1 = json.loads((EXP / "M1097_simming_phase_reserve_seedless.json").read_text(encoding="utf-8"))
    stage2 = json.loads((EXP / "M1097_simming_phase_reserve_stage2.json").read_text(encoding="utf-8"))
    stage3 = json.loads((EXP / "M1097_simming_phase_reserve_stage3.json").read_text(encoding="utf-8"))
    stage3_case = stage3["cases"][0]
    fallback_rows = [x for x in stage1["cases"] if x["name"].endswith("fallback")]
    ledger_text = LEDGER.read_text(encoding="utf-8")
    seed_rows = re.findall(rf"^\| {SEED} \| 1 \| {SEED} \| ([A-Z_]+) \| M1098 .*$", ledger_text, re.M)
    checks = {
        "pinned_assets_resolve": bool(assets),
        "ordinary_positive_completed_work_legal": stage1["checks"]["ordinary_control_legal_completed_work"],
        "stage1_and_stage2_static_fallbacks_legal": len(fallback_rows) == 2 and all(x.get("legal") is True and x.get("metric_count") == 1 for x in fallback_rows),
        "stage2_exact_proof_legal": stage2["checks"]["at_least_one_exact_proof"] and stage2["cases"][0].get("legal") is True,
        "difficult_exact_proof_within_20s": stage3["status"] == "PASS" and stage3_case["metric"]["bestplay_elapsed_ns"] <= 20_000_000_000,
        "fresh_seed_reserved_once_not_invoked": seed_rows == ["RESERVED_NOT_INVOKED"],
        "supported_dynamic_caps": cap_for(60_000, True) == 20.0 and cap_for(60_000, False) == 2.5 and cap_for(15_000, True) == 0,
        "native_search_available": panel.rust_engine_enabled(),
        "end_to_end_wrapper_unwrap_and_static_fallback": _synthetic_wrapper_fallback_check(),
        "m1038_seed_hold_present": "20301475" in ledger_text and "20301514 | RESERVED_NOT_INVOKED | M-1038" in ledger_text,
    }
    if not all(checks.values()):
        raise RuntimeError(f"M1098 preflight failed: {[k for k,v in checks.items() if not v]}")
    files = {}
    for path in _source_files():
        files[str(path.relative_to(REPO)).replace("\\", "/")] = {"sha256": sha(path), "bytes": path.stat().st_size}
    for rel, item in assets.items():
        files[rel] = item
    for rel in (".tools/macondo-cgp-bot-v0.13.9-context-bound-m964.exe", ".tools/macondo-v0.13.9-localdata/macondo.exe"):
        path = REPO / rel
        files[rel] = {"sha256": sha(path), "bytes": path.stat().st_size}
    freeze = {"experiment_id": ID, "seed": SEED, "files": files, "clock_ms_per_side": CLOCK_MS,
              "exact_cap_seconds": 20, "exact_reserve_seconds": 15, "ordinary_cap_seconds": 2.5,
              "fallback": "SIMMING_BOT_NO_EG static legal best"}
    FREEZE.write_text(json.dumps(freeze, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    pilot = {"experiment_id": ID, "status": "PASS", "seedless_only": True, "checks": checks,
             "assets": assets, "source_freeze_sha256": sha(FREEZE), "profile": freeze["fallback"]}
    PILOT.write_text(json.dumps(pilot, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return pilot


def _synthetic_wrapper_fallback_check() -> bool:
    from scrabble_engine.macondo_opponents import get_macondo_opponent

    class FakeGame:
        turn = 0
        bag = []
        racks = [list("ABCDEFG"), list("HIJKLMN")]

    class FakeAgent:
        def __init__(self):
            self._game = FakeGame()
            self._spec = get_macondo_opponent("macondo-elite")
            self._bestplay_wall_ms = []
            self._bestplay_context_errors = []
            self.last_turn_provenance = None

        def choose(self, _view):
            if self._spec.bot_code == "SIMMING_BOT":
                self.last_turn_provenance = {"helper_context_error": "context deadline exceeded",
                                             "helper_bestplay_metric_emitted": True,
                                             "helper_bestplay_elapsed_ms": 20_000.0}
                return "cancelled-exact-action"
            self.last_turn_provenance = {"helper_context_error": "",
                                         "helper_bestplay_metric_emitted": True,
                                         "helper_bestplay_elapsed_ms": 1.0,
                                         "effective_bot_code": "SIMMING_BOT_NO_EG"}
            return "legal-static-fallback"

    clock = {"remaining": [60_000.0, 60_000.0], "used": [0.0, 0.0], "forfeit": None, "events": []}
    sink: list[float] = []
    wrapped = panel.macondo_match._EndToEndDecisionWallAgent(FakeAgent(), sink)
    agent = M1098ClockedAgent(wrapped, 0, clock)
    selected = agent.choose(None)
    return (selected == "legal-static-fallback" and len(sink) == 2
            and agent.last_charge.get("phase_policy") == "exact_timeout_static_legal_fallback"
            and agent.last_charge.get("phase_cap_seconds") == 20.0
            and 0 < agent.last_charge.get("clock_after_ms", 0) < 60_000)


def verify_freeze() -> None:
    freeze = json.loads(FREEZE.read_text(encoding="utf-8"))
    if freeze.get("seed") != SEED:
        raise RuntimeError("M1098 seed freeze mismatch")
    for rel, item in freeze["files"].items():
        path = REPO / rel
        if not path.is_file() or path.stat().st_size != item["bytes"] or sha(path) != item["sha256"]:
            raise RuntimeError(f"M1098 frozen input changed: {rel}")
    if json.loads(PILOT.read_text(encoding="utf-8")).get("status") != "PASS":
        raise RuntimeError("M1098 seedless preflight is not PASS")


def run_pair() -> dict:
    verify_freeze()
    if any(path.exists() for path in (GAMES, TURNS, SUMMARY, STOP)):
        raise RuntimeError("M1098 invocation is one-shot; durable outputs already exist")
    _seed_row("INVOKED_RETIRED")
    panel._set_helper_env()
    panel._ClockedAgent = M1098ClockedAgent
    rows = []
    try:
        with GAMES.open("x", encoding="utf-8") as game_stream, TURNS.open("x", encoding="utf-8") as turn_stream:
            for game_index in (0, 1):
                events = []
                def persist(event):
                    row = {"experiment_id": ID, "opponent_id": "macondo-simming-phase-aware", "seed": SEED,
                           "arm": "champion", "game_index": game_index, **event}
                    turn_stream.write(json.dumps(row, sort_keys=True) + "\n")
                    turn_stream.flush()
                    os.fsync(turn_stream.fileno())
                    events.append(row)
                game = panel._play_game("champion", SEED, game_index, persist)
                game.update({"experiment_id": ID, "opponent_id": "macondo-simming-phase-aware", "seed": SEED,
                             "arm": "champion", "game_index": game_index,
                             "turn_event_count": len(events),
                             "turn_event_digest": hashlib.sha256("\n".join(json.dumps(e, sort_keys=True) for e in events).encode()).hexdigest(),
                             "source_freeze_sha256": sha(FREEZE)})
                game.pop("turns", None)
                game_stream.write(json.dumps(game, sort_keys=True) + "\n")
                game_stream.flush()
                os.fsync(game_stream.fileno())
                rows.append(game)
                print(json.dumps({"game_index": game_index, "search_seat": game["search_seat"],
                                  "result": game["result"], "forfeit": game.get("forfeit"),
                                  "macondo_clock_ms": game.get("clock_used_macondo_ms")}, sort_keys=True), flush=True)
    except Exception as exc:
        count = sum(1 for line in TURNS.read_text(encoding="utf-8").splitlines() if line.strip()) if TURNS.exists() else 0
        STOP.write_text(json.dumps({"experiment_id": ID, "status": "INTEGRITY_STOP_NO_INFERENCE",
                                    "games_durable": len(rows), "turn_events": count,
                                    "error_type": type(exc).__name__, "error": str(exc)[:1000],
                                    "seed_disposition": "INVOKED_RETIRED"}, indent=2) + "\n", encoding="utf-8")
        raise
    turns = [json.loads(x) for x in TURNS.read_text(encoding="utf-8").splitlines() if x.strip()]
    checks = {
        "two_seat_swapped_games": len(rows) == 2 and [r.get("search_seat") for r in rows] == [0, 1],
        "terminal_games": all(r.get("end_reason") and r["end_reason"] != "turn_limit" for r in rows),
        "public_search_views_present": all(e.get("public_view_before") for e in turns if e.get("agent_id") == "search"),
        "no_hidden_state_in_trace": not _hidden(turns),
        "all_macondo_calls_have_metric_or_static_fallback": all(e.get("macondo_metric_emitted") is True or e.get("phase_policy") == "static_legal_fallback_no_exact_budget" for e in turns if e.get("agent_id") == "macondo-elite"),
        "all_decisions_applied_or_explicit_forfeit": all(e.get("action_applied") is True or e.get("forfeit_reason") for e in turns if e.get("event_type") == "completed_decision"),
        "trace_digests": all(sum(1 for e in turns if e["game_index"] == r["game_index"]) == r["turn_event_count"] and hashlib.sha256("\n".join(json.dumps(e, sort_keys=True) for e in turns if e["game_index"] == r["game_index"]).encode()).hexdigest() == r["turn_event_digest"] for r in rows),
    }
    for row in rows:
        events = [e for e in turns if e["game_index"] == row["game_index"]]
        replay_ok, replay_error = _replay_game(row, events)
        checks[f"legal_full_game_replay_{row['game_index']}"] = replay_ok
        if not replay_ok:
            checks[f"legal_full_game_replay_error_{row['game_index']}"] = replay_error
        search = int(row["search_seat"])
        sums = [sum(float(e.get("charged_ms", 0)) for e in events if int(e["player"]) == side) for side in (search, 1-search)]
        checks[f"clock_reconciles_{row['game_index']}"] = all(abs(sums[i]-float(row[k])) < .1 for i,k in enumerate(("clock_used_search_ms","clock_used_macondo_ms")))
        checks[f"both_clocks_within_60s_{row['game_index']}"] = sums[0] < CLOCK_MS and sums[1] < CLOCK_MS
    if not all(checks.values()):
        artifact = {"experiment_id": ID, "status": "INTEGRITY_STOP_NO_INFERENCE", "checks": checks, "games": rows}
        STOP.write_text(json.dumps(artifact, indent=2) + "\n", encoding="utf-8")
        SUMMARY.write_text(json.dumps(artifact, indent=2) + "\n", encoding="utf-8")
        raise RuntimeError(f"M1098 post-run integrity failed: {[k for k,v in checks.items() if not v]}")
    summary = {"experiment_id": ID, "status": "FEASIBILITY_PASS_NO_STRENGTH_INFERENCE" if all(r.get("forfeit") is None for r in rows) else "FEASIBILITY_FAIL_NO_STRENGTH_INFERENCE",
               "seed": SEED, "games": len(rows), "opponent": "v0.13.9 SIMMING_BOT phase-aware cap/fallback",
               "checks": checks, "game_records": rows, "turn_trace": str(TURNS.relative_to(REPO)).replace("\\", "/"),
               "w_d_l": {k: sum(r.get("result") == k for r in rows) for k in ("W","D","L")},
               "macondo_exact_proofs": sum(e.get("phase_policy") == "exact_uncancelled_proof" for e in turns),
               "macondo_static_fallbacks": sum("static_legal_fallback" in str(e.get("phase_policy")) or e.get("phase_policy") == "exact_timeout_static_legal_fallback" for e in turns),
               "charged_wall_ms_by_side": [{"game":r["game_index"],"search":r["clock_used_search_ms"],"macondo":r["clock_used_macondo_ms"]} for r in rows],
               "m1038":"held and unchanged", "strength_inference":False}
    SUMMARY.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    _seed_row("CONSUMED")
    return summary


def main() -> int:
    if "--preflight" in sys.argv:
        pilot = preflight()
        print(json.dumps(pilot, indent=2))
        return 0
    summary = run_pair()
    print(json.dumps({"experiment_id": ID, "status": summary["status"], "w_d_l": summary["w_d_l"],
                      "exact_proofs": summary["macondo_exact_proofs"], "fallbacks": summary["macondo_static_fallbacks"]}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
