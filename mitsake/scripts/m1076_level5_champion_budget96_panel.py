"""Fresh registered champion/budget96 panel against pinned Macondo Level 5."""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import random
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scrabble_engine import macondo_match
from scrabble_engine.agents import SearchAgent, rust_engine_enabled
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.macondo_client import macondo_bot_play
from scrabble_engine.macondo_move import parse_macondo_play_line
from scrabble_engine.macondo_opponents import get_macondo_opponent, require_cgp_bot_helper
from scrabble_engine.tiles import Tile

EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
ID = "M1076"
FIRST_SEED = 20301616
LAST_SEED = 20301635
SEEDS = tuple(range(FIRST_SEED, LAST_SEED + 1))
CLOCK_MS = 60_000.0
CLUSTER_ORDER_SEED = 10760001
BOOTSTRAP_REPLICATES = 20_000
BOOTSTRAP_SEED = 10760002
PREREG = EXP / f"{ID}_level5_champion_budget96_preregistration.md"
PREFLIGHT = EXP / f"{ID}_seedless_preflight.json"
FREEZE = EXP / f"{ID}_source_freeze.json"
GAMES = EXP / f"{ID}_game_progress.jsonl"
TURNS = EXP / f"{ID}_turn_progress.jsonl"
SUMMARY = EXP / f"{ID}_panel_summary.json"
STOP = EXP / f"{ID}_integrity_stop.json"
SEED_LEDGER = REPO / "docs" / "plan" / "benchmark-seeds.md"
PARENT_PREFLIGHT = EXP / "M1075_level5_seedless_preflight.json"
PARENT_SUMMARY = EXP / "M1075_level5_feasibility_summary.json"
PARENT_FREEZE = EXP / "M1075_level5_source_freeze.json"
M1074_TURNS = EXP / "M1074_turn_progress.jsonl"
M1074_SCRIPT = ROOT / "scripts" / "m1074_simming_clocked_panel.py"


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _load_clock_harness():
    spec = importlib.util.spec_from_file_location("m1074_frozen_clock_harness", M1074_SCRIPT)
    if spec is None or spec.loader is None:
        raise RuntimeError("cannot load frozen M1074 clock/semantic harness")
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


def _probe_level5(panel) -> dict:
    parent_freeze = json.loads(PARENT_FREEZE.read_text(encoding="utf-8"))
    parent_preflight = json.loads(PARENT_PREFLIGHT.read_text(encoding="utf-8"))
    parent_summary = json.loads(PARENT_SUMMARY.read_text(encoding="utf-8"))
    if parent_preflight.get("status") != "PASS" or parent_summary.get("status") != "FEASIBILITY_PASS_NO_STRENGTH_INFERENCE":
        raise RuntimeError("M1075 Level 5 feasibility evidence is not PASS")
    for rel, record in parent_freeze["assets"].items():
        path = REPO / rel
        if not path.is_file() or path.stat().st_size != record["bytes"] or _sha(path) != record["sha256"]:
            raise RuntimeError(f"M1075 frozen helper/semantics source changed: {rel}")
    spec = get_macondo_opponent("macondo-level5-prob")
    if spec.bot_code != "LEVEL5_PROBABILISTIC" or not spec.cgp_feasible:
        raise RuntimeError("pinned Level 5 opponent is not operational")
    helper = require_cgp_bot_helper(panel.MACONDO_DIR)
    if helper.resolve() != panel.HELPER.resolve():
        raise RuntimeError("helper resolver differs from the M1075 feasibility freeze")
    for rel, expected in panel.PINNED.items():
        path = REPO / rel
        if not path.is_file() or _sha(path) != expected:
            raise RuntimeError(f"pinned local opponent asset mismatch: {rel}")

    source_rows = [json.loads(line) for line in M1074_TURNS.read_text(encoding="utf-8").splitlines() if line.strip()]
    cases = [
        ("ordinary", 20301614, 0),
        ("bag_empty", 20301611, 20),
        ("bag_empty_tight", 20301612, 21),
        ("one_tile_bag", 20301614, 20),
    ]
    lexicon = get_cached_lexicon(default_lexicon_path())
    results = []
    for label, seed, turn_index in cases:
        row = next(
            r for r in source_rows
            if r.get("seed") == seed and r.get("turn_index") == turn_index
            and r.get("event_type") == "completed_decision" and r.get("public_view_before")
        )
        view = row["public_view_before"]
        metrics = []
        started = __import__("time").perf_counter()
        plays = macondo_bot_play(
            panel._view_to_cgp(view), bot_code=spec.bot_code,
            cgp_bot_exe=panel.HELPER, macondo_data_dir=panel.MACONDO_DIR,
            timeout=10, on_bestplay_metrics=metrics.append,
        )
        elapsed_ms = (__import__("time").perf_counter() - started) * 1000.0
        if len(metrics) != 1 or metrics[0]["context_error"] or len(plays) != 1:
            raise RuntimeError(f"Level 5 helper contract failed on {label}")
        board = panel._board_from_view(view)
        rack = tuple(Tile(token.upper(), is_blank=token == "?") for token in view["rack"])
        move, legal = panel._legal_macondo_action(board, rack, lexicon, view["bag_count"], plays[0])
        parsed = parse_macondo_play_line(board, plays[0], lexicon)
        if not legal or parsed.kind != move.kind:
            raise RuntimeError(f"Level 5 action is not legal on {label}")
        results.append({
            "case": label, "source_seed": seed, "source_turn": turn_index,
            "bag_count": int(view["bag_count"]), "bot_code": spec.bot_code,
            "metric_count": len(metrics), "bestplay_elapsed_ns": metrics[0]["bestplay_elapsed_ns"],
            "helper_details": metrics[0]["details"], "helper_outer_wall_ms": round(elapsed_ms, 3),
            "move": plays[0], "move_kind": move.kind, "legal": True,
            "uses_blank": any(p.is_blank for p in move.placements),
            "uses_through_tile": "." in panel.macondo_paren_word_to_dots(plays[0]),
        })
    return {"status": "PASS", "opponent_id": spec.opponent_id, "cases": results}


