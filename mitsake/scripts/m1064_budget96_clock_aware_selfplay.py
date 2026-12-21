"""Synthetic pilot and one-shot equal-game-clock M1064 local self play."""
from __future__ import annotations

import hashlib
import json
import os
import random
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
FREEZE = EXP / "M-1064_source_freeze.json"
PROGRESS = EXP / "M-1064_progress.jsonl"
PROFILE = EXP / "M-1064_profile.json"
SELECTION = EXP / "M-1064_replay_selection.json"
PILOT = EXP / "M-1064_synthetic_pilot.json"
SEEDS = tuple(range(20301571, 20301575))
CLOCK_MS = 15_000.0
BOOTSTRAP_SEED = 10640061

from scrabble_engine.agents import SearchAgent, rust_engine_enabled
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import notation


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def charge_clock(remaining_ms: float, elapsed_ms: float) -> tuple[float, bool]:
    if remaining_ms < 0 or elapsed_ms < 0:
        raise ValueError("clock values must be nonnegative")
    return max(0.0, remaining_ms - elapsed_ms), elapsed_ms >= remaining_ms


def public_view_record(view) -> dict:
    return {
        "board": [
            [None if tile is None else tile.token() for tile in row]
            for row in view.board.grid
        ],
        "acting_rack": [tile.token() for tile in view.rack],
        "scores": list(view.scores),
        "player": view.player,
        "bag_count": view.bag_count,
        "opponent_rack_size": view.opponent_rack_size,
        "unseen_combined": dict(sorted(view.unseen.items())),
        "endgame_mode": view.endgame_mode,
        "consecutive_zeros": view.consecutive_zeros,
    }


def move_record(game: Game, move) -> dict:
    return {
        "kind": move.kind,
        "notation": notation(game.board, move),
        "placements": [
            {"row": p.row, "col": p.col, "letter": p.letter, "is_blank": p.is_blank}
            for p in move.placements
        ],
        "exchange": list(move.exchange),
        "score": move.score,
        "words": list(move.words),
        "main_word": move.main_word,
        "direction": move.direction,
    }


def make_agent(candidate: bool, seed: int) -> SearchAgent:
    return SearchAgent(
        seed=seed,
        candidates=12 if candidate else 6,
        trials=8 if candidate else 4,
        rollout_depth=2 if candidate else 1,
        rollout_depth_ms_cap=1200.0,
        exact_endgame=True,
        exact_endgame_tile_threshold=6,
        reply_eval="max_score",
        rollout_utility="legacy",
        candidate_pool="equity4_score8_budget96" if candidate else "equity",
        reject_score_sacrifice_override=True,
        total_decision_deadline_ms=2500.0 if candidate else None,
        search_decision_deadline_reserve_ms=100.0 if candidate else 0.0,
        search_cooperative_movegen_deadline=candidate,
    )


def candidate_stats(agent: SearchAgent, candidate: bool) -> dict:
    if not candidate:
        return {}
    stats = agent.last_stats
    if stats is None:
        raise RuntimeError("candidate SearchAgent emitted no decision stats")
    visits = list(stats.depth2_candidate_visits)
    return {
        "candidate_roots_visited": sum(count > 0 for count in visits),
        "candidate_root_visit_counts": visits,
        "depth2_trials_full": stats.depth2_trials_full,
        "depth2_trials_fallback": stats.depth2_trials_fallback_depth1,
        "depth2_cap_hits": int(stats.depth2_cap_hit),
    }


