"""EX-033: EX-032 workflow with a 10-game main sample.

The sample size and the stage minimums are fixed. A stage that misses 8 games
or 20 primary positions stays ``UNDERPOWERED``. Pilot margins are not classified.
"""


from __future__ import annotations
from scrabble_engine.repo_layout import AI_VAULT_ROOT, ENGINE_ROOT, REPO_ROOT

import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scrabble_engine.agents import HeuristicAgent
from scrabble_engine.game import ENDGAME_DOUBLE, TURN_GUARD, Game
from scrabble_engine.lexicon import get_cached_lexicon
from scrabble_engine.moves import notation
from scripts.ex031_stage_margin import (
    BUDGET_SECONDS,
    MIN_STAGE_GAMES,
    MIN_STAGE_POSITIONS,
    SAFETY,
    STAGES,
    champion_defaults_ok,
    classify,
    evaluate_position,
    fingerprint,
    primary_rows,
)

SEED_BASE = 20261610
PILOT_INDICES = (0, 1)
MAIN_INDICES = tuple(range(2, 12))
BOOTSTRAP_SEED = 20261630
HELD_OUT_BASE = 20261640
EXPERIMENT = "EX-033"


def game_seed(index: int) -> int:
    return SEED_BASE + index


def seed_span() -> tuple[int, int]:
    return game_seed(PILOT_INDICES[0]), game_seed(MAIN_INDICES[-1])


def projected_main_seconds(pilot_wall: float) -> float:
    return (pilot_wall / len(PILOT_INDICES)) * len(MAIN_INDICES) * SAFETY


def gate_allows_main(pilot_wall: float) -> bool:
    return projected_main_seconds(pilot_wall) + pilot_wall <= BUDGET_SECONDS


def stage_forecast(rows: list[dict], main_games: int = len(MAIN_INDICES)) -> dict:
    """Scale pilot counts to the locked main sample. Does not read margins."""
    selected = primary_rows(rows)
    pilot_games = sorted({int(row["game_index"]) for row in selected})
    pilot_n = len(pilot_games)
    forecast = {}
    for stage in STAGES:
        subset = [row for row in selected if row["stage"] == stage]
        games = sorted({int(row["game_index"]) for row in subset})
        positions = len(subset)
        expected_positions = None if pilot_n == 0 else positions / pilot_n * main_games
        every_pilot_game = pilot_n > 0 and len(games) == pilot_n
        expected_games = main_games if every_pilot_game else None
        positions_ok = expected_positions is not None and expected_positions >= MIN_STAGE_POSITIONS
        games_ok = expected_games is not None and expected_games >= MIN_STAGE_GAMES
        forecast[stage] = {
            "pilot_positions": positions,
            "pilot_games": len(games),
            "expected_positions": expected_positions,
            "expected_games": expected_games,
            "attainable": positions_ok and games_ok,
            "shortfall": None if positions_ok and games_ok else "UNDERPOWERED",
        }
    return {
        "main_games": main_games,
        "min_games": MIN_STAGE_GAMES,
        "min_positions": MIN_STAGE_POSITIONS,
        "stages": forecast,
        "note": "Count forecast only. A miss is unlabeled, not evidence against search.",
    }


def play_heuristic_game(lexicon, game_index: int) -> dict:
    seed = game_seed(game_index)
    game = Game.new(lexicon, seed=seed, endgame_mode=ENDGAME_DOUBLE)
    heuristic = HeuristicAgent()
    rows = []
    ply = 0
    while game.end_reason is None and ply < TURN_GUARD:
        view = game.public_view()
        applied = heuristic.choose(view)
        row = evaluate_position(
            game,
            game_index=game_index,
            game_seed=seed,
            ply=ply,
            search_starts=False,
        )
        row["applied"] = notation(view.board, applied)
        row["trajectory"] = "heuristic_heuristic"
        row["trajectory_seat"] = "heuristic"
        rows.append(row)
        game.apply(applied)
        ply += 1
    return {
        "game_index": game_index,
        "game_seed": seed,
        "search_starts": False,
        "trajectory": "heuristic_heuristic",
        "end_reason": game.end_reason,
        "plies": ply,
        "rows": rows,
    }