def _verify_native_arms(panel) -> dict:
    if not rust_engine_enabled():
        raise RuntimeError("native Rust engine is not enabled")
    lexicon = get_cached_lexicon(default_lexicon_path())
    rows = []
    for arm, seed in (("champion", 10760011), ("budget96", 10760012)):
        game = Game.new(lexicon, seed=0, endgame_mode="wespa_double")
        agent = panel._make_search_agent(arm, seed)
        move = agent.choose(game.public_view(0))
        game.apply(move)
        if game.turn != 1 or agent.last_stats is None:
            raise RuntimeError(f"native {arm} failed seedless legal opening")
        roots = sum(value > 0 for value in agent.last_stats.depth2_candidate_visits)
        if arm == "budget96" and roots < 2:
            raise RuntimeError("budget96 did not activate multiple roots on seedless opening")
        rows.append({"arm": arm, "legal": True, "active_roots": roots, "decision_stats": True})
    return {"status": "PASS", "arms": rows}


def _pilot(panel) -> dict:
    helper = _probe_level5(panel)
    arms = _verify_native_arms(panel)
    return {
        "experiment_id": ID, "status": "PASS",
        "purpose": "seedless exact-helper, semantics, and two-arm native preflight",
        "no_game_seed_used": True,
        "level5": helper, "native_arms": arms,
        "semantics": {
            "parent_feasibility_semantics_hash": _sha(PARENT_FREEZE),
            "captured_notation_corpus_hash": _sha(EXP / "M1074_macondo_notation_corpus_audit.json"),
            "current_macondo_client_hash": _sha(ROOT / "scrabble_engine" / "macondo_client.py"),
            "current_macondo_move_hash": _sha(ROOT / "scrabble_engine" / "macondo_move.py"),
        },
    }


def _source_paths(panel) -> list[Path]:
    paths = panel._source_files()
    paths += [
        ROOT / "scripts" / "m1075_level5_feasibility_pair.py",
        ROOT / "scripts" / "m1076_level5_champion_budget96_panel.py",
        ROOT / "scripts" / "m1076_analyze_losses.py",
    ]
    return sorted(set(paths))