def pilot() -> dict:
    checks = {
        "clock_normal": charge_clock(5000.0, 4000.0) == (1000.0, False),
        "clock_exact_expiry": charge_clock(5000.0, 5000.0) == (0.0, True),
        "clock_overrun": charge_clock(1000.0, 1001.0) == (0.0, True),
    }
    side_a_remaining, _ = charge_clock(15000.0, 9000.0)
    side_b_remaining, _ = charge_clock(15000.0, 2000.0)
    checks["clock_side_independence"] = side_a_remaining == 6000.0 and side_b_remaining == 13000.0
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    game = Game.new(lexicon, seed=10620060, endgame_mode="wespa_double")
    view = game.public_view(0)
    view_data = public_view_record(view)
    forbidden = {"opponent_rack", "bag_tiles", "hidden_rack", "future_state"}
    checks["trace_has_no_hidden_split"] = not (forbidden & set(view_data))
    checks["trace_preserves_public_unseen_total"] = (
        sum(view_data["unseen_combined"].values())
        == view_data["bag_count"] + view_data["opponent_rack_size"]
    )
    candidate = make_agent(True, 10620062)
    champion = make_agent(False, 10620063)
    candidate_move = candidate.choose(view)
    champion_move = champion.choose(view)
    Game.new(lexicon, seed=10620060, endgame_mode="wespa_double").apply(candidate_move)
    Game.new(lexicon, seed=10620060, endgame_mode="wespa_double").apply(champion_move)
    roots = candidate_stats(candidate, True)["candidate_roots_visited"]
    checks["native_enabled"] = rust_engine_enabled()
    checks["multi_root_activated"] = roots >= 2
    checks["champion_call"] = champion_move.kind in {"play", "pass", "exchange"}
    result = {"experiment_id": "M-1064", "mode": "SYNTHETIC_ONLY_PREFLIGHT", "checks": checks,
              "candidate_roots_visited": roots, "status": "PASS" if all(checks.values()) else "FAIL"}
    if PILOT.exists():
        raise RuntimeError("M1064 synthetic pilot artifact already exists")
    PILOT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, sort_keys=True), flush=True)
    if result["status"] != "PASS":
        raise SystemExit("M1064 pre-reservation synthetic pilot failed")
    return result


def verify_freeze() -> dict:
    freeze = json.loads(FREEZE.read_text(encoding="utf-8"))
    for path, expected in freeze["sha256"].items():
        if not (REPO / path).is_file() or sha(REPO / path) != expected:
            raise RuntimeError(f"M1064 frozen input changed: {path}")
    if freeze["seed_block"] != [SEEDS[0], SEEDS[-1]]:
        raise RuntimeError("M1064 frozen seed range mismatch")
    return freeze


def play_game(seed: int, candidate_player: int, lexicon) -> dict:
    game = Game.new(lexicon, seed=seed, endgame_mode="wespa_double")
    candidate_rng = seed + 10_000
    champion_rng = seed + 20_000
    agents = [
        make_agent(player == candidate_player,
                   candidate_rng if player == candidate_player else champion_rng)
        for player in (0, 1)
    ]
    remaining = [CLOCK_MS, CLOCK_MS]
    charged_ms = [0.0, 0.0]
    trace: list[dict] = []
    game_started = time.perf_counter()
    for turn_index in range(240):
        if game.over:
            break
        player = game.turn
        is_candidate = player == candidate_player
        view = game.public_view(player)
        event = {
            "turn_index": turn_index,
            "actor": "candidate" if is_candidate else "champion",
            "player": player,
            "public_view": public_view_record(view),
            "clock_before_ms": round(remaining[player], 3),
        }
        if is_candidate:
            # Leave a fixed reserve on the cumulative clock; startup gets a 2.5 s ceiling.
            agents[player].total_decision_deadline_ms = min(2500.0, max(100.0, remaining[player] - 200.0))
        started = time.perf_counter()
        move = agents[player].choose(view)
        elapsed = (time.perf_counter() - started) * 1000.0
        remaining[player], expired = charge_clock(remaining[player], elapsed)
        charged_ms[player] += elapsed
        event["decision_wall_ms"] = round(elapsed, 3)
        event["clock_after_ms"] = round(remaining[player], 3)
        event["move"] = move_record(game, move)
        event.update(candidate_stats(agents[player], is_candidate))
        if expired:
            event["applied"] = False
            event["clock_forfeit"] = True
            event["action_legality"] = "unapplied_by_frozen_clock_forfeit_rule"
            trace.append(event)
            break
        try:
            game.apply(move)
        except Exception as exc:
            raise RuntimeError(f"illegal/runtime move at seed {seed} turn {turn_index}: {exc}") from exc
        event["applied"] = True
        event["clock_forfeit"] = False
        event["action_legality"] = "verified_by_game_transition"
        trace.append(event)
    else:
        raise RuntimeError(f"turn guard reached seed {seed}")

    forfeiting_player = None
    if trace and trace[-1]["clock_forfeit"]:
        forfeiting_player = trace[-1]["player"]
    if not game.over and forfeiting_player is None:
        raise RuntimeError(f"nonterminal game without clock forfeit at seed {seed}")
    candidate_score = game.scores[candidate_player]
    champion_score = game.scores[1 - candidate_player]
    current_spread = candidate_score - champion_score
    if forfeiting_player is not None:
        candidate_points = 0.0 if forfeiting_player == candidate_player else 1.0
        candidate_win = candidate_points == 1.0
        final_spread = None
        terminal = "clock_forfeit"
    else:
        candidate_points = 1.0 if current_spread > 0 else 0.5 if current_spread == 0 else 0.0
        candidate_win = candidate_points == 1.0
        final_spread = current_spread
        terminal = game.end_reason
    return {
        "seed": seed,
        "candidate_player": candidate_player,
        "candidate_starts": candidate_player == 0,
        "terminal": terminal,
        "complete": True,
        "clock_forfeit_player": forfeiting_player,
        "candidate_points": candidate_points,
        "candidate_win": candidate_win,
        "candidate_score_at_stop": candidate_score,
        "champion_score_at_stop": champion_score,
        "candidate_spread": final_spread,
        "pre_forfeit_spread": current_spread if forfeiting_player is not None else None,
        "turns": len(trace),
        "candidate_clock_used_ms": round(charged_ms[candidate_player], 3),
        "champion_clock_used_ms": round(charged_ms[1 - candidate_player], 3),
        "candidate_clock_remaining_ms": round(remaining[candidate_player], 3),
        "champion_clock_remaining_ms": round(remaining[1 - candidate_player], 3),
        "game_wall_ms": round((time.perf_counter() - game_started) * 1000.0, 3),
        "trace": trace,
    }


