"""M-208: reply-ply calibration metrics on v2b harvest rows (offline fit)."""

from __future__ import annotations

import json
import random
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from .repo_layout import AI_VAULT_ROOT
from .agents import _board_after
from .cgp_parity_audit import (
    default_macondo_paths,
    ex182_search_agent,
    simming_opponent_setup,
)
from .evaluate import equity, tie_key
from .game import Game
from .lexicon import default_lexicon_path, get_cached_lexicon
from .macondo_match import _MacondoAgent
from .moves import generate_plays, generate_plays_best, notation
from .rules import IllegalMove
from .search_sampling import mix_seed, sample_opponent_rack
from .tiles import Tile

WEIGHT_GRID = (0.0, 0.15, 0.25, 0.35, 0.5, 0.65, 1.0)
HELD_OUT_SEED = 20263575
FORBIDDEN_FIT_SEEDS = frozenset(range(20263671, 20263681))


@dataclass(frozen=True, slots=True)
class ReplyPlyLabels:
    max_score_notation: str | None
    max_equity_notation: str | None
    macondo_notation: str | None
    max_score_matches: bool
    max_equity_matches: bool


def macondo_paths_from_repo(repo_root: Path) -> tuple[Path, Path, Path]:
    return default_macondo_paths(repo_root)


def _find_move_by_notation(view, target: str):
    for move in generate_plays(view.board, view.rack, view.lexicon):
        if notation(view.board, move) == target:
            return move
    return None


def load_timeline_by_game(path: Path) -> dict[tuple[int, int], list[dict[str, Any]]]:
    """Index timeline JSONL by (seed, game_index), sorted by game turn_index."""
    by_game: dict[tuple[int, int], list[dict[str, Any]]] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        row = json.loads(line)
        key = (int(row["seed"]), int(row["game_index"]))
        by_game.setdefault(key, []).append(row)
    for key in by_game:
        by_game[key].sort(key=lambda r: int(r["turn_index"]))
    return by_game


def _public_view_matches(view, record: dict[str, Any]) -> bool:
    if view.player != int(record.get("player", view.player)):
        return False
    if view.bag_count != int(record.get("bag_count", -1)):
        return False
    if view.board.tile_count() != int(record.get("placed_tiles", -1)):
        return False
    scores = record.get("scores")
    if scores is not None and list(view.scores) != list(scores):
        return False
    rack_len = record.get("rack_len")
    if rack_len is not None and len(view.rack) != int(rack_len):
        return False
    return True


def _replay_timeline_to_public_view(
    row: dict[str, Any],
    plies: list[dict[str, Any]],
    *,
    lexicon,
) -> Any:
    target_pv = row.get("public_view") or {}
    search_seat = int(row["search_seat"])
    game = Game.new(lexicon, seed=int(row["seed"]))

    if game.turn == search_seat and _public_view_matches(game.public_view(search_seat), target_pv):
        return game.public_view(search_seat)

    for ply in plies:
        player = int(ply["player"])
        if game.turn != player:
            raise RuntimeError(
                f"timeline/player mismatch seed={row['seed']} ply={ply['turn_index']} "
                f"game.turn={game.turn} row.player={player}"
            )
        move = _find_move_by_notation(game.public_view(), ply["notation"])
        if move is None:
            raise IllegalMove(f"timeline move not legal: {ply['notation']}")
        game.apply(move)
        if game.turn == search_seat and _public_view_matches(game.public_view(search_seat), target_pv):
            return game.public_view(search_seat)

    raise RuntimeError(f"no position in this timeline matches harvest public_view seed={row['seed']}")