def _make_freeze(panel, pilot: dict) -> dict:
    import scrabble_native

    source = {}
    for path in _source_paths(panel):
        rel = str(path.relative_to(REPO)).replace("\\", "/")
        source[rel] = {"sha256": _sha(path), "bytes": path.stat().st_size}
    native = Path(scrabble_native.__file__).resolve()
    source[str(native.relative_to(REPO)).replace("\\", "/")] = {
        "sha256": _sha(native), "bytes": native.stat().st_size
    }
    for rel in panel.PINNED:
        path = REPO / rel
        source[rel] = {"sha256": _sha(path), "bytes": path.stat().st_size}
    for path in sorted(p for p in panel.MACONDO_DIR.joinpath("data").rglob("*") if p.is_file()):
        rel = str(path.relative_to(REPO)).replace("\\", "/")
        source[rel] = {"sha256": _sha(path), "bytes": path.stat().st_size}
    prereg_rel = str(PREREG.relative_to(REPO)).replace("\\", "/")
    parent_paths = [PARENT_FREEZE, PARENT_PREFLIGHT, PARENT_SUMMARY, EXP / "M1074_macondo_notation_corpus_audit.json"]
    return {
        "experiment_id": ID,
        "status": "FROZEN_AFTER_SEEDLESS_PREFLIGHT_BEFORE_GAMES",
        "git_head": subprocess.run(["git", "rev-parse", "HEAD"], cwd=REPO, capture_output=True, text=True, check=True).stdout.strip(),
        "dirty_worktree": True,
        "seed_block": [FIRST_SEED, LAST_SEED],
        "clusters": len(SEEDS), "games": len(SEEDS) * 4,
        "preregistration": prereg_rel, "preregistration_sha256": _sha(PREREG),
        "preflight_sha256": _sha(PREFLIGHT),
        "parent_evidence": {
            str(path.relative_to(REPO)).replace("\\", "/"): _sha(path)
            for path in parent_paths
        },
        "pinned_runtime_source": {
            str(path): {"sha256": _sha(path), "bytes": path.stat().st_size}
            for path in (
                Path(r"C:\GitHub\scrabble-wt-m964-helper-deadline\mitsake\cmd\macondo-cgp-bot-v0.13.9-context-bound\main.go"),
                Path(r"C:\Users\abdul\go\pkg\mod\github.com\domino14\macondo@v0.13.9\montecarlo\montecarlo.go"),
            )
        },
        "helper_sha256": source[".tools/macondo-cgp-bot-v0.13.9-context-bound-m964.exe"]["sha256"],
        "semantic_hashes": pilot["semantics"],
        "source": source,
        "pilot": pilot,
        "configuration": {
            "opponent": "Macondo v0.13.9 LEVEL5_PROBABILISTIC",
            "champion": {"depth": 1, "roots": 6, "trials": 4, "pool": "equity", "rollout_cap_ms": 1200},
            "budget96": {"depth": 2, "roots": 12, "trials": 8, "pool": "equity4_score8_budget96", "rollout_cap_ms": 1200},
            "per_side_game_clock_ms": CLOCK_MS,
            "helper_workers": 1,
            "strength_claim": "exploratory fixed-opponent paired W/D only; no promotion",
        },
    }


def _seed_status(status: str) -> None:
    lines = SEED_LEDGER.read_text(encoding="utf-8").splitlines()
    matches = [i for i, line in enumerate(lines) if line.startswith(f"| {FIRST_SEED} | {len(SEEDS)} | {LAST_SEED} | ") and "| M1076 " in line]
    if len(matches) != 1:
        raise RuntimeError(f"M1076 seed row count unexpected: {len(matches)}")
    index = matches[0]
    fields = lines[index].split("|")
    current = fields[4].strip()
    if current == status:
        return
    if (current, status) not in {
        ("RESERVED_NOT_INVOKED", "INVOKED_RETIRED"),
        ("INVOKED_RETIRED", "CONSUMED"),
    }:
        raise RuntimeError(f"invalid M1076 seed lifecycle transition: {current} -> {status}")
    fields[4] = f" {status} "
    lines[index] = "|".join(fields)
    SEED_LEDGER.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _check_frozen_inputs() -> dict:
    freeze = json.loads(FREEZE.read_text(encoding="utf-8"))
    if _sha(PREREG) != freeze["preregistration_sha256"] or _sha(PREFLIGHT) != freeze["preflight_sha256"]:
        raise RuntimeError("M1076 preregistration/preflight changed after freeze")
    for rel, record in freeze["source"].items():
        path = REPO / rel
        if not path.is_file() or path.stat().st_size != record["bytes"] or _sha(path) != record["sha256"]:
            raise RuntimeError(f"M1076 frozen source changed: {rel}")
    for rel, expected in freeze["parent_evidence"].items():
        if _sha(REPO / rel) != expected:
            raise RuntimeError(f"M1076 parent evidence changed: {rel}")
    for path_text, record in freeze["pinned_runtime_source"].items():
        path = Path(path_text)
        if not path.is_file() or path.stat().st_size != record["bytes"] or _sha(path) != record["sha256"]:
            raise RuntimeError(f"M1076 pinned runtime source changed: {path_text}")
    if json.loads(PREFLIGHT.read_text(encoding="utf-8")).get("status") != "PASS":
        raise RuntimeError("M1076 seedless preflight is not PASS")
    return freeze