def cluster_bootstrap(rows: list[dict]) -> dict:
    expected = {(seed, seat) for seed in SEEDS for seat in (0, 1)}
    observed = {(row["seed"], row["candidate_player"]) for row in rows}
    if observed != expected or len(rows) != 40 or not all(row["complete"] for row in rows):
        raise RuntimeError("M1064 exact game/seat coverage or terminal gate failed")
    by_seed: dict[int, list[dict]] = {}
    for row in rows:
        by_seed.setdefault(row["seed"], []).append(row)
    if len(by_seed) != 20 or any(len(items) != 2 for items in by_seed.values()):
        raise RuntimeError("M1064 exact seat-swapped cluster coverage failed")
    cluster_values = [sum(x["candidate_points"] for x in by_seed[s]) / 2.0
                      for s in sorted(by_seed)]
    rng = random.Random(BOOTSTRAP_SEED)
    means = []
    for _ in range(20_000):
        means.append(sum(cluster_values[rng.randrange(20)] for _ in range(20)) / 20.0)
    means.sort()
    return {
        "cluster_score_rates": cluster_values,
        "mean_wd_score_rate": sum(cluster_values) / 20.0,
        "bootstrap_95_percentile_ci": [means[499], means[19_499]],
        "bootstrap_replicates": 20_000,
        "bootstrap_seed": BOOTSTRAP_SEED,
    }


