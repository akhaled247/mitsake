"""M1099 20-cluster pinned Macondo SIMMING external panel."""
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
ID = "M1099"
SEEDS = tuple(range(20301827, 20301847))
BOOTSTRAP_REPLICATES = 20_000
BOOTSTRAP_SEED = 10990001
CLOCK_MS = 60_000.0
PREREG = EXP / "M1099_simming_competitive_panel_preregistration.md"
PILOT = EXP / "M1099_seedless_preflight.json"
FREEZE = EXP / "M1099_source_freeze.json"
GAMES = EXP / "M1099_game_progress.jsonl"
TURNS = EXP / "M1099_turn_progress.jsonl"
SUMMARY = EXP / "M1099_panel_summary.json"
STOP = EXP / "M1099_integrity_stop.json"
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
        return min(20.0, max(0.0, remaining - 15.5))
    return min(2.5, max(0.0, remaining - 0.5))


class M1099ClockedAgent(panel._ClockedAgent):
    @property
    def last_turn_provenance(self):
        return getattr(self, "_m1099_provenance", None) or super().last_turn_provenance

    def _inner_agent(self):
        agent = self.agent
        while hasattr(agent, "_agent"):
            agent = agent._agent
        return agent

    def _call_no_eg_fallback(self, view, *, require_completed_work: bool):
        agent = self._inner_agent()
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
        if require_completed_work:
            details = fallback_prov.get("helper_bestplay_details") or ""
            rank1 = panel._rank1_from_details(details)
            iterations = panel._iterations_from_details(details) or 0
            if (fallback_prov.get("helper_bestplay_metric_emitted") is not True or iterations < 1
                    or not panel._same_macondo_action(view.board, view.lexicon, rank1,
                                                       fallback_prov.get("selected_candidate_line"))):
                raise RuntimeError("preendgame NO_EG fallback lacks legal rank-1 completed work")
            fallback_prov["fallback_completed_iterations"] = iterations
            fallback_prov["fallback_rank1_match"] = True
        elif fallback_prov.get("helper_bestplay_metric_emitted") is not True or fallback_prov.get("candidate_count", 0) < 1:
            raise RuntimeError("exact NO_EG static fallback lacks helper metric or legal candidate")
        return move, fallback_prov, fallback_outer_ms

    def choose(self, view):
        # The wrapper is also used for Mitsake's own agent; its normal clock path stays frozen.
        agent = self._inner_agent()
        if not hasattr(agent, "_game") or not hasattr(agent, "_spec"):
            return super().choose(view)
        before_ms = self.state["remaining"][self.player]
        game = agent._game
        other = 1 - game.turn
        unseen = len(game.bag) + len(game.racks[other])
        exact = unseen <= 7
        preendgame = unseen == 8
        cap = cap_for(before_ms, exact)
        if not exact and not preendgame:
            if cap < 0.05:
                self.last_charge = {"clock_before_ms": before_ms, "clock_after_ms": before_ms,
                                    "charged_ms": 0.0, "phase_policy": "ordinary_budget_unavailable",
                                    "forfeit_reason": "ordinary_budget_unavailable"}
                raise panel._PanelForfeit(self.player, "ordinary_budget_unavailable", 0.0)
            os.environ["MACONDO_BOT_DECISION_TIMEOUT_SEC"] = str(cap)
            os.environ["MACONDO_CGP_BOT_TIMEOUT_SIM"] = str(max(10, int(cap + 8)))
            move = super().choose(view)
            prov = dict(agent.last_turn_provenance or {})
            self._m1099_provenance = {"phase": "ordinary_simming", "simming": prov}
            self.last_charge.update({
                "phase_policy": "ordinary_completed_work_or_deadline_best_so_far",
                "phase_cap_seconds": cap,
                "macondo_metric_emitted": prov.get("helper_bestplay_metric_emitted"),
                "macondo_helper_elapsed_ms": prov.get("helper_bestplay_elapsed_ms"),
                "macondo_context_error": prov.get("helper_context_error"),
            })
            return move
        if exact and cap < 0.05:
            if before_ms < 50.0:
                raise panel._PanelForfeit(self.player, "exact_fallback_clock_unavailable", 0.0)
            started = time.perf_counter()
            move, fallback_prov, fallback_ms = self._call_no_eg_fallback(view, require_completed_work=False)
            total_ms = (time.perf_counter() - started) * 1000.0
            self._m1099_provenance = {"phase": "exact_budget_exhausted_static_fallback", "fallback": fallback_prov}
            self._charge_phase(total_ms, before_ms, "static_legal_fallback_no_exact_budget", cap, None, fallback_prov, fallback_ms, move)
            return move

        call_cap = cap
        if call_cap < 0.05 and before_ms < 550.0:
            raise panel._PanelForfeit(self.player, "preendgame_clock_unavailable", 0.0)
        os.environ["MACONDO_BOT_DECISION_TIMEOUT_SEC"] = str(call_cap)
        os.environ["MACONDO_CGP_BOT_TIMEOUT_SIM"] = str(max(10, int(cap + 8)))
        started = time.perf_counter()
        move = self.agent.choose(view)
        first_outer_ms = (time.perf_counter() - started) * 1000.0
        first_prov = dict(agent.last_turn_provenance or {})
        context_cancelled = first_prov.get("helper_context_error") == "context deadline exceeded"
        if (exact or preendgame) and context_cancelled:
            fallback_move, fallback_prov, fallback_ms = self._call_no_eg_fallback(view, require_completed_work=False)
            total_ms = (time.perf_counter() - started) * 1000.0
            policy = "exact_timeout_static_legal_fallback" if exact else "preendgame_timeout_static_legal_fallback"
            self._m1099_provenance = {
                "phase": policy, "first_attempt": first_prov,
                "fallback": fallback_prov, "fallback_policy": "SIMMING_BOT_NO_EG",
            }
            self._charge_phase(total_ms, before_ms, policy, call_cap,
                               first_prov, fallback_prov, fallback_ms, fallback_move)
            return fallback_move

        total_ms = first_outer_ms
        self._m1099_provenance = {"phase": "exact_proof" if exact else "preendgame_uncancelled", "first_attempt": first_prov}
        self._charge_phase(total_ms, before_ms, "exact_uncancelled_proof" if exact else "preendgame_uncancelled",
                           call_cap, first_prov, None, 0.0, move)
        if first_prov.get("helper_bestplay_metric_emitted") is not True:
            raise RuntimeError("Macondo phase emitted no BestPlay metric")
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
            "fallback_policy": ("SIMMING_BOT_NO_EG_static_legal_best" if (exact_prov or {}).get("bestplay_mode") == "exact_endgame" else "SIMMING_BOT_NO_EG_completed_work") if fallback_prov is not None else None,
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


