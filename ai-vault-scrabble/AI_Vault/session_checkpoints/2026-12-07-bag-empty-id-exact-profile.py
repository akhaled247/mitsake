"""Preregistered bag-empty ID exact diagnostic screen (output-only).

Follows 2026-12-07-bag-empty-id-exact-preregistration.md. Reconstructs frozen
M951 public predecision states only. Does not write racks, boards, moves,
words, notation, winners, spreads, or M951 game scores. Solver score_diff is
recorded in-memory on the 8 reference positions only.
"""

from __future__ import annotations

import json
import math
import os
import random
import statistics
import sys
import time
import traceback
from pathlib import Path

ISOLATED_SITE = os.environ.get("BAG_EMPTY_ID_ISOLATED_SITE", "").strip()
if ISOLATED_SITE:
    sys.path.insert(0, ISOLATED_SITE)

PACKAGE = Path(__file__).resolve().parents[3] / "mitsake"
sys.path.insert(0, str(PACKAGE))

from scrabble_engine.agents import SearchAgent
from scrabble_engine.endgame import (
    EXACT_ENDGAME_TILE_THRESHOLD,
    bag_empty_exact_eligible,
    game_from_public_view,
    public_view_exact_eligible,
)
from scrabble_engine.lexicon import get_cached_lexicon
from scrabble_engine.moves import generate_plays
from scrabble_engine import native_bridge
from scripts.m312_posterior_phase_audit import _view

OUT_JSONL = Path(__file__).with_name("2026-12-07-bag-empty-id-exact-profile.jsonl")
OUT_MD = Path(__file__).with_name("2026-12-07-bag-empty-id-exact-profile.md")
PREREG = Path(__file__).with_name("2026-12-07-bag-empty-id-exact-preregistration.md")

DIAGNOSTIC_SEED = 0
THRESHOLD = EXACT_ENDGAME_TILE_THRESHOLD
N_REPEATS = 5
TREATMENT_DEADLINE_MS = 5000
TREATMENT_OVERRUN_MS = 5250.0
BOOTSTRAP_B = 10000
BOOTSTRAP_SEED = 0
EXPECTED_TIMED = 290

REFERENCE_STATES = (
    {"position_id": "R0", "trace": "20298092", "turn_index": 22, "own_rack_size": 2, "opponent_rack_size_before": 1, "combined_rack_tiles": 3},
    {"position_id": "R1", "trace": "20298093", "turn_index": 22, "own_rack_size": 3, "opponent_rack_size_before": 2, "combined_rack_tiles": 5},
    {"position_id": "R2", "trace": "20298094", "turn_index": 22, "own_rack_size": 2, "opponent_rack_size_before": 1, "combined_rack_tiles": 3},
    {"position_id": "R3", "trace": "20298095", "turn_index": 24, "own_rack_size": 1, "opponent_rack_size_before": 2, "combined_rack_tiles": 3},
    {"position_id": "R4", "trace": "20298104", "turn_index": 24, "own_rack_size": 2, "opponent_rack_size_before": 1, "combined_rack_tiles": 3},
    {"position_id": "R5", "trace": "20298107", "turn_index": 20, "own_rack_size": 4, "opponent_rack_size_before": 2, "combined_rack_tiles": 6},
    {"position_id": "R6", "trace": "20298109", "turn_index": 24, "own_rack_size": 4, "opponent_rack_size_before": 2, "combined_rack_tiles": 6},
    {"position_id": "R7", "trace": "20298110", "turn_index": 20, "own_rack_size": 4, "opponent_rack_size_before": 2, "combined_rack_tiles": 6},
)

