"""M-138 / M-99: append-only JSONL trace harvest from simming loss games.

JSONL record schema (one object per line).

**v1** (default):

- ``schema_version`` (int): **1**
- ``harvest_id`` (str): e.g. ``M-138-smoke``
- ``git_revision`` (str)
- ``panel_json`` (str): source bench JSON path
- ``seed`` (int): game seed
- ``game_index`` (int): index in loss-seed list
- ``turn_index`` (int): search decision index in replay
- ``search_seat`` (int): 0 or 1
- ``public_view``: ``bag_count``, ``scores``, ``rack_len``, ``placed_tiles``, ``player``
- ``chosen``: ``notation``, ``score``
- ``search_diagnostics``: ``depth2_cap_hit``, ``depth2_trials_full``, ``depth2_trials_fallback_depth1``,
  ``rollout_elapsed_ms``, ``depth2_equity_gated``
- ``court``: frozen EX-182 kwargs echo

**v2** (``--schema-v2``): adds ``top_candidates`` (list of ``notation``, ``score``, ``equity``)
and ``macondo_reply`` (``null`` in v2a — reply field reserved for v2b).

Output: ``AI_Vault/experiments/traces/<harvest_id>.jsonl`` (append unless ``--overwrite``).
"""


from __future__ import annotations
from scrabble_engine.repo_layout import AI_VAULT_ROOT, ENGINE_ROOT, REPO_ROOT

import argparse
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scrabble_engine.agents import _rank_search_candidates
from scrabble_engine.cgp_parity_audit import (
    default_macondo_paths,
    ex182_search_agent,
    loss_seeds_from_panel_json,
    simming_opponent_setup,
)
from scrabble_engine.evaluate import equity
from scrabble_engine.game import Game, play_match
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.macondo_match import _MacondoAgent
from scrabble_engine.moves import generate_plays, notation

SCHEMA_V1 = 1
SCHEMA_V2 = 2
COURT = {
    "search_rollout_depth": 2,
    "search_rollout_depth_ms_cap": 1200.0,
    "search_candidates": 12,
    "search_trials": 8,
    "search_candidate_pool": "equity_score_union",
    "search_reply_eval": "max_score",
    "search_rollout_utility": "legacy",
}


def _git_rev() -> str:
    return subprocess.check_output(
        ["git", "rev-parse", "--short", "HEAD"], cwd=REPO, text=True
    ).strip()


def _public_view_record(game: Game, seat: int) -> dict:
    view = game.public_view(seat)
    return {
        "bag_count": view.bag_count,
        "scores": list(view.scores),
        "rack_len": len(view.rack),
        "placed_tiles": view.board.tile_count(),
        "player": view.player,
    }


def _top_candidates_snapshot(view, *, k: int = 8) -> list[dict]:
    plays = generate_plays(view.board, view.rack, view.lexicon)
    ranked = _rank_search_candidates(
        plays,
        view,
        candidates=COURT["search_candidates"],
        candidate_pool=COURT["search_candidate_pool"],
    )
    lex = view.lexicon.name
    out: list[dict] = []
    for move in ranked[:k]:
        out.append(
            {
                "notation": notation(view.board, move),
                "score": int(move.score),
                "equity": round(float(equity(view.board, view.rack, move, lexicon_name=lex)), 3),
            }
        )
    return out


def _stats_record(agent) -> dict:
    stats = agent.last_stats
    if stats is None:
        return {}
    return {
        "depth2_cap_hit": bool(stats.depth2_cap_hit),
        "depth2_trials_full": int(stats.depth2_trials_full),
        "depth2_trials_fallback_depth1": int(stats.depth2_trials_fallback_depth1),
        "rollout_elapsed_ms": float(stats.rollout_elapsed_ms),
        "depth2_equity_gated": bool(getattr(stats, "depth2_equity_gated", False)),
    }


def _replay_loss_game(
    lexicon,
    seed: int,
    *,
    game_index: int,
    opponent_spec,
    macondo_exe: Path,
    macondo_cwd: Path,
    lua_script: Path | None,
    cgp_bot_exe: Path | None,
    max_positions: int,
    max_turns: int,
    schema_version: int,
    top_k: int,
) -> list[dict]:
    game = Game.new(lexicon, seed=seed)
    search_seat = 0 if game_index % 2 == 0 else 1
    agent = ex182_search_agent(seed)
    records: list[dict] = []
    turn_index = 0

    class _TraceSearch:
        def choose(self, view):
            nonlocal turn_index
            move = agent.choose(view)
            if len(records) < max_positions:
                row = {
                    "turn_index": turn_index,
                    "public_view": _public_view_record(game, search_seat),
                    "chosen": {
                        "notation": notation(view.board, move),
                        "score": int(move.score),
                    },
                    "search_diagnostics": _stats_record(agent),
                }
                if schema_version >= SCHEMA_V2:
                    row["top_candidates"] = _top_candidates_snapshot(view, k=top_k)
                    row["macondo_reply"] = None
                records.append(row)
            turn_index += 1
            return move

    wrapped = _TraceSearch()

    def agent_for_turn(player: int):
        if player == search_seat:
            return wrapped
        return _MacondoAgent(
            game,
            spec=opponent_spec,
            macondo_exe=macondo_exe,
            macondo_cwd=macondo_cwd,
            lua_script=lua_script,
            cgp_bot_exe=cgp_bot_exe,
        )

    play_match(game, agent_for_turn, max_turns=max_turns)
    return records