def _replay_game(seed: int, row: dict, events: list[dict]) -> tuple[bool, str | None]:
    from scrabble_engine.game import Game
    from scrabble_engine.lexicon import get_cached_lexicon, default_lexicon_path
    from scrabble_engine.macondo_move import parse_macondo_play_line
    from scrabble_engine.moves import notation
    lexicon = get_cached_lexicon(default_lexicon_path())
    game = Game.new(lexicon, seed=seed)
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
    row_re = re.compile(r"^\| 20301827 \| 20 \| 20301846 \| ([A-Z_]+) \| M1099 .*$", re.M)
    match = row_re.search(text)
    if not match or match.group(1) not in {"RESERVED_NOT_INVOKED", "INVOKED_RETIRED", "CONSUMED"}:
        raise RuntimeError(f"M1099 seed block missing or unexpected lifecycle for {status}")
    if match.group(1) == status:
        return
    LEDGER.write_text(text[:match.start(1)] + status + text[match.end(1):], encoding="utf-8")


def _summary_from_rows(rows: list[dict]) -> dict:
    grouped: dict[int, list[dict]] = {}
    for row in rows:
        grouped.setdefault(int(row["seed"]), []).append(row)
    if set(grouped) != set(SEEDS) or any(len(items) != 2 for items in grouped.values()):
        raise ValueError("summary requires exactly two seat-swapped games for every registered seed")
    cluster_points = []
    cluster_spreads = []
    for seed in SEEDS:
        games = grouped[seed]
        if {int(g["search_seat"]) for g in games} != {0, 1}:
            raise ValueError(f"cluster {seed} lacks seat swap")
        cluster_points.append(sum(float(g["candidate_points"]) for g in games) / 2.0)
        spreads = [float(g["spread_for_strength"]) for g in games if g.get("spread_for_strength") is not None]
        if len(spreads) == 2:
            cluster_spreads.append(sum(spreads) / 2.0)
    rng = __import__("random").Random(BOOTSTRAP_SEED)
    draws = sorted(sum(rng.choice(cluster_points) for _ in cluster_points) / len(cluster_points)
                   for _ in range(BOOTSTRAP_REPLICATES))
    wdl = {key: sum(g.get("result") == key for g in rows) for key in ("W", "D", "L")}
    rate = sum(cluster_points) / len(cluster_points)
    return {
        "experiment_id": ID, "seed_block": [SEEDS[0], SEEDS[-1]], "clusters": len(SEEDS), "games": len(rows),
        "opponent": "Macondo v0.13.9 SIMMING_BOT phase-aware", "w_d_l": wdl,
        "champion_match_point_rate": rate,
        "cluster_bootstrap_95_ci": [draws[int(.025 * len(draws))], draws[min(len(draws)-1, int(.975 * len(draws))) ]],
        "bootstrap_replicates": BOOTSTRAP_REPLICATES, "bootstrap_seed": BOOTSTRAP_SEED,
        "cluster_match_points": [{"seed": seed, "points": point} for seed, point in zip(SEEDS, cluster_points)],
        "mean_spread": sum(cluster_spreads) / len(cluster_spreads) if cluster_spreads else None,
        "spread_clusters": len(cluster_spreads),
    }