def _forbidden_data(value) -> bool:
    forbidden = {"opponent_rack", "opponent_rack_tiles", "bag_tiles", "bag_order", "hidden_rack", "future_state", "actual_rack", "ordered_bag"}
    if isinstance(value, dict):
        return bool(forbidden.intersection(value)) or any(_forbidden_data(v) for v in value.values())
    if isinstance(value, list):
        return any(_forbidden_data(v) for v in value)
    return False


def _paired_bootstrap(rows: list[dict]) -> dict:
    by_seed: dict[int, dict[str, list[float]]] = {}
    for row in rows:
        by_seed.setdefault(int(row["seed"]), {}).setdefault(row["arm"], []).append(float(row["candidate_points"]))
    clusters = []
    for seed in SEEDS:
        arms = by_seed.get(seed, {})
        if set(arms) != {"champion", "budget96"} or any(len(v) != 2 for v in arms.values()):
            raise RuntimeError(f"incomplete M1076 paired cluster {seed}")
        clusters.append({
            "seed": seed,
            "champion_points": sum(arms["champion"]) / 2.0,
            "budget96_points": sum(arms["budget96"]) / 2.0,
        })
    rng = random.Random(BOOTSTRAP_SEED)
    per_arm = {"champion": [], "budget96": [], "paired_delta": []}
    deltas = [c["budget96_points"] - c["champion_points"] for c in clusters]
    for _ in range(BOOTSTRAP_REPLICATES):
        sample = [clusters[rng.randrange(len(clusters))] for _ in clusters]
        c = sum(row["champion_points"] for row in sample) / len(sample)
        b = sum(row["budget96_points"] for row in sample) / len(sample)
        per_arm["champion"].append(c)
        per_arm["budget96"].append(b)
        per_arm["paired_delta"].append(b - c)
    intervals = {}
    for key, values in per_arm.items():
        values.sort()
        intervals[key] = [values[int(.025 * len(values))], values[min(len(values)-1, int(.975 * len(values)))]]
    return {
        "clusters": clusters,
        "mean_champion_points": sum(c["champion_points"] for c in clusters) / len(clusters),
        "mean_budget96_points": sum(c["budget96_points"] for c in clusters) / len(clusters),
        "mean_paired_delta": sum(deltas) / len(deltas),
        "percentile_95_ci": intervals,
        "bootstrap_replicates": BOOTSTRAP_REPLICATES,
        "bootstrap_seed": BOOTSTRAP_SEED,
    }