TARGET_STATES = (
    {"position_id": "T0", "trace": "20298091", "turn_index": 22, "own_rack_size": 7, "opponent_rack_size_before": 7, "combined_rack_tiles": 14},
    {"position_id": "T1", "trace": "20298091", "turn_index": 24, "own_rack_size": 5, "opponent_rack_size_before": 4, "combined_rack_tiles": 9},
    {"position_id": "T2", "trace": "20298092", "turn_index": 18, "own_rack_size": 7, "opponent_rack_size_before": 6, "combined_rack_tiles": 13},
    {"position_id": "T3", "trace": "20298092", "turn_index": 20, "own_rack_size": 5, "opponent_rack_size_before": 4, "combined_rack_tiles": 9},
    {"position_id": "T4", "trace": "20298094", "turn_index": 18, "own_rack_size": 7, "opponent_rack_size_before": 7, "combined_rack_tiles": 14},
    {"position_id": "T5", "trace": "20298094", "turn_index": 20, "own_rack_size": 4, "opponent_rack_size_before": 5, "combined_rack_tiles": 9},
    {"position_id": "T6", "trace": "20298095", "turn_index": 22, "own_rack_size": 7, "opponent_rack_size_before": 6, "combined_rack_tiles": 13},
    {"position_id": "T7", "trace": "20298096", "turn_index": 18, "own_rack_size": 7, "opponent_rack_size_before": 7, "combined_rack_tiles": 14},
    {"position_id": "T8", "trace": "20298097", "turn_index": 20, "own_rack_size": 7, "opponent_rack_size_before": 1, "combined_rack_tiles": 8},
    {"position_id": "T9", "trace": "20298099", "turn_index": 20, "own_rack_size": 7, "opponent_rack_size_before": 3, "combined_rack_tiles": 10},
    {"position_id": "T10", "trace": "20298100", "turn_index": 20, "own_rack_size": 5, "opponent_rack_size_before": 4, "combined_rack_tiles": 9},
    {"position_id": "T11", "trace": "20298101", "turn_index": 26, "own_rack_size": 6, "opponent_rack_size_before": 1, "combined_rack_tiles": 7},
    {"position_id": "T12", "trace": "20298103", "turn_index": 20, "own_rack_size": 7, "opponent_rack_size_before": 5, "combined_rack_tiles": 12},
    {"position_id": "T13", "trace": "20298104", "turn_index": 22, "own_rack_size": 7, "opponent_rack_size_before": 4, "combined_rack_tiles": 11},
    {"position_id": "T14", "trace": "20298105", "turn_index": 22, "own_rack_size": 7, "opponent_rack_size_before": 6, "combined_rack_tiles": 13},
    {"position_id": "T15", "trace": "20298105", "turn_index": 24, "own_rack_size": 5, "opponent_rack_size_before": 2, "combined_rack_tiles": 7},
    {"position_id": "T16", "trace": "20298106", "turn_index": 22, "own_rack_size": 5, "opponent_rack_size_before": 3, "combined_rack_tiles": 8},
    {"position_id": "T17", "trace": "20298107", "turn_index": 18, "own_rack_size": 7, "opponent_rack_size_before": 4, "combined_rack_tiles": 11},
    {"position_id": "T18", "trace": "20298108", "turn_index": 20, "own_rack_size": 7, "opponent_rack_size_before": 7, "combined_rack_tiles": 14},
    {"position_id": "T19", "trace": "20298109", "turn_index": 22, "own_rack_size": 6, "opponent_rack_size_before": 5, "combined_rack_tiles": 11},
    {"position_id": "T20", "trace": "20298110", "turn_index": 18, "own_rack_size": 7, "opponent_rack_size_before": 4, "combined_rack_tiles": 11},
)

ALL_STATES = REFERENCE_STATES + TARGET_STATES

PUBLIC_KEYS = (
    "player",
    "search_seat",
    "agent_id",
    "turn_index",
    "bag_count_before",
    "public_view_before",
    "board_before",
    "acting_rack_before",
    "rack_sizes_before",
    "scores_before",
    "seed",
)

_CAPTURE: dict = {}
_ORIG_BOUNDED = native_bridge.native_solve_exact_bounded
_ORIG_UNBOUNDED = native_bridge.native_solve_exact


def _persist(obj: dict) -> None:
    with OUT_JSONL.open("a", encoding="utf-8", newline="\n") as handle:
        handle.write(json.dumps(obj, ensure_ascii=False) + "\n")
        handle.flush()


def _wrap_bounded(*args, **kwargs):
    result, completed, elapsed_ms = _ORIG_BOUNDED(*args, **kwargs)
    _CAPTURE["score_diff"] = int(result.score_diff)
    _CAPTURE["completed"] = bool(completed)
    _CAPTURE["exact_move"] = result.move
    _CAPTURE["path"] = "bounded"
    return result, completed, elapsed_ms


def _wrap_unbounded(*args, **kwargs):
    result = _ORIG_UNBOUNDED(*args, **kwargs)
    _CAPTURE["score_diff"] = int(result.score_diff)
    _CAPTURE["completed"] = True
    _CAPTURE["exact_move"] = result.move
    _CAPTURE["path"] = "unbounded"
    return result


native_bridge.native_solve_exact_bounded = _wrap_bounded
native_bridge.native_solve_exact = _wrap_unbounded


def _public_row(raw: dict) -> dict:
    missing = [key for key in PUBLIC_KEYS if key not in raw]
    if missing:
        raise RuntimeError(f"trace row missing public keys: {missing}")
    row = {key: raw[key] for key in PUBLIC_KEYS}
    public_view = row["public_view_before"]
    if not isinstance(public_view, dict):
        raise RuntimeError("public_view_before is not an object")
    if "consecutive_zeros" not in public_view:
        raise RuntimeError("public_view_before missing consecutive_zeros")
    row["consecutive_zeros_before"] = public_view["consecutive_zeros"]
    return row