def _view_at_harvest_from_timeline(
    row: dict[str, Any],
    timeline: dict[tuple[int, int], list[dict[str, Any]]],
    *,
    lexicon,
) -> Any:
    """PublicView at harvested search decision (before ``chosen`` is applied)."""
    seed = int(row["seed"])
    game_index = int(row.get("game_index", 0))
    ordered_keys = [k for k in timeline if k[0] == seed]
    ordered_keys.sort(key=lambda k: (0 if k[1] == game_index else 1, k[1]))

    if not ordered_keys:
        raise KeyError(f"no timeline for seed={seed}")

    last_error: Exception | None = None
    for key in ordered_keys:
        try:
            return _replay_timeline_to_public_view(row, timeline[key], lexicon=lexicon)
        except (RuntimeError, IllegalMove) as exc:
            last_error = exc
            continue
    raise RuntimeError(f"no timeline game matches harvest row seed={seed}: {last_error}")


def macondo_search_views_for_seed(
    seed: int,
    search_seat: int,
    *,
    macondo_exe: Path,
    macondo_cwd: Path,
    lua_script: Path | None,
    cgp_bot_exe: Path | None,
    lexicon,
    max_search_turns: int = 64,
) -> dict[int, Any]:
    """One Macondo replay per seed: map search ``turn_index`` → decision PublicView."""
    spec, _, _ = simming_opponent_setup(macondo_cwd)
    search_agent = ex182_search_agent(seed)
    game = Game.new(lexicon, seed=seed)
    views: dict[int, Any] = {}
    search_decisions = 0

    while not game.over and search_decisions < max_search_turns:
        player = game.turn
        view = game.public_view()
        if player == search_seat:
            views[search_decisions] = view
            move = search_agent.choose(view)
            search_decisions += 1
        else:
            inner = _MacondoAgent(
                game,
                spec=spec,
                macondo_exe=macondo_exe,
                macondo_cwd=macondo_cwd,
                lua_script=lua_script,
                cgp_bot_exe=cgp_bot_exe,
            )
            move = inner.choose(view)
        game.apply(move)

    return views


def _view_at_harvest_from_macondo(
    row: dict[str, Any],
    *,
    macondo_views: dict[int, Any] | None,
    macondo_exe: Path,
    macondo_cwd: Path,
    lua_script: Path | None,
    cgp_bot_exe: Path | None,
    lexicon,
) -> Any:
    target_turn = int(row["turn_index"])
    if macondo_views is not None and target_turn in macondo_views:
        return macondo_views[target_turn]
    raise RuntimeError(f"macondo replay missing search turn {target_turn} seed={row['seed']}")


def _reply_notations_after_move(
    after,
    sampled: list[Tile],
    lexicon,
) -> tuple[str | None, str | None]:
    rack = tuple(sampled)
    best_score = generate_plays_best(after, rack, lexicon)
    ms_note = notation(after, best_score.best) if best_score.best else None
    reply_plays = generate_plays(after, rack, lexicon)
    if not reply_plays:
        return ms_note, None
    eq_move = max(
        reply_plays,
        key=lambda move: (equity(after, rack, move, lexicon_name=lexicon.name), move.score, tie_key(move)),
    )
    eq_note = notation(after, eq_move)
    return ms_note, eq_note


def calibration_trial_rack(view, row: dict[str, Any]) -> list[Tile]:
    """Fixed rack for reply ply (seed, turn_index, trial 0)."""
    seed = int(row["seed"])
    turn_index = int(row["turn_index"])
    rng = random.Random(mix_seed(seed, turn_index, 0))
    return sample_opponent_rack(view.unseen, view.opponent_rack_size, rng)