def select_replays(rows: list[dict]) -> dict:
    losses = [row for row in rows if row["candidate_points"] == 0.0]
    candidate_events = [event for game in rows for event in game["trace"]
                        if event["actor"] == "candidate" and event.get("applied")]
    if not candidate_events:
        raise RuntimeError("no candidate decision traces for controls")
    median_wall = sorted(event["decision_wall_ms"] for event in candidate_events)[len(candidate_events) // 2]
    selected_loss = []
    for game in losses:
        events = [event for event in game["trace"] if event["actor"] == "candidate"
                  and (event.get("applied") or event.get("clock_forfeit"))]
        selected_loss.extend(sorted(events, key=lambda e: e["decision_wall_ms"], reverse=True)[:3])
    ordinary = sorted(candidate_events, key=lambda e: abs(e["decision_wall_ms"] - median_wall))[:3]
    bundle = {
        "selection_frozen_before_value_analysis": True,
        "loss_positions": selected_loss,
        "ordinary_controls": ordinary,
        "median_candidate_decision_wall_ms": median_wall,
    }
    forbidden = {"hidden_rack", "opponent_rack", "bag_tiles", "future_state"}
    def check(value):
        if isinstance(value, dict):
            if forbidden.intersection(value):
                raise RuntimeError("replay selection contains hidden/future data")
            for child in value.values():
                check(child)
        elif isinstance(value, list):
            for child in value:
                check(child)
    check(bundle)
    return bundle


def run_match() -> None:
    if os.environ.get("SCRABBLE_ENGINE", "rust").lower() != "rust" or not rust_engine_enabled():
        raise RuntimeError("M1064 requires native Rust engine")
    if PROGRESS.exists() or PROFILE.exists() or SELECTION.exists():
        raise RuntimeError("M1064 output exists; one attempt only")
    freeze = verify_freeze()
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    rows = []
    with PROGRESS.open("x", encoding="utf-8") as stream:
        for seed in SEEDS:
            for candidate_player in (0, 1):
                row = play_game(seed, candidate_player, lexicon)
                row["git_head"] = freeze["git_head"]
                stream.write(json.dumps(row, sort_keys=True) + "\n")
                stream.flush()
                os.fsync(stream.fileno())
                # Store a compact status after each durable game record.
                rows.append(row)
                print(json.dumps({"seed": seed, "candidate_player": candidate_player,
                                  "terminal": row["terminal"],
                                  "candidate_points": row["candidate_points"]}), flush=True)
    analysis = cluster_bootstrap(rows)
    selected = select_replays(rows)
    candidate_events = [event for game in rows for event in game["trace"]
                        if event["actor"] == "candidate"]
    activated_eligible = [event for event in candidate_events
                          if len(event.get("candidate_root_visit_counts", [])) >= 2]
    multi_root_decisions = sum(event.get("candidate_roots_visited", 0) >= 2
                               for event in activated_eligible)
    activation_rate = (multi_root_decisions / len(activated_eligible)
                       if activated_eligible else 0.0)
    activation = {
        "candidate_decisions": len(candidate_events),
        "eligible_decisions_with_at_least_two_admitted_roots": len(activated_eligible),
        "multi_root_activated_decisions": multi_root_decisions,
        "activation_rate": activation_rate,
        "gate_at_least_90_percent": activation_rate >= 0.90,
    }
    PROFILE.write_text(json.dumps({
        "experiment_id": "M-1064", "status": "COMPLETE", "seed_block": [SEEDS[0], SEEDS[-1]],
        "game_count": len(rows), "complete_games": sum(row["complete"] for row in rows),
        "candidate_wins": sum(row["candidate_points"] == 1.0 for row in rows),
        "draws": sum(row["candidate_points"] == 0.5 for row in rows),
        "candidate_losses": sum(row["candidate_points"] == 0.0 for row in rows),
        "clock_forfeits": sum(row["terminal"] == "clock_forfeit" for row in rows),
        "spread_games": [row["candidate_spread"] for row in rows if row["candidate_spread"] is not None],
        "candidate_clock_used_ms": sum(row["candidate_clock_used_ms"] for row in rows),
        "champion_clock_used_ms": sum(row["champion_clock_used_ms"] for row in rows),
        "whole_game_wall_ms": sum(row["game_wall_ms"] for row in rows),
        "candidate_depth2_trials_full": sum(event.get("depth2_trials_full", 0) for event in candidate_events),
        "candidate_depth2_trials_fallback": sum(event.get("depth2_trials_fallback", 0) for event in candidate_events),
        "candidate_depth2_cap_hits": sum(event.get("depth2_cap_hits", 0) for event in candidate_events),
        "multi_root_activation": activation,
        "analysis": analysis,
    }, indent=2) + "\n", encoding="utf-8")
    SELECTION.write_text(json.dumps(selected, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"experiment_id": "M-1064", "status": "COMPLETE",
                      "wd_score_rate": analysis["mean_wd_score_rate"],
                      "ci95": analysis["bootstrap_95_percentile_ci"],
                      "clock_forfeits": sum(row["terminal"] == "clock_forfeit" for row in rows)}, sort_keys=True),
          flush=True)


if __name__ == "__main__":
    if len(sys.argv) == 2 and sys.argv[1] == "--pilot":
        pilot()
    elif len(sys.argv) == 1:
        run_match()
    else:
        raise SystemExit("usage: m1064_budget96_clock_aware_selfplay.py [--pilot]")