def _integrity_audit(rows: list[dict], turns: list[dict]) -> dict:
    expected = {(seed, arm, index) for seed in SEEDS for arm in ("champion", "budget96") for index in (0, 1)}
    observed = {(int(r["seed"]), r["arm"], int(r["game_index"])) for r in rows}
    checks = {
        "exact_80_game_20_cluster_coverage": len(rows) == 80 and observed == expected,
        "all_games_terminal_or_clock_adjudicated": all(
            r.get("forfeit") is not None or r.get("end_reason") not in (None, "turn_limit") for r in rows
        ),
        "all_applied_decisions_transitioned": all(
            e.get("action_applied") is True for e in turns if e.get("event_type") == "completed_decision"
        ),
        "no_decision_errors": all(e.get("event_type") != "decision_error" for e in turns),
        "all_search_decisions_have_public_views": all(
            e.get("public_view_before") for e in turns if e.get("agent_id") == "search"
        ),
        "no_hidden_state_in_turn_logs": not _forbidden_data(turns),
    }
    by_key = {(r["arm"], int(r["seed"]), int(r["game_index"])): r for r in rows}
    for key, row in by_key.items():
        events = [e for e in turns if (e["arm"], int(e["seed"]), int(e["game_index"])) == key]
        digest = hashlib.sha256("\n".join(json.dumps(e, sort_keys=True) for e in events).encode()).hexdigest()
        checks[f"turn_digest_{key}"] = len(events) == row["turn_event_count"] and digest == row["turn_event_digest"]
        search_seat = int(row["search_seat"])
        search_wall = sum(float(e.get("charged_ms", 0.0)) for e in events if int(e["player"]) == search_seat)
        macondo_wall = sum(float(e.get("charged_ms", 0.0)) for e in events if int(e["player"]) != search_seat)
        checks[f"bilateral_clock_reconciles_{key}"] = (
            abs(search_wall - float(row["clock_used_search_ms"])) < .1
            and abs(macondo_wall - float(row["clock_used_macondo_ms"])) < .1
            and search_wall <= CLOCK_MS and macondo_wall <= CLOCK_MS
        )
        if row.get("forfeit") is None:
            checks[f"no_clock_overrun_{key}"] = search_wall < CLOCK_MS and macondo_wall < CLOCK_MS
        metric_count = len(row.get("macondo_bestplay_wall_ms_by_decision", []))
        emitted_count = sum(
            bool((e.get("decision_provenance") or {}).get("helper_bestplay_metric_emitted"))
            for e in events if e.get("agent_id") == "macondo-level5-prob"
        )
        checks[f"level5_metric_coverage_{key}"] = metric_count == emitted_count
        checks[f"level5_no_cap_or_fallback_{key}"] = all(
            not (e.get("decision_provenance") or {}).get("helper_context_error")
            and (e.get("decision_provenance") or {}).get("fallback_reason") is None
            for e in events if e.get("agent_id") == "macondo-level5-prob"
        )
    return checks


def _run_one(panel, arm: str, seed: int, game_index: int, turn_stream) -> tuple[dict, list[dict]]:
    spec = get_macondo_opponent("macondo-level5-prob")
    original_lookup = macondo_match.get_macondo_opponent
    macondo_match.get_macondo_opponent = lambda name: spec if name == "macondo-elite" else original_lookup(name)
    persisted = []

    def persist_turn(event):
        record = {"experiment_id": ID, "arm": arm, "seed": seed, "game_index": game_index, "opponent_id": spec.opponent_id, **event}
        turn_stream.write(json.dumps(record, sort_keys=True) + "\n")
        turn_stream.flush()
        os.fsync(turn_stream.fileno())
        persisted.append(record)

    try:
        row = panel._play_game(arm, seed, game_index, persist_turn)
    finally:
        macondo_match.get_macondo_opponent = original_lookup
    row.update({"experiment_id": ID, "arm": arm, "seed": seed, "game_index": game_index, "opponent_id": spec.opponent_id})
    row.pop("turns", None)
    row["turn_event_count"] = len(persisted)
    row["turn_event_digest"] = hashlib.sha256("\n".join(json.dumps(e, sort_keys=True) for e in persisted).encode()).hexdigest()
    return row, persisted