def replay_reply_ply_labels(
    row: dict[str, Any],
    *,
    timeline: dict[tuple[int, int], list[dict[str, Any]]],
    macondo_ctx: tuple[Path, Path, Path | None, Path | None] | None = None,
    macondo_views: dict[int, Any] | None = None,
    lexicon=None,
) -> ReplyPlyLabels:
    """Replay to harvested search decision; compare reply-ply notations to macondo_reply."""
    macondo_reply = row.get("macondo_reply") or {}
    macondo_notation = macondo_reply.get("notation")
    if not macondo_notation:
        return ReplyPlyLabels(None, None, None, False, False)

    if lexicon is None:
        lexicon = get_cached_lexicon(default_lexicon_path())

    chosen_notation = (row.get("chosen") or {}).get("notation")
    if not chosen_notation:
        raise ValueError("harvest row missing chosen.notation")

    try:
        view = _view_at_harvest_from_timeline(row, timeline, lexicon=lexicon)
    except (RuntimeError, KeyError, IllegalMove):
        if macondo_ctx is None:
            raise
        macondo_exe, macondo_cwd, lua_script, cgp_bot = macondo_ctx
        view = _view_at_harvest_from_macondo(
            row,
            macondo_views=macondo_views,
            macondo_exe=macondo_exe,
            macondo_cwd=macondo_cwd,
            lua_script=lua_script,
            cgp_bot_exe=cgp_bot,
            lexicon=lexicon,
        )
    move = _find_move_by_notation(view, chosen_notation)
    if move is None:
        raise IllegalMove(f"chosen move not legal: {chosen_notation}")
    sampled = calibration_trial_rack(view, row)
    after = _board_after(view.board, move)
    ms_note, eq_note = _reply_notations_after_move(after, sampled, view.lexicon)
    return ReplyPlyLabels(
        max_score_notation=ms_note,
        max_equity_notation=eq_note,
        macondo_notation=macondo_notation,
        max_score_matches=ms_note == macondo_notation,
        max_equity_matches=eq_note == macondo_notation,
    )


def stub_blend_match_fraction(eq_match: bool, ms_match: bool, weight: float) -> float:
    """Per-row proxy for blended reply vs Macondo label (offline grid)."""
    if eq_match and ms_match:
        return 1.0
    if eq_match:
        return weight
    if ms_match:
        return 1.0 - weight
    return 0.0


def aggregate_reply_metrics(rows: list[dict[str, Any]], labels: list[ReplyPlyLabels]) -> dict[str, Any]:
    if len(rows) != len(labels):
        raise ValueError("rows and labels length mismatch")

    labeled = [(r, lab) for r, lab in zip(rows, labels) if lab.macondo_notation]
    n = len(labeled)
    if n == 0:
        raise ValueError("no macondo_reply rows")

    ms_matches = sum(1 for _, lab in labeled if lab.max_score_matches)
    eq_matches = sum(1 for _, lab in labeled if lab.max_equity_matches)
    ms_rate = ms_matches / n
    eq_rate = eq_matches / n

    chosen_equals_reply = 0
    for row, lab in labeled:
        chosen = (row.get("chosen") or {}).get("notation")
        if chosen and chosen == lab.macondo_notation:
            chosen_equals_reply += 1

    grid_scores: dict[str, float] = {}
    best_w = 0.0
    best_rate = -1.0
    for w in WEIGHT_GRID:
        total = sum(
            stub_blend_match_fraction(lab.max_equity_matches, lab.max_score_matches, w)
            for _, lab in labeled
        )
        rate = total / n
        grid_scores[f"{w:.2f}"] = round(rate, 4)
        if rate > best_rate or (rate == best_rate and w < best_w):
            best_rate = rate
            best_w = w

    return {
        "n_macondo_reply_rows": n,
        "rollout_max_score_reply_match_rate": round(ms_rate, 4),
        "rollout_max_equity_reply_match_rate": round(eq_rate, 4),
        "chosen_equals_reply_rate": round(chosen_equals_reply / n, 4),
        "weight_grid_proxy_match_rate": grid_scores,
        "proposed_search_depth2_macondo_reply_weight": best_w,
        "proposed_knob": "search_depth2_macondo_reply_weight",
        "proposed_knob_value": best_w,
    }


def default_timeline_path(repo_root: Path) -> Path:
    return (
        AI_VAULT_ROOT
        / "experiments"
        / "traces"
        / "M-146-ex196-batch.jsonl"
    )


