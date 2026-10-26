"""EX-035: frozen score filter on held-out seeds. The rule is not refit."""


from __future__ import annotations
from scrabble_engine.repo_layout import AI_VAULT_ROOT, ENGINE_ROOT, REPO_ROOT

import json
import os
import subprocess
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
    BOOTSTRAP_DRAWS,
    BUDGET_SECONDS,
    MIN_GAMES,
    MIN_POSITIONS,
    STAGES,
    champion_defaults_ok,
    cluster_mean_interval,
    evaluate_position,
    leave_one_out_sensitive,
    primary_rows,
)

SEED_BASE = 20261640
GAME_INDICES = tuple(range(10))
BOOTSTRAP_SEED = 20261650
OUT = AI_VAULT_ROOT / "experiments" / "EX-035_score_filter_2026-10-14.json"


def game_seed(index: int) -> int:
    return SEED_BASE + index


def seed_span() -> tuple[int, int]:
    return game_seed(GAME_INDICES[0]), game_seed(GAME_INDICES[-1])


def reject_score_sacrifice(row: dict) -> bool:
    """Same-position scores only. True when the filter changes the search move to the heuristic move."""
    return bool(row.get("override")) and float(row["search_score"]) < float(row["heuristic_score"])


def apply_frozen_rule(rows: list[dict]) -> list[dict]:
    scored = []
    for row in primary_rows(rows):
        copy = dict(row)
        reject = reject_score_sacrifice(row)
        copy["filter_reject"] = reject
        copy["policy_margin"] = 0.0 if reject or not row.get("override") else float(row["margin"])
        copy["unfiltered_margin"] = float(row["margin"])
        scored.append(copy)
    return scored


def _label(rows: list[dict], key: str) -> dict:
    interval = cluster_mean_interval(rows, seed=BOOTSTRAP_SEED, draws=BOOTSTRAP_DRAWS, value_key=key)
    sensitivity = leave_one_out_sensitive(
        [{"game_index": row["game_index"], "margin": row[key]} for row in rows]
    )
    games = interval["games"]
    positions = len(rows)
    ci = interval["ci95"]
    mean = interval["mean"]
    if positions < MIN_POSITIONS or games < MIN_GAMES or ci is None or mean is None:
        label = "INCONCLUSIVE"
    elif ci[0] > 0 and mean > 0:
        label = "INCONCLUSIVE" if sensitivity["sensitive"] else "BENEFIT"
    elif ci[1] < 0 and mean < 0:
        label = "INCONCLUSIVE" if sensitivity["sensitive"] else "HARM"
    else:
        label = "INCONCLUSIVE"
    return {"mean": mean, "ci95": ci, "label": label, "sensitivity": sensitivity, "positions": positions, "games": games}


def _by_game(rows: list[dict]) -> list[dict]:
    grouped: dict[int, list[dict]] = {}
    for row in rows:
        grouped.setdefault(int(row["game_index"]), []).append(row)
    report = []
    for game_index in sorted(grouped):
        items = grouped[game_index]
        report.append({
            "game_index": game_index,
            "game_seed": items[0].get("game_seed"),
            "positions": len(items),
            "filter_activations": sum(1 for row in items if row["filter_reject"]),
            "policy_mean": sum(row["policy_margin"] for row in items) / len(items),
            "unfiltered_mean": sum(row["unfiltered_margin"] for row in items) / len(items),
            "role": "exploratory",
        })
    return report


def _by_stage(rows: list[dict]) -> dict:
    report = {}
    for stage in STAGES:
        subset = [row for row in rows if row.get("stage") == stage]
        block = _label(subset, "policy_margin") if len({row["game_index"] for row in subset}) >= 2 else {
            "mean": None, "ci95": None, "label": "INCONCLUSIVE", "positions": len(subset), "games": len({row["game_index"] for row in subset}),
        }
        if block["positions"] < 20 or block["games"] < 8:
            block["label"] = "UNDERPOWERED"
        block["role"] = "exploratory"
        report[stage] = block
    return report