def run_panel(panel) -> None:
    if any(path.exists() for path in (GAMES, TURNS, SUMMARY, STOP)):
        raise RuntimeError("M1076 outputs exist; one invocation only")
    freeze = _check_frozen_inputs()
    _seed_status("INVOKED_RETIRED")
    _set_env(panel)
    rows: list[dict] = []
    turns: list[dict] = []
    order = list(SEEDS)
    random.Random(CLUSTER_ORDER_SEED).shuffle(order)
    try:
        with GAMES.open("x", encoding="utf-8") as game_stream, TURNS.open("x", encoding="utf-8") as turn_stream:
            for seed in order:
                arms = ["champion", "budget96"]
                if seed % 2:
                    arms.reverse()
                for arm in arms:
                    for game_index in (0, 1):
                        row, game_turns = _run_one(panel, arm, seed, game_index, turn_stream)
                        turns.extend(game_turns)
                        row["source_freeze_sha256"] = _sha(FREEZE)
                        game_stream.write(json.dumps(row, sort_keys=True) + "\n")
                        game_stream.flush()
                        os.fsync(game_stream.fileno())
                        rows.append(row)
                        print(json.dumps({"seed": seed, "arm": arm, "game_index": game_index, "result": row["result"], "forfeit": row.get("forfeit")}, sort_keys=True), flush=True)
                        if any(e.get("event_type") == "decision_error" for e in game_turns):
                            raise RuntimeError("decision_error event: integrity stop; no outcome analysis")
                        if any((e.get("decision_provenance") or {}).get("fallback_reason") for e in game_turns if e.get("agent_id") == "macondo-level5-prob"):
                            raise RuntimeError("LEVEL5 fallback/telemetry issue: integrity stop; no outcome analysis")
        # Validate exact durable coverage and clock/privacy semantics before reading outcomes.
        turn_rows = [json.loads(line) for line in TURNS.read_text(encoding="utf-8").splitlines() if line.strip()]
        checks = _integrity_audit(rows, turn_rows)
        if not all(checks.values()):
            raise RuntimeError(f"M1076 integrity checks failed: {[k for k,v in checks.items() if not v]}")
    except Exception as exc:
        stop = {
            "experiment_id": ID, "status": "INTEGRITY_STOP_NO_OUTCOME_ANALYSIS",
            "seed_block": [FIRST_SEED, LAST_SEED], "game_rows": len(rows),
            "turn_events": sum(1 for line in TURNS.read_text(encoding="utf-8").splitlines() if line.strip()) if TURNS.exists() else 0,
            "error_type": type(exc).__name__, "error": str(exc),
            "seed_disposition": "INVOKED_RETIRED", "summary_written": False,
        }
        STOP.write_text(json.dumps(stop, indent=2) + "\n", encoding="utf-8")
        raise

    bootstrap = _paired_bootstrap(rows)
    by_arm = {}
    for arm in ("champion", "budget96"):
        arm_rows = [r for r in rows if r["arm"] == arm]
        by_arm[arm] = {
            "wins": sum(r["result"] == "W" for r in arm_rows),
            "draws": sum(r["result"] == "D" for r in arm_rows),
            "losses": sum(r["result"] == "L" for r in arm_rows),
            "mean_wd_points": sum(float(r["candidate_points"]) for r in arm_rows) / len(arm_rows),
            "spread_games": [r["spread_for_strength"] for r in arm_rows if r.get("spread_for_strength") is not None],
            "clock_forfeits": sum(r.get("forfeit", {}).get("reason") == "cumulative_game_clock" for r in arm_rows),
            "other_forfeits": sum(r.get("forfeit") is not None and r["forfeit"].get("reason") != "cumulative_game_clock" for r in arm_rows),
            "search_wall_ms": sum(float(r["clock_used_search_ms"]) for r in arm_rows),
            "macondo_wall_ms": sum(float(r["clock_used_macondo_ms"]) for r in arm_rows),
            "whole_game_wall_seconds": sum(float(r["wall_seconds"]) for r in arm_rows),
            "depth2_trials_full": sum(int(r.get("depth2_trials_full", 0)) for r in arm_rows),
            "max_active_roots": max(int(r.get("depth2_active_roots_max", 0)) for r in arm_rows),
        }
    summary = {
        "experiment_id": ID, "status": "COMPLETE_INTEGRITY_PASS_EXPLORATORY",
        "seed_block": [FIRST_SEED, LAST_SEED], "clusters": len(SEEDS), "games": len(rows),
        "primary": "W/D points vs LEVEL5_PROBABILISTIC; paired budget96-minus-champion cluster bootstrap",
        "by_arm": by_arm, "paired": bootstrap, "integrity_checks": checks,
        "turn_trace": str(TURNS.relative_to(REPO)).replace("\\", "/"),
        "loss_analysis": "pending preregistered replay analysis; no post-result engine changes",
        "strength_claim": "exploratory and fixed to this local opponent/build/clock; no promotion",
        "m1038": "RESERVED_NOT_INVOKED preserved",
    }
    SUMMARY.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    _seed_status("CONSUMED")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    panel = _load_clock_harness()
    _set_env(panel)
    if args.pilot:
        pilot = _pilot(panel)
        PREFLIGHT.write_text(json.dumps(pilot, indent=2) + "\n", encoding="utf-8")
        FREEZE.write_text(json.dumps(_make_freeze(panel, pilot), indent=2) + "\n", encoding="utf-8")
        print(json.dumps({"experiment_id": ID, "status": pilot["status"], "level5_cases": len(pilot["level5"]["cases"]), "arms": pilot["native_arms"]}, sort_keys=True), flush=True)
    else:
        run_panel(panel)


if __name__ == "__main__":
    main()