def _sizes(row: dict) -> dict:
    player = int(row["player"])
    search_seat = int(row["search_seat"])
    rack_sizes = row["rack_sizes_before"]
    if not isinstance(rack_sizes, (list, tuple)) or len(rack_sizes) != 2:
        raise RuntimeError("rack_sizes_before is not a 2-length public pair")
    if player not in (0, 1) or search_seat not in (0, 1):
        raise RuntimeError("player/search_seat not a public seat index")
    own_from_sizes = int(rack_sizes[player])
    opp_from_sizes = int(rack_sizes[1 - player])
    acting = row["acting_rack_before"]
    if not isinstance(acting, str):
        raise RuntimeError("acting_rack_before is not a public rack string")
    public_view = row["public_view_before"]
    pv_own = public_view.get("rack")
    if not isinstance(pv_own, (str, list, tuple)):
        raise RuntimeError("public_view_before.rack is not a public rack sequence")
    if "opponent_rack_size" not in public_view or "bag_count" not in public_view:
        raise RuntimeError("public_view_before missing size fields")
    if own_from_sizes != len(acting) or own_from_sizes != len(pv_own):
        raise RuntimeError("public own-rack size fields disagree")
    if opp_from_sizes != int(public_view["opponent_rack_size"]):
        raise RuntimeError("public opponent-rack size fields disagree")
    bag = int(row["bag_count_before"])
    if bag != int(public_view["bag_count"]):
        raise RuntimeError("public bag_count fields disagree")
    return {
        "own_rack_size": own_from_sizes,
        "opponent_rack_size_before": opp_from_sizes,
        "bag_count_before": bag,
        "combined_rack_tiles": own_from_sizes + opp_from_sizes,
    }


def _action_token(move) -> tuple:
    if move is None:
        return ("none",)
    kind = getattr(move, "kind", None)
    if kind != "play":
        return (str(kind),)
    placements = tuple(
        sorted(
            (
                int(p.row),
                int(p.col),
                str(p.letter),
                bool(p.is_blank),
            )
            for p in move.placements
        )
    )
    return (kind, move.direction, placements)


def _move_legal(board, rack, lexicon, move) -> bool:
    if move is None:
        return False
    if move.kind != "play":
        return move.kind in ("pass", "exchange")
    token = _action_token(move)
    for candidate in generate_plays(board, rack, lexicon):
        if _action_token(candidate) == token:
            return True
    return False


def _control_agent(*, reference: bool) -> SearchAgent:
    kwargs = dict(
        seed=DIAGNOSTIC_SEED,
        candidates=12,
        trials=8,
        rollout_depth=2,
        rollout_depth_ms_cap=6000,
        candidate_pool="equity_score_union",
        depth2_inner_eval="score",
        exact_endgame=True,
        exact_endgame_tile_threshold=THRESHOLD,
        bagless_horizon_endgame=False,
    )
    if reference:
        kwargs["total_decision_deadline_ms"] = float(TREATMENT_DEADLINE_MS)
        kwargs["search_decision_deadline_reserve_ms"] = 0.0
    return SearchAgent(**kwargs)


def _geomean(values: list[float]) -> float:
    if not values or any(v <= 0 for v in values):
        raise RuntimeError("geometric mean requires positive values")
    return math.exp(sum(math.log(v) for v in values) / len(values))


def _bootstrap_ci(ratios: list[float]) -> tuple[float, float, float]:
    point = _geomean(ratios)
    rng = random.Random(BOOTSTRAP_SEED)
    n = len(ratios)
    boots = []
    for _ in range(BOOTSTRAP_B):
        sample = [ratios[rng.randrange(n)] for _ in range(n)]
        boots.append(_geomean(sample))
    boots.sort()
    lo_i = int(0.025 * (BOOTSTRAP_B - 1))
    hi_i = int(0.975 * (BOOTSTRAP_B - 1))
    return point, boots[lo_i], boots[hi_i]


def _fmt(value) -> str:
    if value is None:
        return "na"
    if isinstance(value, bool):
        return str(value)
    if isinstance(value, float):
        return f"{value:.6f}"
    return str(value)


