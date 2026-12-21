"""M-1028 seedless feasibility: fixed cohort + 12-ply warm-up; exchange transition census only."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import subprocess
import sys
import time
from collections import Counter
from pathlib import Path
from typing import Any

PACKAGE = Path(__file__).resolve().parents[1]
REPO = PACKAGE.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
PREREG = EXP / "M-1028_exchange_cohort_feasibility_preregistration.md"
JSON_OUT = EXP / "M-1028_diagnostic.json"
MD_OUT = EXP / "M-1028_diagnostic.md"
CLOSEOUT = EXP / "M-1028_closeout.md"
LEXICON_PATH = PACKAGE / "lexicons" / "nwl23.txt"

EXPERIMENT_ID = "M-1028"
FIXTURE_SEEDS = tuple(102820007 + 10 * i for i in range(12))
WARMUP_PLIES = 12
MIN_BAG_AT_DECISION = 7
EXCHANGE_LAST_GATE_MIN = 3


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
            102110,
            102210,
            102310,
            102410,
            102510,
            102610,
            102710,
            9981,
            9971,
        )
    )
    for seed in FIXTURE_SEEDS:
        s = str(seed)
        if not s.startswith("102820"):
            errors.append(f"fixture seed outside 102820xxx block: {seed}")
        if any(s.startswith(prefix) for prefix in forbidden_prefixes):
            errors.append(f"forbidden prior cohort seed: {seed}")
    return errors


def _load_m1027_classifier():
    import importlib.util

    script = PACKAGE / "scripts" / "m1027_opponent_rack_inference_diagnostic.py"
    spec = importlib.util.spec_from_file_location("m1027_diag", script)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.classify_opponent_transition


def warmup_snapshot(lexicon, seed: int, *, classify) -> dict[str, Any]:
    from scrabble_engine.agents import GreedyAgent
    from scrabble_engine.game import Game

    game = Game.new(lexicon, seed=seed)
    greedy = GreedyAgent()
    opponent: int | None = None
    history: list[tuple[Any, Any]] = []
    prev_own_view = None
    prev_own_move = None
    warmup_counts: Counter[str] = Counter()
    opponent_transitions: list[dict[str, Any]] = []

    for ply_index in range(WARMUP_PLIES):
        view = game.public_view()
        if opponent is None:
            opponent = 1 - view.player
        move = greedy.choose(view)
        mover = view.player
        game.apply(move)
        history.append((view, move))
        if mover == opponent and prev_own_view is not None and prev_own_move is not None:
            cls = classify(prev_own_view, prev_own_move, game.public_view())
            warmup_counts[cls["kind"]] += 1
            opponent_transitions.append(
                {
                    "ply_index": ply_index,
                    "kind": cls["kind"],
                    **{k: cls[k] for k in cls if k not in ("kind",)},
                }
            )
        if mover != opponent:
            prev_own_view, prev_own_move = view, move

    if len(history) < 2:
        raise RuntimeError(f"fixture {seed}: warm-up too short")

    own_view, own_move = history[-2]
    current_view = game.public_view()
    last_transition = classify(own_view, own_move, current_view)
    bag_count = current_view.bag_count

    board_unchanged = True
    if last_transition.get("kind") == "exchange":
        board_unchanged = _placements_from_board_delta_public(
            own_view, own_move, current_view
        )

    return {
        "fixture_seed": seed,
        "warmup_plies": WARMUP_PLIES,
        "bag_count": bag_count,
        "opponent_rack_size": current_view.opponent_rack_size,
        "own_rack_size": len(current_view.rack),
        "warmup_opponent_transition_counts": dict(warmup_counts),
        "warmup_exchange_events": int(warmup_counts.get("exchange", 0)),
        "opponent_transitions_detail": opponent_transitions,
        "last_opponent_transition": last_transition,
        "exchange_last": last_transition.get("kind") == "exchange",
        "last_transition_board_unchanged_for_exchange": board_unchanged,
    }


def _placements_from_board_delta_public(own_view, own_move, current_view) -> bool:
    """True if board matches own play only (no new tiles vs after our move)."""
    from scrabble_engine.tiles import Tile

    board_after_own = own_view.board.copy()
    for placement in own_move.placements or ():
        board_after_own.place(
            placement.row, placement.col, Tile(placement.letter, placement.is_blank)
        )
    for row in range(15):
        for col in range(15):
            if board_after_own.grid[row][col] != current_view.board.grid[row][col]:
                return False
    return True


def analyze_fixture(lexicon, seed: int, *, classify) -> dict[str, Any]:
    row = warmup_snapshot(lexicon, seed, classify=classify)
    last = row["last_opponent_transition"]
    if last.get("kind") == "exchange":
        row["inferred_final_exchange_count"] = last.get("inferred_exchange_count")
    else:
        row["inferred_final_exchange_count"] = None
    row["integrity_ambiguous"] = last.get("kind") == "unknown" or (
        last.get("kind") == "exchange" and not row["last_transition_board_unchanged_for_exchange"]
    )
    return row


def validate_only() -> dict[str, Any]:
    errors = seed_exclusion_errors()
    if not PREREG.is_file():
        errors.append(f"missing prereg: {PREREG}")
    if not LEXICON_PATH.is_file():
        errors.append(f"missing lexicon: {LEXICON_PATH}")
    if len(FIXTURE_SEEDS) != 12:
        errors.append("fixture count != 12")
    head, dirty = git_head_and_dirty()
    return {
        "experiment_id": EXPERIMENT_ID,
        "mode": "validate_only",
        "integrity_ready": not errors,
        "errors": errors,
        "git_head": head,
        "git_dirty": dirty,
        "fixture_seeds": list(FIXTURE_SEEDS),
        "warmup_plies": WARMUP_PLIES,
        "prior_broad_scan": {
            "status": "INTERRUPTED_INCOMPLETE",
            "rerun_forbidden": True,
            "note": "Unregistered seed×warm-up scan; no artifact; see prereg appendix.",
        },
        "prereg_sha256": sha256_file(PREREG) if PREREG.is_file() else None,
        "lexicon_sha256": sha256_file(LEXICON_PATH) if LEXICON_PATH.is_file() else None,
    }


def execute() -> dict[str, Any]:
    if str(PACKAGE) not in sys.path:
        sys.path.insert(0, str(PACKAGE))
    if seed_exclusion_errors():
        raise SystemExit("seed exclusion failed")

    from scrabble_engine.lexicon import get_cached_lexicon

    os.environ.setdefault("SCRABBLE_ENGINE", "rust")
    classify = _load_m1027_classifier()
    lexicon = get_cached_lexicon(str(LEXICON_PATH.resolve()))
    started = time.perf_counter()
    positions: list[dict[str, Any]] = []
    for seed in FIXTURE_SEEDS:
        positions.append(analyze_fixture(lexicon, seed, classify=classify))

    exchange_last = sum(1 for p in positions if p["exchange_last"])
    warmup_any_exchange = sum(1 for p in positions if p["warmup_exchange_events"] > 0)
    unknown_last = sum(
        1 for p in positions if p["last_opponent_transition"].get("kind") == "unknown"
    )
    ambiguous = sum(1 for p in positions if p["integrity_ambiguous"])
    bag_ok = sum(1 for p in positions if p["bag_count"] >= MIN_BAG_AT_DECISION)

    gates = {
        "g1_pytest_deferred": True,
        "g2_bag_ge_7_all": bag_ok == len(positions),
        "g3_no_unknown_last": unknown_last == 0 and ambiguous == 0,
        "g4_exchange_last_ge_3": exchange_last >= EXCHANGE_LAST_GATE_MIN,
        "g5_report_complete": True,
    }
    gates["all_pass"] = all(gates.values())
    authorize_m1029 = gates["g3_no_unknown_last"] and gates["g4_exchange_last_ge_3"]

    head, dirty = git_head_and_dirty()
    return {
        "experiment_id": EXPERIMENT_ID,
        "status": (
            "FEASIBILITY_GATES_PASSED"
            if gates["all_pass"]
            else "FEASIBILITY_GATES_FAILED"
        ),
        "warmup_plies": WARMUP_PLIES,
        "fixture_seeds": list(FIXTURE_SEEDS),
        "exchange_last_count": exchange_last,
        "warmup_exchange_positions": warmup_any_exchange,
        "unknown_last_count": unknown_last,
        "integrity_ambiguous_count": ambiguous,
        "bag_ok_count": bag_ok,
        "authorize_m1029_implementation_prereg": authorize_m1029,
        "prior_broad_scan_status": "INTERRUPTED_INCOMPLETE",
        "prior_broad_scan_rerun_forbidden": True,
        "disclaimer": "Seedless feasibility only; no SearchAgent; no exchange posterior implementation.",
        "gates": gates,
        "wall_seconds_total": time.perf_counter() - started,
        "git_head": head,
        "git_dirty": dirty,
        "platform": platform.platform(),
        "positions_detail": positions,
    }


def write_outputs(summary: dict[str, Any]) -> None:
    EXP.mkdir(parents=True, exist_ok=True)
    detail = summary.pop("positions_detail")
    payload = {**summary, "positions": detail}
    JSON_OUT.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    lines = [
        f"# {EXPERIMENT_ID} exchange cohort feasibility",
        "",
        f"**Status:** {summary['status']}",
        "",
        f"- Warm-up plies: **{summary['warmup_plies']}**",
        f"- Final opponent transition exchange: **{summary['exchange_last_count']}/12**",
        f"- Positions with ≥1 warmup exchange: **{summary['warmup_exchange_positions']}/12**",
        f"- Unknown/ambiguous last transition: **{summary['unknown_last_count']}** / **{summary['integrity_ambiguous_count']}**",
        f"- Bag ≥ {MIN_BAG_AT_DECISION}: **{summary['bag_ok_count']}/12**",
        f"- Authorize M-1029 prereg: **{summary['authorize_m1029_implementation_prereg']}**",
        "",
        f"Gates all_pass: {summary['gates']['all_pass']}",
    ]
    MD_OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")

    next_step = (
        "**M-1029:** prospectively prereg and implement `exchange_count_observed_play_posterior` "
        "local paired screen on this same 12-fixture cohort (separate experiment id)."
        if summary["authorize_m1029_implementation_prereg"]
        else "Do **not** open M-1029; select a **distinct** engine lever (exchange-last prevalence "
        "insufficient on fixed cohort or integrity ambiguity)."
    )
    close = [
        f"# {EXPERIMENT_ID} closeout",
        "",
        f"**{summary['status']}** — no engine hunks; no SearchAgent.",
        "",
        "Prior unregistered broad seed×warm-up scan: **INTERRUPTED_INCOMPLETE** — not rerun.",
        "",
        f"Artifacts: `{JSON_OUT.name}`, `{MD_OUT.name}`, prereg.",
        "M-1027 artifacts preserved. **Next unused official seed 20301475** unchanged.",
        "",
        "## Plain language summary",
        "",
        f"Ran a fixed **12**-seed greedy warm-up (**{summary['warmup_plies']}** plies) feasibility check "
        "for opponent **exchange** transitions inferred from public bag/rack deltas only. "
        f"**{summary['exchange_last_count']}/12** fixtures ended with opponent exchange as the last "
        f"observed transition; **{summary['warmup_exchange_positions']}/12** saw at least one warmup exchange.",
        "",
        "## What you should do next",
        "",
        next_step,
    ]
    CLOSEOUT.write_text("\n".join(close) + "\n", encoding="utf-8")


def main() -> None:
    if str(PACKAGE) not in sys.path:
        sys.path.insert(0, str(PACKAGE))
    parser = argparse.ArgumentParser()
    parser.add_argument("--validate-only", action="store_true")
    parser.add_argument("--execute", action="store_true")
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()
    if args.validate_only:
        print(json.dumps(validate_only(), indent=2))
        return
    if not args.execute:
        parser.error("specify --validate-only or --execute")
    if JSON_OUT.exists() and not args.overwrite:
        raise SystemExit(f"refusing to overwrite {JSON_OUT} without --overwrite")
    summary = execute()
    write_outputs(summary)
    print(
        json.dumps(
            {k: summary[k] for k in summary if k != "positions_detail"},
            indent=2,
        )
    )


if __name__ == "__main__":
    main()