def harvest_loss_traces(
    *,
    panel_json: Path,
    out_path: Path,
    harvest_id: str,
    max_loss_games: int,
    max_positions_per_game: int,
    overwrite: bool,
    dry_run: bool,
    schema_version: int,
    top_k: int,
) -> int:
    panel_json = panel_json.resolve()
    if not panel_json.is_file():
        print(f"missing panel json {panel_json}", file=sys.stderr)
        return 2

    try:
        panel_json_rel = str(panel_json.relative_to(ROOT))
    except ValueError:
        panel_json_rel = str(panel_json)

    seeds = list(
        dict.fromkeys(loss_seeds_from_panel_json(panel_json, max_games=max_loss_games))
    )
    if not seeds:
        print("no loss seeds in panel", file=sys.stderr)
        return 2

    out_path.parent.mkdir(parents=True, exist_ok=True)
    if out_path.exists() and not overwrite and not dry_run:
        print(f"refusing to append without --overwrite: {out_path}", file=sys.stderr)
        return 2

    if dry_run:
        print(
            json.dumps(
                {
                    "dry_run": True,
                    "schema_version": schema_version,
                    "loss_seeds": seeds,
                    "out_path": str(out_path),
                    "harvest_id": harvest_id,
                },
                indent=2,
            )
        )
        return 0

    macondo_exe, macondo_cwd, _lua = default_macondo_paths(REPO)
    if not macondo_exe.is_file():
        print(f"missing {macondo_exe}", file=sys.stderr)
        return 2

    spec, lua_opp, cgp_bot = simming_opponent_setup(macondo_cwd)
    lex = get_cached_lexicon(str(default_lexicon_path()))
    rev = _git_rev()
    mode = "w" if overwrite or not out_path.exists() else "a"
    rows_written = 0

    with out_path.open(mode, encoding="utf-8") as fh:
        for game_index, seed in enumerate(seeds):
            per_game = _replay_loss_game(
                lex,
                seed,
                game_index=game_index,
                opponent_spec=spec,
                macondo_exe=macondo_exe,
                macondo_cwd=macondo_cwd,
                lua_script=lua_opp,
                cgp_bot_exe=cgp_bot,
                max_positions=max_positions_per_game,
                max_turns=80,
                schema_version=schema_version,
                top_k=top_k,
            )
            for row in per_game:
                record = {
                    "schema_version": schema_version,
                    "harvest_id": harvest_id,
                    "git_revision": rev,
                    "panel_json": panel_json_rel,
                    "seed": seed,
                    "game_index": game_index,
                    "search_seat": 0 if game_index % 2 == 0 else 1,
                    "court": COURT,
                    **row,
                }
                fh.write(json.dumps(record, sort_keys=True) + "\n")
                rows_written += 1
            fh.flush()

    print(f"wrote {rows_written} rows -> {out_path}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--panel-json",
        type=Path,
        default=AI_VAULT_ROOT / "experiments/bench-external/EX-196_scrun_20263571_5games.json",
    )
    parser.add_argument("--harvest-id", default="M-138-smoke")
    parser.add_argument(
        "--jsonl-out",
        type=Path,
        default=None,
        help="default AI_Vault/experiments/traces/<harvest-id>.jsonl",
    )
    parser.add_argument("--max-loss-games", type=int, default=4)
    parser.add_argument("--max-positions-per-game", type=int, default=6)
    parser.add_argument("--overwrite", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--schema-v2", action="store_true", help="emit schema_version 2 rows")
    parser.add_argument("--top-k", type=int, default=8)
    args = parser.parse_args(argv)
    schema_version = SCHEMA_V2 if args.schema_v2 else SCHEMA_V1
    out = args.jsonl_out or (
        AI_VAULT_ROOT / "experiments" / "traces" / f"{args.harvest_id}.jsonl"
    )
    return harvest_loss_traces(
        panel_json=args.panel_json,
        out_path=out,
        harvest_id=args.harvest_id,
        max_loss_games=args.max_loss_games,
        max_positions_per_game=args.max_positions_per_game,
        overwrite=args.overwrite,
        dry_run=args.dry_run,
        schema_version=schema_version,
        top_k=args.top_k,
    )


if __name__ == "__main__":
    raise SystemExit(main())