def _write_md(payload: dict) -> None:
    lines = [
        "---",
        "title: Bag-empty ID exact diagnostic screen results",
        "audience: agent",
        "agent_load: default",
        "date: 2026-12-07",
        "---",
        "",
        "# 2026-12-07 bag-empty ID exact profile",
        "",
        "Diagnostic-only. Prereg: `2026-12-07-bag-empty-id-exact-preregistration.md`. "
        "Isolated native wheel; `mitsake/.venv` `.pyd` not overwritten. No games, "
        "Macondo process, `benchmark.py`, paired court, official seed, engine default "
        "change, or pytest-as-court. Artifacts omit racks, boards, moves, words, "
        "notation, winners, spreads, and M951 game scores. Solver `score_diff` is "
        "in-memory on the 8 reference positions only.",
        "",
        f"- Status: **{payload.get('status')}**",
        f"- Candidate: **{payload.get('candidate')}**",
        f"- Diagnostic RNG: **{DIAGNOSTIC_SEED}**; threshold **{THRESHOLD}**; "
        f"treatment deadline **{TREATMENT_DEADLINE_MS}** ms; overrun **{TREATMENT_OVERRUN_MS}** ms; "
        f"repeats **{N_REPEATS}**; bootstrap B **{BOOTSTRAP_B}**.",
        f"- Timed solves recorded: **{payload.get('n_timed_solves', 0)}** / {EXPECTED_TIMED}.",
        f"- Isolated site: `{payload.get('isolated_site') or 'env BAG_EMPTY_ID_ISOLATED_SITE'}`.",
        f"- Native module: `{payload.get('native_module_file') or 'na'}`.",
    ]
    if payload.get("failure"):
        lines.extend(["", f"- Failure: `{payload['failure']}`"])
    integrity = payload.get("integrity") or {}
    if integrity:
        lines.extend(
            [
                "",
                "## Integrity",
                "",
                f"- Legal actions 100%: **{integrity.get('legal_all')}**",
                f"- Treatment legal every call: **{integrity.get('treatment_legal_all')}**",
                f"- Treatment clock overrun count: **{integrity.get('treatment_overrun_count')}**",
                f"- Timed records: **{integrity.get('n_timed')}** / {EXPECTED_TIMED}",
                f"- Reference control exact complete: **{integrity.get('reference_control_exact_complete')}**",
                f"- Reference regret all zero: **{integrity.get('reference_regret_all_zero')}**",
                f"- Gates 1-6: **{integrity.get('integrity_1_6')}**",
            ]
        )
    for label, key in (("Reference R* wall", "primary_reference"), ("Target T* wall", "primary_target")):
        primary = payload.get(key) or {}
        if not primary:
            continue
        lines.extend(
            [
                "",
                f"## Primary descriptive ({label} treatment/control)",
                "",
                f"- Geomean of position medians: **{_fmt(primary.get('geomean'))}**",
                f"- Bootstrap 95% CI: **[{_fmt(primary.get('ci_lo'))}, {_fmt(primary.get('ci_hi'))}]**",
                f"- Worst position median: **{_fmt(primary.get('max_position_median'))}**",
                f"- ratio_undefined: **{primary.get('ratio_undefined', False)}**",
                "",
                "| position_id | trace | turn | median_ratio |",
                "| ---: | --- | ---: | ---: |",
            ]
        )
        for row in primary.get("per_position") or []:
            lines.append(
                f"| {row['position_id']} | `{row['trace']}` | {row['turn_index']} | "
                f"{_fmt(row.get('median_ratio'))} |"
            )
    secondary = payload.get("secondary") or {}
    if secondary:
        lines.extend(["", "## Secondary (descriptive)", ""])
        for name, block in secondary.items():
            lines.append(
                f"- {name}: geomean **{_fmt(block.get('geomean'))}** "
                f"CI [{_fmt(block.get('ci_lo'))}, {_fmt(block.get('ci_hi'))}] "
                f"undefined={block.get('ratio_undefined', False)}"
            )
    lines.extend(
        [
            "",
            "## Go / no-go",
            "",
            "GO_FURTHER_DIAGNOSTIC is local mechanism support only: not keep/revert, "
            "not Macondo, not champion, not Moves/Sec, not spread. Any later production "
            "proposal needs a separate preregistration, unused official seeds, and seeded "
            "Macondo validation. This screen authorizes none of those.",
            "",
            f"- Applied status: **{payload.get('status')}**",
            "",
            "## Limitations",
            "",
            "Serial ID under-approximates Macondo thread/parallel endgame. Control T* uses "
            "a 6000 ms SIM cap; treatment uses 5000 ms. Walls are not compute-matched. "
            "T* has no oracle. Combined-14 deadline + best-so-far is expected and is not "
            "an exact-minimax claim.",
            "",
        ]
    )
    OUT_MD.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _summarize_wall(pairs: list[dict], states: tuple[dict, ...]) -> dict:
    per_position = []
    medians: list[float] = []
    undefined = False
    for pos in states:
        pid = pos["position_id"]
        ratios = []
        for repeat in range(N_REPEATS):
            ctrl = next(
                p["wall_ms"]
                for p in pairs
                if p["position_id"] == pid and p["repeat_index"] == repeat and p["arm"] == "control"
            )
            trt = next(
                p["wall_ms"]
                for p in pairs
                if p["position_id"] == pid and p["repeat_index"] == repeat and p["arm"] == "treatment"
            )
            if ctrl <= 0 or trt <= 0:
                raise RuntimeError(f"non-positive primary wall at {pid} repeat {repeat}")
            ratios.append(trt / ctrl)
        median_ratio = statistics.median(ratios)
        medians.append(median_ratio)
        per_position.append(
            {
                "position_id": pid,
                "trace": pos["trace"],
                "turn_index": pos["turn_index"],
                "median_ratio": median_ratio,
                "repeat_ratios": ratios,
            }
        )
    geomean, ci_lo, ci_hi = _bootstrap_ci(medians)
    return {
        "per_position": [
            {
                "position_id": row["position_id"],
                "trace": row["trace"],
                "turn_index": row["turn_index"],
                "median_ratio": row["median_ratio"],
            }
            for row in per_position
        ],
        "geomean": geomean,
        "ci_lo": ci_lo,
        "ci_hi": ci_hi,
        "max_position_median": max(medians) if medians else None,
        "ratio_undefined": undefined,
    }


