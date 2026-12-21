"""M-1021 seedless diagnostic: top-4 reply spread-proxy dispersion (no SearchAgent treatment)."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import platform
import statistics
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

PACKAGE = Path(__file__).resolve().parents[1]
REPO = PACKAGE.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
PREREG = EXP / "M-1021_reply_top4_spread_dispersion_diagnostic_preregistration.md"
ANALYSIS = EXP / "M-1021_source_selection_analysis.md"
JSON_OUT = EXP / "M-1021_diagnostic.json"
MD_OUT = EXP / "M-1021_diagnostic.md"
CLOSEOUT = EXP / "M-1021_closeout.md"
LEXICON_PATH = PACKAGE / "lexicons" / "nwl23.txt"

EXPERIMENT_ID = "M-1021"
FIXTURE_SEEDS = tuple(102110007 + 10 * i for i in range(12))
HELD_OUT_RNG_XOR = 0x1021B000
HELD_OUT_WORLDS = 32
GREEDY_PLIES = 4
MIN_BAG = 7


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def git_head_and_dirty() -> tuple[str, bool]:
    head = subprocess.check_output(
        ["git", "rev-parse", "HEAD"], cwd=str(REPO), text=True
    ).strip()
    dirty = bool(
        subprocess.check_output(
            ["git", "status", "--porcelain"], cwd=str(REPO), text=True
        ).strip()
    )
    return head, dirty


def seed_exclusion_errors() -> list[str]:
    errors: list[str] = []
    forbidden_prefixes = tuple(
        str(p)
        for p in (
            100110,
            100210,
            100310,
            100410,
            100510,
            100610,
            100710,
            100810,
            100910,
            101010,
            101110,
            101210,
            101310,
            101410,
            101510,
            101610,
            101710,
            101810,
            101910,
            102010,
            9981,
            9971,
        )
    )
    for seed in FIXTURE_SEEDS:
        s = str(seed)
        if any(s.startswith(prefix) for prefix in forbidden_prefixes):
            errors.append(f"forbidden prior cohort seed: {seed}")
    return errors


def fixture_game(lexicon, seed: int):
    from scrabble_engine.agents import GreedyAgent
    from scrabble_engine.game import Game

    game = Game.new(lexicon, seed=seed)
    greedy = GreedyAgent()
    for _ in range(GREEDY_PLIES):
        game.apply(greedy.choose(game.public_view()))
    return game


def board_after_play(board, move):
    from scrabble_engine.tiles import Tile

    b = board.copy()
    for placement in move.placements:
        b.place(placement.row, placement.col, Tile(placement.letter, placement.is_blank))
    return b


def remaining_tiles(rack, placements) -> list:
    from scrabble_engine.rules import IllegalMove

    pool = list(rack)
    for placement in placements:
        found = None
        for index, tile in enumerate(pool):
            if placement.is_blank and tile.is_blank:
                found = index
                break
            if (
                not placement.is_blank
                and not tile.is_blank
                and tile.letter == placement.letter
            ):
                found = index
                break
        if found is None:
            raise IllegalMove("rack cannot cover the placed tiles")
        pool.pop(found)
    return pool


def spread_proxy(
    *,
    root_move,
    reply_move,
    board_after_root,
    lexicon,
    our_rack_after_root: list,
    opp_rack: list,
    lexicon_name: str,
) -> float:
    from scrabble_engine.evaluate import leave_value, remaining_letters
    from scrabble_engine.moves import generate_plays

    board_after_reply = board_after_play(board_after_root, reply_move)

    opp_remaining = remaining_letters(tuple(opp_rack), reply_move.placements)
    opp_leave = leave_value(opp_remaining, lexicon_name=lexicon_name)

    our_tiles = tuple(our_rack_after_root)
    our_plays = generate_plays(board_after_reply, our_tiles, lexicon)
    if not our_plays:
        counter_score = 0.0
        our_leave = leave_value(
            remaining_letters(tuple(our_rack_after_root), ()),
            lexicon_name=lexicon_name,
        )
    else:
        best = max(our_plays, key=lambda m: m.score)
        counter_score = float(best.score)
        our_leave = leave_value(
            remaining_letters(tuple(our_rack_after_root), best.placements),
            lexicon_name=lexicon_name,
        )

    return (
        float(root_move.score)
        - float(reply_move.score)
        + counter_score
        + our_leave
        - opp_leave
    )


def analyze_position(game, *, fixture_seed: int) -> dict[str, Any]:
    from scrabble_engine.agents import _rank_search_candidates, diagnostic_shared_trial_racks
    from scrabble_engine.moves import generate_plays
    view = game.public_view(game.turn)
    if view.bag_count < MIN_BAG:
        raise RuntimeError(f"bag {view.bag_count} < {MIN_BAG}")

    plays = generate_plays(view.board, view.rack, view.lexicon)
    ranked = _rank_search_candidates(
        plays, view, candidates=12, candidate_pool="equity_score_union"
    )
    racks = diagnostic_shared_trial_racks(
        dict(view.unseen),
        view.opponent_rack_size,
        HELD_OUT_WORLDS,
        fixture_seed ^ HELD_OUT_RNG_XOR,
    )
    lex = view.lexicon.name
    candidate_rows: list[dict[str, Any]] = []
    gaps_when_changed: list[float] = []
    any_change_on_position = False

    for cand_index, root_move in enumerate(ranked):
        board_after_root = board_after_play(view.board, root_move)
        our_after = remaining_tiles(view.rack, root_move.placements)
        per_rack: list[dict[str, Any]] = []
        cand_gaps: list[float] = []
        for rack in racks:
            opp_plays = generate_plays(board_after_root, tuple(rack), view.lexicon)
            if not opp_plays:
                continue
            top4 = sorted(opp_plays, key=lambda m: m.score, reverse=True)[:4]
            proxies = [
                spread_proxy(
                    root_move=root_move,
                    reply_move=rep,
                    board_after_root=board_after_root,
                    lexicon=view.lexicon,
                    our_rack_after_root=list(our_after),
                    opp_rack=rack,
                    lexicon_name=lex,
                )
                for rep in top4
            ]
            max_reply = top4[0]
            min_idx = min(range(len(proxies)), key=lambda i: proxies[i])
            min_reply = top4[min_idx]
            changed = max_reply.placement_key() != min_reply.placement_key()
            gap = proxies[0] - proxies[min_idx]
            if changed:
                cand_gaps.append(gap)
                any_change_on_position = True
            per_rack.append(
                {
                    "changed": changed,
                    "gap": gap,
                    "max_proxy": proxies[0],
                    "min_proxy": proxies[min_idx],
                }
            )
        if cand_gaps:
            gaps_when_changed.extend(cand_gaps)
        candidate_rows.append(
            {
                "candidate_index": cand_index,
                "root_score": root_move.score,
                "racks_evaluated": len(per_rack),
                "racks_with_reply_change": sum(1 for r in per_rack if r["changed"]),
                "median_gap_when_changed": statistics.median(cand_gaps)
                if cand_gaps
                else None,
            }
        )

    return {
        "fixture_seed": fixture_seed,
        "bag_count": view.bag_count,
        "candidates": len(ranked),
        "position_had_reply_change": any_change_on_position,
        "candidate_rows": candidate_rows,
        "position_median_gap_when_changed": statistics.median(gaps_when_changed)
        if gaps_when_changed
        else None,
    }


def validate_only() -> dict[str, Any]:
    errors = list(seed_exclusion_errors())
    if not PREREG.is_file():
        errors.append(f"missing prereg: {PREREG}")
    if not ANALYSIS.is_file():
        errors.append(f"missing analysis: {ANALYSIS}")
    if not LEXICON_PATH.is_file():
        errors.append(f"missing lexicon: {LEXICON_PATH}")
    head, dirty = git_head_and_dirty()
    payload: dict[str, Any] = {
        "experiment_id": EXPERIMENT_ID,
        "mode": "validate_only",
        "integrity_ready": not errors,
        "errors": errors,
        "git_head": head,
        "git_dirty": dirty,
        "fixture_seeds": list(FIXTURE_SEEDS),
        "prereg_sha256": sha256_file(PREREG) if PREREG.is_file() else None,
        "analysis_sha256": sha256_file(ANALYSIS) if ANALYSIS.is_file() else None,
        "lexicon_sha256": sha256_file(LEXICON_PATH) if LEXICON_PATH.is_file() else None,
        "script_sha256": sha256_file(Path(__file__)),
    }
    return payload


def execute() -> dict[str, Any]:
    from scrabble_engine.lexicon import get_cached_lexicon

    os.environ.setdefault("SCRABBLE_ENGINE", "rust")
    lexicon = get_cached_lexicon(str(LEXICON_PATH.resolve()))
    positions: list[dict[str, Any]] = []
    started = time.perf_counter()
    for seed in FIXTURE_SEEDS:
        game = fixture_game(lexicon, seed)
        positions.append(analyze_position(game, fixture_seed=seed))

    change_positions = sum(1 for p in positions if p["position_had_reply_change"])
    all_gaps = [
        g
        for p in positions
        for row in p["candidate_rows"]
        if row["median_gap_when_changed"] is not None
        for g in [row["median_gap_when_changed"]]
    ]
    median_gap = statistics.median(all_gaps) if all_gaps else 0.0

    gate_activation = change_positions >= 6
    gate_gap = median_gap >= 0.5
    gates_passed = gate_activation and gate_gap

    summary = {
        "experiment_id": EXPERIMENT_ID,
        "mode": "execute",
        "positions": len(positions),
        "positions_with_reply_change": change_positions,
        "median_gap_among_changed_candidates": median_gap,
        "gate_activation_6_of_12": gate_activation,
        "gate_median_gap_0p5": gate_gap,
        "gates_passed": gates_passed,
        "disposition": "AUTHORIZE_FUTURE_OPT_IN_PREREG"
        if gates_passed
        else "NO_IMPLEMENTATION_CANDIDATE",
        "wall_seconds": time.perf_counter() - started,
        "git_head": git_head_and_dirty()[0],
    }
    out = {**summary, "position_details": positions}
    JSON_OUT.write_text(json.dumps(out, indent=2), encoding="utf-8")
    MD_OUT.write_text(
        "\n".join(
            [
                f"# {EXPERIMENT_ID} diagnostic",
                "",
                f"- Positions: **{len(positions)}**",
                f"- Reply-change potential (≥1 candidate): **{change_positions}/12**",
                f"- Median gap when changed: **{median_gap:.3f}**",
                f"- Gates passed: **{gates_passed}**",
                f"- Disposition: **{out['disposition']}**",
                "",
                "Not strength evidence; no engine change.",
            ]
        ),
        encoding="utf-8",
    )
    closeout_lines = [
        f"# {EXPERIMENT_ID} closeout",
        "",
        "Diagnostic only; no SearchAgent treatment; no Macondo; no official seeds.",
        "",
        f"See `{JSON_OUT.name}`, selection `{ANALYSIS.name}`.",
        "",
        f"**Disposition:** {out['disposition']}",
    ]
    CLOSEOUT.write_text("\n".join(closeout_lines), encoding="utf-8")
    return summary


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--validate-only", action="store_true")
    parser.add_argument("--execute", action="store_true")
    args = parser.parse_args()
    if args.validate_only == args.execute:
        print("specify exactly one of --validate-only or --execute", file=sys.stderr)
        return 2
    if args.validate_only:
        payload = validate_only()
        print(json.dumps(payload, indent=2))
        return 0 if payload["integrity_ready"] else 1
    summary = execute()
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())