def fit_v3_reply_rows(
    rows: list[dict[str, Any]],
    *,
    repo_root: Path,
    timeline_path: Path | None = None,
    require_seeds: set[int] | None = None,
) -> tuple[list[ReplyPlyLabels], dict[str, Any]]:
    if require_seeds:
        bad = {int(r["seed"]) for r in rows} & FORBIDDEN_FIT_SEEDS
        if bad:
            raise ValueError(f"forbidden fit seeds: {sorted(bad)}")
        for r in rows:
            if int(r["seed"]) not in require_seeds:
                raise ValueError(f"seed {r['seed']} not in train set")

    tpath = timeline_path or default_timeline_path(repo_root)
    if not tpath.is_file():
        raise FileNotFoundError(f"timeline missing: {tpath}")
    timeline = load_timeline_by_game(tpath)
    lexicon = get_cached_lexicon(default_lexicon_path())
    macondo_exe, macondo_cwd, lua_script = macondo_paths_from_repo(repo_root)
    macondo_ctx: tuple[Path, Path, Path | None, Path | None] | None = None
    if macondo_exe.is_file():
        _, _, cgp_bot = simming_opponent_setup(macondo_cwd)
        macondo_ctx = (macondo_exe, macondo_cwd, lua_script, cgp_bot)

    macondo_by_seed: dict[int, dict[int, Any]] = {}
    if macondo_ctx is not None:
        macondo_exe, macondo_cwd, lua_script, cgp_bot = macondo_ctx
        seeds = sorted({int(r["seed"]) for r in rows if r.get("macondo_reply")})
        for seed in seeds:
            search_seat = int(
                next(r["search_seat"] for r in rows if int(r["seed"]) == seed)
            )
            macondo_by_seed[seed] = macondo_search_views_for_seed(
                seed,
                search_seat,
                macondo_exe=macondo_exe,
                macondo_cwd=macondo_cwd,
                lua_script=lua_script,
                cgp_bot_exe=cgp_bot,
                lexicon=lexicon,
            )

    labels: list[ReplyPlyLabels] = []
    cache: dict[tuple[int, int, int], ReplyPlyLabels] = {}
    skipped: list[dict[str, Any]] = []

    for row in rows:
        if not row.get("macondo_reply"):
            labels.append(
                ReplyPlyLabels(None, None, None, False, False),
            )
            continue
        key = (int(row["seed"]), int(row.get("game_index", 0)), int(row["turn_index"]))
        try:
            if key not in cache:
                cache[key] = replay_reply_ply_labels(
                    row,
                    timeline=timeline,
                    macondo_ctx=macondo_ctx,
                    macondo_views=macondo_by_seed.get(int(row["seed"])),
                    lexicon=lexicon,
                )
            labels.append(cache[key])
        except (IllegalMove, RuntimeError, KeyError) as exc:
            skipped.append(
                {
                    "seed": row.get("seed"),
                    "turn_index": row.get("turn_index"),
                    "chosen": (row.get("chosen") or {}).get("notation"),
                    "error": str(exc),
                }
            )
            labels.append(ReplyPlyLabels(None, None, None, False, False))

    fit_rows = [r for r in rows if r.get("macondo_reply")]
    fit_labels = [
        lab
        for r, lab in zip(rows, labels)
        if r.get("macondo_reply") and lab.macondo_notation and lab.max_score_notation is not None
    ]
    fit_rows = [
        r
        for r, lab in zip(rows, labels)
        if r.get("macondo_reply") and lab.macondo_notation and lab.max_score_notation is not None
    ]
    if not fit_rows:
        raise ValueError(f"no replayable macondo_reply rows (skipped={len(skipped)})")

    summary = aggregate_reply_metrics(fit_rows, fit_labels)
    summary["skipped_replay_rows"] = len(skipped)
    if skipped:
        summary["skipped_replay_sample"] = skipped[:5]
    return labels, summary