def _summarize_optional(pairs: list[dict], states: tuple[dict, ...], key: str) -> dict:
    per_position = []
    medians: list[float] = []
    undefined = False
    control_medians = []
    treatment_medians = []
    for pos in states:
        pid = pos["position_id"]
        ratios = []
        ctrl_vals = []
        trt_vals = []
        for repeat in range(N_REPEATS):
            ctrl = next(
                p[key]
                for p in pairs
                if p["position_id"] == pid and p["repeat_index"] == repeat and p["arm"] == "control"
            )
            trt = next(
                p[key]
                for p in pairs
                if p["position_id"] == pid and p["repeat_index"] == repeat and p["arm"] == "treatment"
            )
            ctrl_vals.append(ctrl)
            trt_vals.append(trt)
            if ctrl <= 0 or trt <= 0:
                undefined = True
            else:
                ratios.append(trt / ctrl)
        control_medians.append(statistics.median(ctrl_vals))
        treatment_medians.append(statistics.median(trt_vals))
        per_position.append(
            {
                "position_id": pid,
                "median_ratio": statistics.median(ratios) if ratios and not undefined else None,
            }
        )
        if ratios and not undefined:
            medians.append(statistics.median(ratios))
    out = {
        "per_position": per_position,
        "ratio_undefined": undefined or not medians,
        "control_position_medians": control_medians,
        "treatment_position_medians": treatment_medians,
        "geomean": None,
        "ci_lo": None,
        "ci_hi": None,
    }
    if not out["ratio_undefined"]:
        geomean, ci_lo, ci_hi = _bootstrap_ci(medians)
        out["geomean"] = geomean
        out["ci_lo"] = ci_lo
        out["ci_hi"] = ci_hi
        out["max_position_median"] = max(medians)
    return out


def _fail(payload: dict, failure: str, *, status: str = "FAIL") -> int:
    payload["failure"] = failure
    payload["status"] = status
    payload["candidate"] = "none"
    _persist({"record_type": "FAIL", "error": failure, "traceback": traceback.format_exc()})
    _write_md(payload)
    print(failure, file=sys.stderr)
    return 1