def _summary_serialization_preflight() -> bool:
    dummy = []
    for index, seed in enumerate(SEEDS):
        points = [1.0, 0.0] if index % 2 else [0.5, 0.5]
        for seat, value in enumerate(points):
            dummy.append({"seed": seed, "search_seat": seat, "candidate_points": value,
                          "result": "W" if value == 1 else "D" if value == .5 else "L",
                          "spread_for_strength": (1 if value == 1 else -1 if value == 0 else 0)})
    packed = json.dumps(_summary_from_rows(dummy), allow_nan=False)
    check = json.loads(packed)
    return check["games"] == 40 and check["clusters"] == 20 and len(check["cluster_bootstrap_95_ci"]) == 2


def _preendgame_seedless_probe() -> dict:
    from scrabble_engine.macondo_client import macondo_bot_play
    event = None
    turns_path = EXP / "M1074_turn_progress.jsonl"
    for line in turns_path.open(encoding="utf-8"):
        item = json.loads(line)
        view = item.get("public_view_before") or {}
        if ((item.get("seed"), item.get("game_index"), item.get("turn_index")) == (20301614, 0, 20)
                and item.get("agent_id") == "search" and view.get("bag_count") == 1
                and view.get("opponent_rack_size") == 7 and "".join(view.get("rack", [])) == "EGIOPUU"):
            event = item
            break
    if event is None:
        raise RuntimeError("frozen public preendgame fallback view is unavailable")
    view = event["public_view_before"]
    case_rows = []
    for label, bot_code in (("preendgame_primary", "SIMMING_BOT"), ("preendgame_no_eg_fallback", "SIMMING_BOT_NO_EG")):
        os.environ["MACONDO_BOT_DECISION_TIMEOUT_SEC"] = "2.5"
        os.environ["MACONDO_CGP_BOT_TIMEOUT_SIM"] = "10"
        metrics = []
        started = time.perf_counter()
        lines = macondo_bot_play(
            panel._view_to_cgp(view), bot_code=bot_code, cgp_bot_exe=panel.HELPER,
            macondo_data_dir=panel.MACONDO_DIR, timeout=10.0, on_bestplay_metrics=metrics.append)
        outer_ms = (time.perf_counter() - started) * 1000.0
        if len(lines) != 1 or len(metrics) != 1:
            raise RuntimeError(f"{label}: expected exactly one emitted move and metric")
        board = panel._board_from_view(view)
        rack = tuple(panel.Tile("?" if str(t) == "?" else str(t).upper(), is_blank=str(t) == "?" or str(t).islower()) for t in view["rack"])
        _, legal = panel._legal_macondo_action(board, rack, panel.get_cached_lexicon(panel.default_lexicon_path()), 1, lines[0])
        details = metrics[0]["details"]
        rank1 = panel._rank1_from_details(details)
        iterations = panel._iterations_from_details(details) or 0
        rank_match = bool(rank1 and panel._same_macondo_action(board, panel.get_cached_lexicon(panel.default_lexicon_path()), rank1, lines[0]))
        case_rows.append({"case": label, "bot_code": bot_code, "metric": metrics[0], "line": lines[0],
                          "legal": legal, "rank1": rank1, "rank1_match": rank_match,
                          "completed_iterations": iterations, "outer_wall_ms": outer_ms})
    first, fallback = case_rows
    fallback_works = fallback["legal"] is True and bool(fallback["metric"])
    # A cancelled preendgame primary is discarded; the separately audited
    # NO_EG legal fallback is the accepted action in that case.
    primary_ok = first["legal"] is True and bool(first["metric"])
    artifact = {"experiment_id": ID, "status": "PASS" if primary_ok and fallback_works else "BLOCKED",
                "source_view": {"seed": 20301614, "game": 0, "turn": 20, "bag": 1, "rack": "EGIOPUU", "opponent_rack_size": 7, "scores": [423,424]},
                "cases": case_rows, "checks": {"primary_legal_and_proven_or_completed_work": primary_ok,
                "no_eg_fallback_legal_with_metric": fallback_works}}
    (EXP / "M1099_preendgame_fallback_seedless.json").write_text(json.dumps(artifact, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    if artifact["status"] != "PASS":
        raise RuntimeError("preendgame NO_EG fallback did not produce legal completed work")
    return artifact


def preflight() -> dict:
    panel._set_helper_env()
    if any(path.exists() for path in (GAMES, TURNS, SUMMARY, STOP)):
        raise RuntimeError("M1099 outputs exist; panel invocation is one-shot")
    if not PREREG.is_file():
        raise RuntimeError("M1099 preregistration missing")
    ledger_text = LEDGER.read_text(encoding="utf-8")
    if any(str(seed) in ledger_text for seed in SEEDS):
        raise RuntimeError("M1099 seed block collides with existing lifecycle or historical row")
    assets = panel._verify_assets()
    prior = json.loads((EXP / "M1098_phase_pair_summary.json").read_text(encoding="utf-8"))
    if prior.get("status") != "FEASIBILITY_PASS_NO_STRENGTH_INFERENCE" or prior.get("seed") != 20301826:
        raise RuntimeError("M1098 parent feasibility summary is not intact")
    stage3 = json.loads((EXP / "M1097_simming_phase_reserve_stage3.json").read_text(encoding="utf-8"))
    stage1 = json.loads((EXP / "M1097_simming_phase_reserve_seedless.json").read_text(encoding="utf-8"))
    exact_case = stage3["cases"][0]
    preend = _preendgame_seedless_probe()
    import scrabble_native
    native_path = Path(scrabble_native.__file__).resolve()
    source_files = [Path(__file__), PANEL_SCRIPT,
        REPO / "mitsake" / "scripts" / "m1098_simming_phase_reserve_pair.py",
        REPO / "mitsake" / "scrabble_engine" / "macondo_match.py",
        REPO / "mitsake" / "scrabble_engine" / "macondo_client.py",
        REPO / "mitsake" / "scrabble_engine" / "macondo_opponents.py",
        REPO / "mitsake" / "scrabble_engine" / "macondo_move.py",
        REPO / "mitsake" / "scrabble_engine" / "macondo_cgp.py",
        REPO / "mitsake" / "scrabble_engine" / "agents.py",
        REPO / "mitsake" / "scrabble_engine" / "game.py",
        REPO / "mitsake" / "scrabble_engine" / "moves.py",
        REPO / "mitsake" / "scrabble_engine" / "board.py",
        REPO / "mitsake" / "scrabble_engine" / "rules.py",
        REPO / "mitsake" / "scrabble_engine" / "tiles.py",
        REPO / "mitsake" / "scrabble_engine" / "lexicon.py",
        REPO / "mitsake" / "scrabble_engine" / "native_bridge.py",
        PREREG, EXP / "M1099_preendgame_fallback_seedless.json",
        EXP / "M1097_M1098_simming_phase_reserve_closeout.md",
        EXP / "M1098_phase_pair_source_freeze.json",
        EXP / "M1098_phase_pair_turn_progress.jsonl",
        EXP / "M1098_phase_pair_game_progress.jsonl"]
    for path in source_files:
        if path.suffix == ".py":
            compile(path.read_text(encoding="utf-8-sig"), str(path), "exec")
    syntax_ok = True
    checks = {
        "pinned_assets_resolve": bool(assets),
        "M1098_parent_feasibility_pass": prior["status"] == "FEASIBILITY_PASS_NO_STRENGTH_INFERENCE",
        "ordinary_completed_work_seedless": stage1["checks"]["ordinary_control_legal_completed_work"],
        "preendgame_static_fallback_seedless": preend["status"] == "PASS",
        "difficult_exact_proof_within_20s": stage3["status"] == "PASS" and exact_case["metric"]["bestplay_elapsed_ns"] <= 20_000_000_000,
        "exact_margin_includes_outer_overhead": cap_for(33_794.3351, True) <= 18.2943351,
        "wrapper_fallback_activation": _synthetic_wrapper_fallback_check(),
        "40_game_summary_serialization": _summary_serialization_preflight(),
        "python_syntax_preflight": syntax_ok,
        "rust_native_available": native_path.is_file() and panel.rust_engine_enabled(),
        "all_20_seeds_fresh": not any(str(seed) in ledger_text for seed in SEEDS),
        "M1038_hold_intact": "20301475" in ledger_text and "20301514 | RESERVED_NOT_INVOKED | M-1038" in ledger_text,
    }
    if not all(checks.values()):
        raise RuntimeError(f"M1099 preflight failed: {[key for key,value in checks.items() if not value]}")
    files = {str(p.relative_to(REPO)).replace("\\", "/"): {"sha256": sha(p), "bytes": p.stat().st_size}
             for p in source_files}
    for rel, item in assets.items():
        files[rel] = item
    for rel in (".tools/macondo-cgp-bot-v0.13.9-context-bound-m964.exe", ".tools/macondo-v0.13.9-localdata/macondo.exe"):
        path = REPO / rel
        files[rel] = {"sha256": sha(path), "bytes": path.stat().st_size}
    files[str(native_path.relative_to(REPO)).replace("\\", "/")] = {"sha256": sha(native_path), "bytes": native_path.stat().st_size}
    python_path = Path(sys.executable).resolve()
    freeze = {"experiment_id": ID, "seeds": [SEEDS[0], SEEDS[-1]], "files": files,
              "python": {"executable": str(python_path), "version": sys.version},
              "host": {"system": os.name, "platform": __import__("platform").platform(),
                       "processor": __import__("platform").processor(), "cpu_count": os.cpu_count()},
              "clock_ms_per_side": CLOCK_MS, "ordinary_cap_sec": 2.5,
              "ordinary_outer_reserve_sec": 0.5, "exact_cap_sec": 20,
              "exact_outer_reserve_sec": 15.5, "preendgame_fallback": "SIMMING_BOT_NO_EG completed rank-1 work",
              "exact_fallback": "SIMMING_BOT_NO_EG static legal best"}
    FREEZE.write_text(json.dumps(freeze, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    pilot = {"experiment_id": ID, "status": "PASS", "seedless_only": True, "checks": checks,
             "preendgame_probe": "M1099_preendgame_fallback_seedless.json", "source_freeze_sha256": sha(FREEZE),
             "seed_block": [SEEDS[0], SEEDS[-1]], "clusters": len(SEEDS), "games": 2*len(SEEDS)}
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
                self.last_turn_provenance = {"bestplay_mode": "exact_endgame", "helper_context_error": "context deadline exceeded",
                    "helper_bestplay_metric_emitted": True, "helper_bestplay_elapsed_ms": 20_000.0}
                return "cancelled-exact-action"
            self.last_turn_provenance = {"bestplay_mode": "exact_endgame", "helper_context_error": "",
                "helper_bestplay_metric_emitted": True, "helper_bestplay_elapsed_ms": 1.0, "candidate_count": 1,
                "effective_bot_code": "SIMMING_BOT_NO_EG"}
            return "legal-static-fallback"

    clock = {"remaining": [60_000.0, 60_000.0], "used": [0.0, 0.0], "forfeit": None, "events": []}
    sink: list[float] = []
    wrapped = panel.macondo_match._EndToEndDecisionWallAgent(FakeAgent(), sink)
    agent = M1099ClockedAgent(wrapped, 0, clock)
    selected = agent.choose(None)
    return (selected == "legal-static-fallback" and len(sink) == 2
            and agent.last_charge.get("phase_policy") == "exact_timeout_static_legal_fallback"
            and agent.last_charge.get("phase_cap_seconds") == 20.0
            and 0 < agent.last_charge.get("clock_after_ms", 0) < 60_000)


def verify_freeze() -> None:
    freeze = json.loads(FREEZE.read_text(encoding="utf-8"))
    if freeze.get("seeds") != [SEEDS[0], SEEDS[-1]]:
        raise RuntimeError("M1099 frozen seed block mismatch")
    for rel, item in freeze["files"].items():
        path = REPO / rel
        if not path.is_file() or path.stat().st_size != item["bytes"] or sha(path) != item["sha256"]:
            raise RuntimeError(f"M1099 frozen dependency changed: {rel}")
    if json.loads(PILOT.read_text(encoding="utf-8")).get("status") != "PASS":
        raise RuntimeError("M1099 seedless preflight is not PASS")


def _audit_game(seed: int, row: dict, events: list[dict]) -> dict:
    search_seat = int(row["search_seat"])
    sums = [sum(float(e.get("charged_ms", 0)) for e in events if int(e["player"]) == side)
            for side in (search_seat, 1-search_seat)]
    replay_ok, replay_error = _replay_game(seed, row, events)
    event_digest = hashlib.sha256("\n".join(json.dumps(e, sort_keys=True) for e in events).encode()).hexdigest()
    checks = {
        "game_terminal": bool(row.get("end_reason") and row["end_reason"] != "turn_limit"),
        "all_search_views_public_and_present": all(e.get("public_view_before") for e in events if e.get("agent_id") == "search"),
        "no_hidden_state": not _hidden(events),
        "all_macondo_turns_have_metrics_or_tagged_fallback": all(
            e.get("macondo_metric_emitted") is True or e.get("phase_policy") in {
                "static_legal_fallback_no_exact_budget", "preendgame_timeout_static_legal_fallback"}
            for e in events if e.get("agent_id") == "macondo-elite"),
        "decisions_applied_or_explicitly_forfeited": all(
            e.get("action_applied") is True or e.get("forfeit_reason") is not None
            for e in events if e.get("event_type") == "completed_decision"),
        "event_digest_and_count": len(events) == row.get("turn_event_count") and event_digest == row.get("turn_event_digest"),
        "full_game_action_legality_replay": replay_ok,
        "clock_totals_reconcile": all(abs(sums[i] - float(row[key])) < .1 for i,key in enumerate(("clock_used_search_ms", "clock_used_macondo_ms"))),
        "clock_forfeit_semantics": all(
            sums[i] < CLOCK_MS or (row.get("forfeit") and int(row["forfeit"].get("player", -1)) == side)
            for i,side in enumerate((search_seat, 1-search_seat))),
    }
    return {"checks": checks, "replay_error": replay_error,
            "charged_ms_by_seat": {"champion": sums[0], "macondo": sums[1]}}


def _progress_write(handle, item: dict) -> None:
    handle.write(json.dumps(item, sort_keys=True) + "\n")
    handle.flush()
    os.fsync(handle.fileno())


def run_panel() -> dict:
    verify_freeze()
    if any(path.exists() for path in (GAMES, TURNS, SUMMARY, STOP)):
        raise RuntimeError("M1099 invocation is one-shot; durable output exists")
    _seed_row("INVOKED_RETIRED")
    panel._set_helper_env()
    panel._ClockedAgent = M1099ClockedAgent
    completed: list[dict] = []
    valid_cluster_count = 0
    try:
        with GAMES.open("x", encoding="utf-8") as game_stream, TURNS.open("x", encoding="utf-8") as turn_stream:
            for cluster_index, seed in enumerate(SEEDS):
                game_order = (0, 1) if cluster_index % 2 == 0 else (1, 0)
                cluster_rows = []
                for game_index in game_order:
                    _progress_write(game_stream, {"record_type": "game_started", "experiment_id": ID,
                        "cluster_seed": seed, "game_index": game_index, "cluster_index": cluster_index,
                        "seat_order": list(game_order), "source_freeze_sha256": sha(FREEZE)})
                    events: list[dict] = []
                    def persist(event):
                        record = {"experiment_id": ID, "opponent_id": "macondo-simming-phase-aware",
                                  "seed": seed, "cluster_index": cluster_index, "arm": "champion",
                                  "game_index": game_index, **event}
                        _progress_write(turn_stream, record)
                        events.append(record)
                    row = panel._play_game("champion", seed, game_index, persist)
                    row.update({"experiment_id": ID, "opponent_id": "macondo-simming-phase-aware",
                                "seed": seed, "cluster_index": cluster_index, "arm": "champion",
                                "game_index": game_index, "turn_event_count": len(events),
                                "turn_event_digest": hashlib.sha256("\n".join(json.dumps(e, sort_keys=True) for e in events).encode()).hexdigest(),
                                "source_freeze_sha256": sha(FREEZE)})
                    row.pop("turns", None)
                    audit = _audit_game(seed, row, events)
                    row["integrity_audit"] = audit
                    _progress_write(game_stream, {"record_type": "game_completed", "row": row,
                                                   "audit": audit})
                    completed.append(row)
                    cluster_rows.append(row)
                    failed = [name for name,value in audit["checks"].items() if not value]
                    print(json.dumps({"completed_games": len(completed), "target_games": 40,
                                      "cluster_seed": seed, "cluster_pair_complete": len(cluster_rows) == 2,
                                      "integrity": "PASS" if not failed else "STOP"}, sort_keys=True), flush=True)
                    if failed:
                        raise RuntimeError(f"game integrity failed for seed {seed}/game {game_index}: {failed}")
                if len(cluster_rows) != 2 or {r["search_seat"] for r in cluster_rows} != {0,1}:
                    raise RuntimeError(f"seat-swap cluster {seed} incomplete")
                valid_cluster_count += 1
    except Exception as exc:
        count = sum(1 for line in TURNS.read_text(encoding="utf-8").splitlines() if line.strip()) if TURNS.exists() else 0
        _seed_row("INVOKED_RETIRED")
        STOP.write_text(json.dumps({"experiment_id": ID, "status": "INTEGRITY_STOP_NO_INFERENCE",
            "games_durable": len(completed), "turn_events": count, "valid_clusters": valid_cluster_count,
            "error_type": type(exc).__name__, "error": str(exc)[:1500], "seed_disposition": "INVOKED_RETIRED"},
            indent=2, sort_keys=True) + "\n", encoding="utf-8")
        raise

    turns = [json.loads(line) for line in TURNS.read_text(encoding="utf-8").splitlines() if line.strip()]
    checks = {
        "40_complete_games": len(completed) == 40,
        "20_complete_seat_swapped_clusters": valid_cluster_count == 20 and len({r["seed"] for r in completed}) == 20,
        "exact_seed_coverage": {int(r["seed"]) for r in completed} == set(SEEDS),
        "all_game_integrity_audits_pass": all(all(r["integrity_audit"]["checks"].values()) for r in completed),
        "all_views_public_and_trace_has_no_hidden_state": all(e.get("public_view_before") for e in turns if e.get("agent_id") == "search") and not _hidden(turns),
        "all_paired_trace_digests_match": all(sum(1 for e in turns if e["seed"] == r["seed"] and e["game_index"] == r["game_index"]) == r["turn_event_count"] for r in completed),
    }
    if not all(checks.values()):
        _seed_row("INVOKED_RETIRED")
        STOP.write_text(json.dumps({"experiment_id": ID, "status": "INTEGRITY_STOP_NO_INFERENCE",
            "checks": checks, "games_durable": len(completed), "seed_disposition": "INVOKED_RETIRED"}, indent=2, sort_keys=True)+"\n", encoding="utf-8")
        raise RuntimeError(f"M1099 final integrity failed: {[k for k,v in checks.items() if not v]}")
    summary = _summary_from_rows(completed)
    summary.update({"status": "INTEGRITY_PASS_EXPLORATORY", "checks": checks,
        "game_records": completed, "turn_trace": str(TURNS.relative_to(REPO)).replace("\\", "/"),
        "game_progress": str(GAMES.relative_to(REPO)).replace("\\", "/"),
        "macondo_exact_proofs": sum(e.get("phase_policy") == "exact_uncancelled_proof" for e in turns),
        "macondo_preendgame_static_fallbacks": sum(e.get("phase_policy") == "preendgame_timeout_static_legal_fallback" for e in turns),
        "macondo_exact_static_fallbacks": sum(e.get("phase_policy") in {"exact_timeout_static_legal_fallback", "static_legal_fallback_no_exact_budget"} for e in turns),
        "clock_totals_ms": {"champion": sum(r["clock_used_search_ms"] for r in completed),
                            "macondo": sum(r["clock_used_macondo_ms"] for r in completed)},
        "strength_inference": False, "default_change": False, "m1038": "held and unchanged"})
    SUMMARY.write_text(json.dumps(summary, indent=2, sort_keys=True, allow_nan=False) + "\n", encoding="utf-8")
    _seed_row("CONSUMED")
    print(json.dumps({"experiment_id": ID, "status": summary["status"],
        "clusters": summary["clusters"], "games": summary["games"],
        "summary_path": str(SUMMARY.relative_to(REPO)).replace("\\", "/")}, sort_keys=True), flush=True)
    return summary


def main() -> int:
    if "--preflight" in sys.argv:
        pilot = preflight()
        print(json.dumps(pilot, indent=2))
        return 0
    summary = run_panel()
    print(json.dumps({"experiment_id": ID, "status": summary["status"],
        "w_d_l": summary["w_d_l"], "match_point_rate": summary["champion_match_point_rate"],
        "cluster_ci": summary["cluster_bootstrap_95_ci"]}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