def replay_fingerprints(lexicon, game_index: int) -> list[str]:
    seed = game_seed(game_index)
    game = Game.new(lexicon, seed=seed, endgame_mode=ENDGAME_DOUBLE)
    heuristic = HeuristicAgent()
    prints = []
    ply = 0
    while game.end_reason is None and ply < TURN_GUARD:
        prints.append(fingerprint(game))
        view = game.public_view()
        game.apply(heuristic.choose(view))
        ply += 1
    return prints


def _git() -> dict:
    import subprocess

    rev = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    dirty = bool(subprocess.check_output(["git", "status", "--porcelain"], cwd=ROOT, text=True).strip())
    return {"rev": rev, "dirty": dirty}


def _write(path: Path, payload: dict) -> None:
    if path.exists():
        raise SystemExit(f"refusing to overwrite {path}")
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")


def run_phase(phase: str) -> dict:
    if phase not in ("pilot", "main"):
        raise SystemExit(f"unknown phase {phase}")
    if not champion_defaults_ok():
        raise SystemExit("champion defaults changed; refusing to run")
    if os.environ.get("SCRABBLE_NATIVE") != "1":
        raise SystemExit("EX-033 measurement requires SCRABBLE_NATIVE=1")
    if seed_span() != (20261610, 20261621) or len(MAIN_INDICES) != 10:
        raise SystemExit("sample size or seed span drifted from the preregistration")
    experiments = AI_VAULT_ROOT / "experiments"
    pilot_path = experiments / "EX-033_stage_margin_pilot_2026-10-14.json"
    main_path = experiments / "EX-033_stage_margin_main_2026-10-14.json"
    summary_path = experiments / "EX-033_stage_margin_summary_2026-10-14.json"
    indices = PILOT_INDICES if phase == "pilot" else MAIN_INDICES
    out = pilot_path if phase == "pilot" else main_path
    if out.exists():
        raise SystemExit(f"refusing to overwrite {out}")
    pilot_wall = 0.0
    forecast = None
    if phase == "main":
        if not pilot_path.exists():
            raise SystemExit("pilot artifact missing; refusing main")
        pilot = json.loads(pilot_path.read_text(encoding="utf-8"))
        if pilot.get("disposition") != "PILOT_ONLY":
            raise SystemExit(f"pilot disposition {pilot.get('disposition')}; refusing main")
        pilot_wall = float(pilot["wall_seconds"])
        forecast = stage_forecast(pilot.get("positions") or [])
        projected = projected_main_seconds(pilot_wall)
        if not gate_allows_main(pilot_wall):
            payload = {
                "experiment": EXPERIMENT,
                "phase": "main",
                "disposition": "STOPPED_AT_RUNTIME_GATE",
                "result": "STOPPED_AT_RUNTIME_GATE",
                "pilot_wall_seconds": pilot_wall,
                "projected_main_seconds": projected,
                "combined_seconds": projected + pilot_wall,
                "budget_seconds": BUDGET_SECONDS,
                "pre_main_forecast": forecast,
                "champion_change_authorized": False,
                "git": _git(),
            }
            _write(main_path, payload)
            return payload
    started = time.perf_counter()
    lexicon = get_cached_lexicon(str(ROOT / "lexicons" / "enable1.txt"))
    lexicon_seconds = time.perf_counter() - started
    games = []
    game_seconds: list[float] = []
    replay_seconds = 0.0
    stopped = False
    invalid_replay = False
    for game_index in indices:
        elapsed = time.perf_counter() - started
        if phase == "main" and pilot_wall + elapsed > BUDGET_SECONDS:
            stopped = True
            break
        game_started = time.perf_counter()
        games.append(play_heuristic_game(lexicon, game_index))
        if phase == "pilot" and game_index == PILOT_INDICES[0]:
            replay_started = time.perf_counter()
            expected = replay_fingerprints(lexicon, game_index)
            replay_seconds += time.perf_counter() - replay_started
            actual = [row["fingerprint"] for row in games[-1]["rows"]]
            if expected != actual:
                invalid_replay = True
                game_seconds.append(time.perf_counter() - game_started)
                break
        game_seconds.append(time.perf_counter() - game_started)
    wall = time.perf_counter() - started
    rows = [row for game in games for row in game["rows"]]
    if phase == "pilot":
        forecast = stage_forecast(rows)
    if invalid_replay:
        disposition = "INVALID"
        result = "INVALID"
        summary = None
    elif stopped or (phase == "main" and len(games) != len(MAIN_INDICES)):
        disposition = "STOPPED_AT_RUNTIME_GATE"
        result = "STOPPED_AT_RUNTIME_GATE"
        summary = None
    elif phase == "pilot":
        disposition = "PILOT_ONLY"
        result = "PILOT_ONLY"
        summary = None
    else:
        disposition = "COMPLETE"
        summary = classify(rows, bootstrap_seed=BOOTSTRAP_SEED)
        result = summary["result"]
    payload = {
        "experiment": EXPERIMENT,
        "phase": phase,
        "disposition": disposition,
        "result": result,
        "backend": "native",
        "seed_base": SEED_BASE,
        "seed_first": seed_span()[0],
        "seed_last": seed_span()[1],
        "main_games_locked": len(MAIN_INDICES),
        "indices": list(indices if not stopped and not invalid_replay else [game["game_index"] for game in games]),
        "game_seeds": [game["game_seed"] for game in games],
        "held_out_base_not_run": HELD_OUT_BASE,
        "bootstrap_seed": BOOTSTRAP_SEED,
        "budget_seconds": BUDGET_SECONDS,
        "wall_seconds": wall,
        "lexicon_seconds": lexicon_seconds,
        "replay_seconds": replay_seconds,
        "game_seconds": game_seconds,
        "pilot_wall_seconds": pilot_wall if phase == "main" else wall,
        "projected_main_seconds": projected_main_seconds(wall) if phase == "pilot" else projected_main_seconds(pilot_wall),
        "combined_seconds": (projected_main_seconds(wall) + wall) if phase == "pilot" else (projected_main_seconds(pilot_wall) + pilot_wall),
        "gate_allows_main": gate_allows_main(wall) if phase == "pilot" else gate_allows_main(pilot_wall),
        "pre_main_forecast": forecast,
        "champion_change_authorized": False,
        "champion_defaults_ok": champion_defaults_ok(),
        "trajectory": "heuristic_heuristic",
        "lexicon": "enable1.txt",
        "git": _git(),
        "config": {
            "candidates": 6,
            "trials": 4,
            "rollout_depth": 1,
            "rollout_utility": "legacy",
            "reply_eval": "max_score",
            "exact_endgame": True,
            "pair_trial_samples": False,
            "isolated_trial_sampling": False,
            "decision_trace_analysis_only": True,
            "analysis_seed": "game_seed * 1009 + ply",
            "min_games": 8,
            "min_stage_games": MIN_STAGE_GAMES,
            "min_positions": 30,
            "min_stage_positions": MIN_STAGE_POSITIONS,
        },
        "games": [
            {
                "game_index": game["game_index"],
                "game_seed": game["game_seed"],
                "trajectory": game["trajectory"],
                "end_reason": game["end_reason"],
                "plies": game["plies"],
                "seconds": game_seconds[offset] if offset < len(game_seconds) else None,
            }
            for offset, game in enumerate(games)
        ],
        "positions": rows,
        "summary": summary,
    }
    _write(out, payload)
    if phase == "main" and summary is not None:
        _write(
            summary_path,
            {
                "experiment": EXPERIMENT,
                "summary": summary,
                "pre_main_forecast": forecast,
                "wall_seconds": wall,
                "pilot_wall_seconds": pilot_wall,
                "git": payload["git"],
            },
        )
    return payload


def main() -> None:
    phase = sys.argv[1] if len(sys.argv) > 1 else "pilot"
    payload = run_phase(phase)
    forecast = payload.get("pre_main_forecast") or {}
    print(json.dumps({
        "phase": payload["phase"],
        "disposition": payload["disposition"],
        "result": payload["result"],
        "wall_seconds": payload.get("wall_seconds"),
        "lexicon_seconds": payload.get("lexicon_seconds"),
        "replay_seconds": payload.get("replay_seconds"),
        "game_seconds": payload.get("game_seconds"),
        "projected_main_seconds": payload.get("projected_main_seconds"),
        "combined_seconds": payload.get("combined_seconds"),
        "gate_allows_main": payload.get("gate_allows_main"),
        "positions": len(payload.get("positions") or []),
        "forecast": {
            stage: {
                "attainable": info["attainable"],
                "expected_positions": info["expected_positions"],
                "pilot_positions": info["pilot_positions"],
                "pilot_games": info["pilot_games"],
            }
            for stage, info in (forecast.get("stages") or {}).items()
        },
    }, indent=2))


if __name__ == "__main__":
    main()