def main() -> int:
    payload: dict = {
        "status": "FAIL",
        "candidate": "none",
        "preregistration": PREREG.name,
        "diagnostic_rng_seed": DIAGNOSTIC_SEED,
        "threshold": THRESHOLD,
        "treatment_deadline_ms": TREATMENT_DEADLINE_MS,
        "n_repeats": N_REPEATS,
        "n_timed_solves": 0,
        "failure": None,
        "integrity": {},
        "isolated_site": ISOLATED_SITE or None,
        "native_module_file": None,
    }
    OUT_JSONL.write_text("", encoding="utf-8")
    if not PREREG.is_file():
        raise RuntimeError("preregistration file missing; refuse to run arms")
    _persist(
        {
            "record_type": "start",
            "preregistration": PREREG.name,
            "diagnostic_rng_seed": DIAGNOSTIC_SEED,
            "threshold": THRESHOLD,
            "treatment_deadline_ms": TREATMENT_DEADLINE_MS,
            "isolated_site": ISOLATED_SITE or None,
        }
    )

    try:
        if os.environ.get("SCRABBLE_ENGINE") != "rust":
            raise RuntimeError("Set SCRABBLE_ENGINE=rust before running the screen")
        if not ISOLATED_SITE:
            raise RuntimeError("BAG_EMPTY_ID_ISOLATED_SITE is required; refuse to load venv native")

        import scrabble_native

        native_file = str(getattr(scrabble_native, "__file__", ""))
        payload["native_module_file"] = native_file
        isolated_resolved = str(Path(ISOLATED_SITE).resolve())
        if Path(native_file).resolve().as_posix().find(Path(isolated_resolved).as_posix()) < 0:
            raise RuntimeError(f"scrabble_native loaded from {native_file}, not isolated site")
        if "mitsake/.venv" in native_file.replace("\\", "/") or "mitsake\\.venv" in native_file:
            raise RuntimeError("refusing to use mitsake/.venv native module")
        if not hasattr(scrabble_native, "solve_bag_empty_id_exact_endgame"):
            raise RuntimeError("isolated native missing solve_bag_empty_id_exact_endgame")
        if native_bridge.BAG_EMPTY_ID_EXACT_DEADLINE_MS != TREATMENT_DEADLINE_MS:
            raise RuntimeError("BAG_EMPTY_ID_EXACT_DEADLINE_MS is not 5000")

        experiment = PACKAGE.parent / "ai-vault-scrabble/AI_Vault/experiments/M-951"
        paths = sorted(experiment.glob("data/*/independent_sampling/turns.jsonl"))
        if len(paths) != 20:
            raise RuntimeError(f"Expected 20 completed control traces, got {len(paths)}")

        eligible: dict[tuple[str, int], dict] = {}
        over: dict[tuple[str, int], dict] = {}
        search_total = 0
        eligible_total = 0
        over_total = 0
        for path in paths:
            trace = path.parent.parent.name
            turns = [
                json.loads(line)
                for line in path.read_text(encoding="utf-8").splitlines()
                if line.strip()
            ]
            for raw in turns:
                if raw.get("player") != raw.get("search_seat") or raw.get("agent_id") != "search":
                    continue
                row = _public_row(raw)
                search_total += 1
                sizes = _sizes(row)
                if sizes["bag_count_before"] == 0 and sizes["combined_rack_tiles"] > THRESHOLD:
                    over_total += 1
                    over[(trace, int(row["turn_index"]))] = {"row": row, **sizes}
                if sizes["bag_count_before"] == 0 and sizes["combined_rack_tiles"] <= THRESHOLD:
                    eligible_total += 1
                    eligible[(trace, int(row["turn_index"]))] = {"row": row, **sizes}

        census = {
            "record_type": "census",
            "n_traces": len(paths),
            "search_seat_decisions": search_total,
            "eligible_total": eligible_total,
            "bag_empty_over_threshold_total": over_total,
        }
        _persist(census)
        if search_total != 236:
            raise RuntimeError(f"expected 236 search-seat decisions, got {search_total}")
        if eligible_total != 8:
            raise RuntimeError(f"expected 8 reference states, got {eligible_total}")
        if over_total != 21:
            raise RuntimeError(f"expected 21 target states, got {over_total}")
        ref_keys = {(item["trace"], item["turn_index"]) for item in REFERENCE_STATES}
        tgt_keys = {(item["trace"], item["turn_index"]) for item in TARGET_STATES}
        if ref_keys != set(eligible.keys()):
            raise RuntimeError("frozen reference (trace, turn_index) set does not match reconstructed set")
        if tgt_keys != set(over.keys()):
            raise RuntimeError("frozen target (trace, turn_index) set does not match reconstructed set")
        for item in REFERENCE_STATES:
            sizes = eligible[(item["trace"], item["turn_index"])]
            if (
                sizes["own_rack_size"] != item["own_rack_size"]
                or sizes["opponent_rack_size_before"] != item["opponent_rack_size_before"]
                or sizes["combined_rack_tiles"] != item["combined_rack_tiles"]
            ):
                raise RuntimeError(f"size mismatch vs frozen table at {item['trace']} {item['turn_index']}")
        for item in TARGET_STATES:
            sizes = over[(item["trace"], item["turn_index"])]
            if (
                sizes["own_rack_size"] != item["own_rack_size"]
                or sizes["opponent_rack_size_before"] != item["opponent_rack_size_before"]
                or sizes["combined_rack_tiles"] != item["combined_rack_tiles"]
            ):
                raise RuntimeError(f"size mismatch vs frozen table at {item['trace']} {item['turn_index']}")

        lexicon = get_cached_lexicon(PACKAGE / "lexicons/nwl23.txt")
        native_bridge._ensure_trie(lexicon)

        prepared: list[dict] = []
        by_ref = {item["position_id"]: item for item in REFERENCE_STATES}
        by_tgt = {item["position_id"]: item for item in TARGET_STATES}
        for item in ALL_STATES:
            cohort = "reference" if item["position_id"].startswith("R") else "target"
            source = eligible if cohort == "reference" else over
            packed = source[(item["trace"], item["turn_index"])]
            view = _view(packed["row"], lexicon)
            game = game_from_public_view(view)
            if len(game.bag) != 0:
                raise RuntimeError(f"reconstructed bag not empty at {item['position_id']}")
            view_ok = public_view_exact_eligible(view, THRESHOLD)
            game_ok = bag_empty_exact_eligible(game, THRESHOLD)
            id_ok = native_bridge.bag_empty_id_exact_public_eligible(game)
            if cohort == "reference":
                if not (view_ok and game_ok):
                    raise RuntimeError(f"reference failed exact eligibility at {item['position_id']}")
            else:
                if view_ok or game_ok or item["combined_rack_tiles"] <= THRESHOLD:
                    raise RuntimeError(f"target unexpectedly exact-eligible at {item['position_id']}")
            if not id_ok:
                raise RuntimeError(f"ID public eligibility failed at {item['position_id']}")
            prepared.append({"item": item, "view": view, "cohort": cohort})

        warmup_ids = ("R0", "T0")
        for pid in warmup_ids:
            slot = next(p for p in prepared if p["item"]["position_id"] == pid)
            view = slot["view"]
            reference = slot["cohort"] == "reference"
            agent = _control_agent(reference=reference)
            agent.rng.seed(DIAGNOSTIC_SEED)
            _CAPTURE.clear()
            agent.choose(view)
            game = game_from_public_view(view)
            native_bridge.native_solve_bag_empty_id_exact(game)
            _persist(
                {
                    "record_type": "warmup",
                    "position_id": pid,
                    "cohort": slot["cohort"],
                    "warmup": True,
                    "discarded": True,
                }
            )

        timed: list[dict] = []
        pair_meta: list[dict] = []
        for slot in prepared:
            item = slot["item"]
            view = slot["view"]
            cohort = slot["cohort"]
            reference = cohort == "reference"
            for repeat in range(N_REPEATS):
                order = ("control", "treatment") if repeat % 2 == 0 else ("treatment", "control")
                pair_legal: dict[str, bool] = {}
                pair_scores: dict[str, int] = {}
                for arm in order:
                    _CAPTURE.clear()
                    started = time.perf_counter()
                    cpu_started = time.process_time()
                    if arm == "control":
                        agent = _control_agent(reference=reference)
                        agent.rng.seed(DIAGNOSTIC_SEED)
                        chosen = agent.choose(view)
                        stats = agent.last_stats
                        if stats is None:
                            raise RuntimeError("missing last_stats")
                        legal = _move_legal(view.board, view.rack, view.lexicon, chosen)
                        rec = {
                            "record_type": "solve",
                            "warmup": False,
                            "cohort": cohort,
                            "position_id": item["position_id"],
                            "trace": item["trace"],
                            "turn_index": item["turn_index"],
                            "own_rack_size": item["own_rack_size"],
                            "opponent_rack_size_before": item["opponent_rack_size_before"],
                            "combined_rack_tiles": item["combined_rack_tiles"],
                            "bag_count_before": 0,
                            "arm": arm,
                            "repeat_index": repeat,
                            "order": "".join("A" if name == "control" else "B" for name in order),
                            "wall_ms": (time.perf_counter() - started) * 1000.0,
                            "cpu_ms": (time.process_time() - cpu_started) * 1000.0,
                            "legal": bool(legal),
                            "exact_seconds": float(stats.exact_seconds),
                            "exact_nodes": int(stats.exact_nodes),
                            "exact_solves": int(stats.exact_solves),
                            "exact_endgame_fallback": bool(stats.exact_endgame_fallback),
                            "depth2_trials_full": int(stats.depth2_trials_full),
                            "depth2_trials_fallback_depth1": int(stats.depth2_trials_fallback_depth1),
                            "nodes": int(stats.exact_nodes),
                            "completed_depth": None,
                            "greedy_leaves": None,
                            "slowroll_stop": None,
                            "pv_root_matches": None,
                            "complete": bool(stats.exact_solves == 1 and not stats.exact_endgame_fallback),
                            "fallback": bool(stats.exact_endgame_fallback),
                            "clock_overrun": False,
                            "solver_path": _CAPTURE.get("path"),
                        }
                        if reference:
                            if "score_diff" not in _CAPTURE:
                                raise RuntimeError(f"control exact wrap missing score_diff at {item['position_id']}")
                            rec["score_diff"] = int(_CAPTURE["score_diff"])
                            pair_scores[arm] = int(_CAPTURE["score_diff"])
                            rec["complete"] = bool(
                                rec["exact_solves"] == 1
                                and not rec["exact_endgame_fallback"]
                                and bool(_CAPTURE.get("completed", False))
                            )
                    else:
                        game = game_from_public_view(view)
                        result, id_stats = native_bridge.native_solve_bag_empty_id_exact(game)
                        wall_ms = (time.perf_counter() - started) * 1000.0
                        cpu_ms = (time.process_time() - cpu_started) * 1000.0
                        legal = _move_legal(game.board, game.racks[game.turn], game.lexicon, result.move)
                        overrun = wall_ms > TREATMENT_OVERRUN_MS
                        rec = {
                            "record_type": "solve",
                            "warmup": False,
                            "cohort": cohort,
                            "position_id": item["position_id"],
                            "trace": item["trace"],
                            "turn_index": item["turn_index"],
                            "own_rack_size": item["own_rack_size"],
                            "opponent_rack_size_before": item["opponent_rack_size_before"],
                            "combined_rack_tiles": item["combined_rack_tiles"],
                            "bag_count_before": 0,
                            "arm": arm,
                            "repeat_index": repeat,
                            "order": "".join("A" if name == "control" else "B" for name in order),
                            "wall_ms": wall_ms,
                            "cpu_ms": cpu_ms,
                            "legal": bool(legal),
                            "nodes": int(result.nodes),
                            "completed_depth": int(id_stats["completed_depth"]),
                            "greedy_leaves": int(id_stats["greedy_leaves"]),
                            "slowroll_stop": str(id_stats["stop_reason"]),
                            "pv_root_matches": int(id_stats["pv_root_matches"]),
                            "complete": bool(id_stats["complete"]),
                            "fallback": bool(id_stats["fallback"]),
                            "clock_overrun": bool(overrun),
                            "deadline_ms": int(id_stats["deadline_ms"]),
                            "ply_cap": int(id_stats["ply_cap"]),
                            "solver_elapsed_ms": float(id_stats["elapsed_ms"]),
                        }
                        if rec["deadline_ms"] != TREATMENT_DEADLINE_MS:
                            raise RuntimeError("treatment deadline_ms is not 5000")
                        if reference:
                            rec["score_diff"] = int(result.score_diff)
                            pair_scores[arm] = int(result.score_diff)
                    timed.append(rec)
                    _persist(rec)
                    pair_legal[arm] = bool(rec["legal"])
                    payload["n_timed_solves"] = len(timed)

                pair_rec = {
                    "record_type": "pair_integrity",
                    "cohort": cohort,
                    "position_id": item["position_id"],
                    "repeat_index": repeat,
                    "legal_control": pair_legal["control"],
                    "legal_treatment": pair_legal["treatment"],
                }
                if reference:
                    if "control" not in pair_scores or "treatment" not in pair_scores:
                        raise RuntimeError(f"missing reference score_diff at {item['position_id']} repeat {repeat}")
                    regret = int(pair_scores["control"]) - int(pair_scores["treatment"])
                    pair_rec["score_diff_agreement"] = regret == 0
                    pair_rec["regret"] = regret
                    pair_rec["score_diff_control"] = int(pair_scores["control"])
                    pair_rec["score_diff_treatment"] = int(pair_scores["treatment"])
                pair_meta.append(pair_rec)
                _persist(pair_rec)

        payload["n_timed_solves"] = len(timed)
        if len(timed) != EXPECTED_TIMED:
            raise RuntimeError(f"expected {EXPECTED_TIMED} timed solves, got {len(timed)}")

        legal_all = all(r["legal"] for r in timed)
        treatment_legal_all = all(r["legal"] for r in timed if r["arm"] == "treatment")
        overrun_count = sum(1 for r in timed if r["arm"] == "treatment" and r["clock_overrun"])
        ref_control = [r for r in timed if r["cohort"] == "reference" and r["arm"] == "control"]
        ref_control_complete = all(
            r["exact_solves"] == 1 and not r["exact_endgame_fallback"] and r["complete"]
            for r in ref_control
        )
        ref_pairs = [p for p in pair_meta if p["cohort"] == "reference"]
        regret_all_zero = all(p.get("regret") == 0 and p.get("score_diff_agreement") for p in ref_pairs)
        both_legal_ref = all(p["legal_control"] and p["legal_treatment"] for p in ref_pairs)
        integrity_1_6 = (
            legal_all
            and treatment_legal_all
            and overrun_count == 0
            and len(timed) == EXPECTED_TIMED
            and ref_control_complete
            and regret_all_zero
        )
        integrity = {
            "legal_all": legal_all,
            "treatment_legal_all": treatment_legal_all,
            "treatment_overrun_count": overrun_count,
            "n_timed": len(timed),
            "reference_control_exact_complete": ref_control_complete,
            "reference_regret_all_zero": regret_all_zero,
            "reference_both_legal": both_legal_ref,
            "integrity_1_6": integrity_1_6,
        }
        payload["integrity"] = integrity
        payload["primary_reference"] = _summarize_wall(
            [r for r in timed if r["cohort"] == "reference"], REFERENCE_STATES
        )
        payload["primary_target"] = _summarize_wall(
            [r for r in timed if r["cohort"] == "target"], TARGET_STATES
        )
        payload["secondary"] = {
            "reference_cpu": _summarize_optional(
                [r for r in timed if r["cohort"] == "reference"], REFERENCE_STATES, "cpu_ms"
            ),
            "target_cpu": _summarize_optional(
                [r for r in timed if r["cohort"] == "target"], TARGET_STATES, "cpu_ms"
            ),
            "reference_nodes": _summarize_optional(
                [r for r in timed if r["cohort"] == "reference"], REFERENCE_STATES, "nodes"
            ),
            "target_nodes": _summarize_optional(
                [r for r in timed if r["cohort"] == "target"], TARGET_STATES, "nodes"
            ),
        }

        go = integrity_1_6 and regret_all_zero and both_legal_ref and overrun_count == 0
        if not ref_control_complete or not legal_all or overrun_count or not treatment_legal_all:
            payload["status"] = "INVALID"
            payload["candidate"] = "none"
            payload["failure"] = "integrity failure (illegal, missing fallback/action, overrun, or incomplete R* control exact)"
        elif not go:
            payload["status"] = "NO_CANDIDATE"
            payload["candidate"] = "none"
        else:
            payload["status"] = "GO_FURTHER_DIAGNOSTIC"
            payload["candidate"] = "bag_empty_id_exact_serial"

        _persist({"record_type": "summary", "status": payload["status"], **integrity})
        _persist({"record_type": "primary_reference", **payload["primary_reference"]})
        _persist({"record_type": "primary_target", **payload["primary_target"]})
        _persist({"record_type": "secondary", **{k: {kk: vv for kk, vv in v.items() if kk != "per_position"} for k, v in payload["secondary"].items()}})
        _write_md(payload)
        return 0 if payload["status"] != "FAIL" else 1
    except Exception as exc:
        return _fail(payload, f"{type(exc).__name__}: {exc}")


if __name__ == "__main__":
    raise SystemExit(main())