def summarize(rows: list[dict], *, invalid: int) -> dict:
    scored = apply_frozen_rule(rows)
    activations = sum(1 for row in scored if row["filter_reject"])
    overrides = sum(1 for row in scored if row.get("override"))
    return {
        "primary": _label(scored, "policy_margin"),
        "unfiltered": _label(scored, "unfiltered_margin"),
        "filter_activations": activations,
        "overrides": overrides,
        "activation_rate": (activations / len(scored)) if scored else None,
        "changed_moves": activations,
        "invalid": invalid,
        "by_game": _by_game(scored),
        "by_stage": _by_stage(scored),
        "champion_change_authorized": False,
        "strength_match_authorized": False,
    }


def play_game(lexicon, game_index: int) -> dict:
    seed = game_seed(game_index)
    game = Game.new(lexicon, seed=seed, endgame_mode=ENDGAME_DOUBLE)
    heuristic = HeuristicAgent()
    rows = []
    ply = 0
    while game.end_reason is None and ply < TURN_GUARD:
        view = game.public_view()
        applied = heuristic.choose(view)
        row = evaluate_position(game, game_index=game_index, game_seed=seed, ply=ply, search_starts=False)
        row["applied"] = notation(view.board, applied)
        row["trajectory"] = "heuristic_heuristic"
        rows.append(row)
        game.apply(applied)
        ply += 1
    return {"game_index": game_index, "game_seed": seed, "end_reason": game.end_reason, "plies": ply, "rows": rows}


def _git() -> dict:
    rev = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    dirty = bool(subprocess.check_output(["git", "status", "--porcelain"], cwd=ROOT, text=True).strip())
    return {"rev": rev, "dirty": dirty}


def run() -> dict:
    if not champion_defaults_ok():
        raise SystemExit("champion defaults changed; refusing to run")
    if os.environ.get("SCRABBLE_NATIVE") != "1":
        raise SystemExit("EX-035 measurement requires SCRABBLE_NATIVE=1")
    if seed_span() != (20261640, 20261649):
        raise SystemExit("held-out seed span drifted")
    if OUT.exists():
        raise SystemExit(f"refusing to overwrite {OUT}")
    started = time.perf_counter()
    lexicon = get_cached_lexicon(str(ROOT / "lexicons" / "enable1.txt"))
    games = []
    game_seconds = []
    stopped = False
    for index in GAME_INDICES:
        if time.perf_counter() - started > BUDGET_SECONDS:
            stopped = True
            break
        game_started = time.perf_counter()
        games.append(play_game(lexicon, index))
        game_seconds.append(time.perf_counter() - game_started)
    wall = time.perf_counter() - started
    rows = [row for game in games for row in game["rows"]]
    invalid = sum(1 for row in rows if row.get("status") != "ok" or row.get("margin") is None)
    if stopped or len(games) != len(GAME_INDICES):
        summary = None
        result = "STOPPED_AT_RUNTIME_GATE"
    else:
        summary = summarize(rows, invalid=invalid)
        result = summary["primary"]["label"]
    payload = {
        "experiment": "EX-035",
        "result": result,
        "rule": "reject_override_when_search_immediate_score_is_lower",
        "rule_refit": False,
        "seed_first": seed_span()[0],
        "seed_last": seed_span()[1],
        "bootstrap_seed": BOOTSTRAP_SEED,
        "wall_seconds": wall,
        "game_seconds": game_seconds,
        "budget_seconds": BUDGET_SECONDS,
        "invalid": invalid,
        "champion_change_authorized": False,
        "champion_defaults_ok": True,
        "git": _git(),
        "games": [
            {"game_index": game["game_index"], "game_seed": game["game_seed"], "end_reason": game["end_reason"], "plies": game["plies"]}
            for game in games
        ],
        "summary": summary,
        "positions": rows,
    }
    OUT.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    primary = None if summary is None else summary["primary"]
    print(json.dumps({
        "result": result,
        "wall_seconds": wall,
        "games": len(games),
        "invalid": invalid,
        "primary": primary,
        "activations": None if summary is None else summary["filter_activations"],
        "unfiltered": None if summary is None else summary["unfiltered"]["mean"],
    }, indent=2))
    return payload


def main() -> None:
    run()


if __name__ == "__main__":
    main()
