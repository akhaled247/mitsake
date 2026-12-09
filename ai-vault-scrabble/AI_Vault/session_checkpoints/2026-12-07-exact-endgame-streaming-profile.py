"""Preregistered diagnostic exact-endgame streaming screen.

Follows 2026-12-07-exact-endgame-streaming-preregistration.md.
No engine/test edits. Does not write racks, boards, moves, words, winners,
or M951 scores.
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

PACKAGE = Path(__file__).resolve().parents[3] / "mitsake"
sys.path.insert(0, str(PACKAGE))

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

OUT_JSONL = Path(__file__).with_name("2026-12-07-exact-endgame-streaming-profile.jsonl")
OUT_MD = Path(__file__).with_name("2026-12-07-exact-endgame-streaming-profile.md")
PREREG = Path(__file__).with_name("2026-12-07-exact-endgame-streaming-preregistration.md")

DIAGNOSTIC_SEED = 0
THRESHOLD = EXACT_ENDGAME_TILE_THRESHOLD
N_REPEATS = 5
BUDGET_MS = 5000
BOOTSTRAP_B = 10000
BOOTSTRAP_SEED = 0
PASS_GEOMEAN_MAX = 0.90
PASS_CI_UPPER_LT = 1.0
PASS_POS_MEDIAN_MAX = 1.25
CONTROL_STREAMING = False
TREATMENT_STREAMING = True
REQUIRED_STATS = (
    "generated_actions",
    "streamed_cutoff_nodes",
    "deadline_movegen_interruptions",
)

FROZEN_STATES = (
    {"position_id": 0, "trace": "20298092", "turn_index": 22, "own_rack_size": 2, "opponent_rack_size_before": 1, "combined_rack_tiles": 3},
    {"position_id": 1, "trace": "20298093", "turn_index": 22, "own_rack_size": 3, "opponent_rack_size_before": 2, "combined_rack_tiles": 5},
    {"position_id": 2, "trace": "20298094", "turn_index": 22, "own_rack_size": 2, "opponent_rack_size_before": 1, "combined_rack_tiles": 3},
    {"position_id": 3, "trace": "20298095", "turn_index": 24, "own_rack_size": 1, "opponent_rack_size_before": 2, "combined_rack_tiles": 3},
    {"position_id": 4, "trace": "20298104", "turn_index": 24, "own_rack_size": 2, "opponent_rack_size_before": 1, "combined_rack_tiles": 3},
    {"position_id": 5, "trace": "20298107", "turn_index": 20, "own_rack_size": 4, "opponent_rack_size_before": 2, "combined_rack_tiles": 6},
    {"position_id": 6, "trace": "20298109", "turn_index": 24, "own_rack_size": 4, "opponent_rack_size_before": 2, "combined_rack_tiles": 6},
    {"position_id": 7, "trace": "20298110", "turn_index": 20, "own_rack_size": 4, "opponent_rack_size_before": 2, "combined_rack_tiles": 6},
)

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

SHARED_KW = {
    "time_budget_ms": BUDGET_MS,
    "max_rack_tiles": THRESHOLD,
    "preserve_completed_root_action": False,
    "root_order": 0,
    "internal_order": 0,
    "tt_action_ordering": False,
    "fallback_policy": 0,
}


def _persist(obj: dict) -> None:
    with OUT_JSONL.open("a", encoding="utf-8", newline="\n") as handle:
        handle.write(json.dumps(obj, ensure_ascii=False) + "\n")
        handle.flush()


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
    rack_sizes = row["rack_sizes_before"]
    if not isinstance(rack_sizes, (list, tuple)) or len(rack_sizes) != 2:
        raise RuntimeError("rack_sizes_before is not a 2-length public pair")
    if player not in (0, 1):
        raise RuntimeError("player not a public seat index")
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


def _move_legal(game, move) -> bool:
    if move is None:
        return False
    if move.kind != "play":
        return move.kind in ("pass", "exchange")
    token = _action_token(move)
    rack = game.racks[game.turn]
    for candidate in generate_plays(game.board, rack, game.lexicon):
        if _action_token(candidate) == token:
            return True
    return False


def _solve(game, *, streaming: bool):
    returned = native_bridge.native_solve_exact_bounded_diagnostic(
        game,
        root_player=game.turn,
        streaming=streaming,
        **SHARED_KW,
    )
    if not isinstance(returned, tuple) or len(returned) != 4:
        raise RuntimeError(
            f"unexpected diagnostic return arity: {type(returned)!r} "
            f"len={getattr(returned, '__len__', lambda: '?')()}"
        )
    result, complete, elapsed_ms, stats = returned
    if not isinstance(stats, dict):
        raise RuntimeError("diagnostic stats is not a dict")
    missing = [key for key in REQUIRED_STATS if key not in stats]
    if missing:
        raise RuntimeError(f"diagnostic stats missing {missing}")
    return result, bool(complete), float(elapsed_ms), stats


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


def _summarize_metric(pairs: list[dict], key: str, *, require_positive: bool) -> dict:
    per_position = []
    medians = []
    undefined = False
    for pos in FROZEN_STATES:
        pid = pos["position_id"]
        ctrl_vals = []
        trt_vals = []
        for repeat in range(N_REPEATS):
            ctrl = next(
                p[key]
                for p in pairs
                if p["position_id"] == pid
                and p["repeat_index"] == repeat
                and p["arm"] == "control"
            )
            trt = next(
                p[key]
                for p in pairs
                if p["position_id"] == pid
                and p["repeat_index"] == repeat
                and p["arm"] == "treatment"
            )
            ctrl_vals.append(ctrl)
            trt_vals.append(trt)
            if ctrl <= 0 or trt <= 0:
                if require_positive:
                    raise RuntimeError(f"non-positive {key} at position {pid} repeat {repeat}")
                undefined = True
        ctrl_median = statistics.median(ctrl_vals)
        trt_median = statistics.median(trt_vals)
        row = {
            "position_id": pid,
            "trace": pos["trace"],
            "turn_index": pos["turn_index"],
            "control_median": ctrl_median,
            "treatment_median": trt_median,
        }
        if undefined or ctrl_median <= 0 or trt_median <= 0:
            row["median_ratio"] = None
            undefined = True
        else:
            median_ratio = trt_median / ctrl_median
            medians.append(median_ratio)
            row["median_ratio"] = median_ratio
        per_position.append(row)
    if undefined or len(medians) != len(FROZEN_STATES):
        return {
            "ratio_undefined": True,
            "per_position": per_position,
            "geomean": None,
            "ci_lo": None,
            "ci_hi": None,
            "max_position_median": None,
        }
    geomean, ci_lo, ci_hi = _bootstrap_ci(medians)
    return {
        "ratio_undefined": False,
        "per_position": per_position,
        "geomean": geomean,
        "ci_lo": ci_lo,
        "ci_hi": ci_hi,
        "max_position_median": max(medians),
        "gate_geomean": geomean <= PASS_GEOMEAN_MAX,
        "gate_ci": ci_hi < PASS_CI_UPPER_LT,
        "gate_max_pos": max(medians) <= PASS_POS_MEDIAN_MAX,
    }


def _write_md(payload: dict) -> None:
    lines = [
        "---",
        "title: Exact-endgame streaming diagnostic screen results",
        "audience: agent",
        "agent_load: default",
        "date: 2026-12-07",
        "---",
        "",
        "# 2026-12-07 exact-endgame streaming profile",
        "",
        "Diagnostic-only bounded path. Prereg: "
        "`2026-12-07-exact-endgame-streaming-preregistration.md`. "
        "No engine edits, games, benchmark, or official seed. Artifacts omit racks, "
        "boards, moves, words, winners, and M951 scores. Not unbounded-production evidence.",
        "",
        f"- Status: **{payload.get('status')}**",
        f"- Candidate: **{payload.get('candidate')}**",
        f"- Diagnostic RNG: **{DIAGNOSTIC_SEED}**; threshold **{THRESHOLD}**; "
        f"budget **{BUDGET_MS}** ms; repeats **{N_REPEATS}**; bootstrap B **{BOOTSTRAP_B}**.",
        f"- Timed solves recorded: **{payload.get('n_timed_solves', 0)}** / 80.",
        "- Knob: `streaming` False vs True (existing streaming move generation); "
        "`root_order=0`; `internal_order=0`; `tt_action_ordering=False`; "
        "`fallback_policy=0`; `preserve_completed_root_action=False`.",
    ]
    if payload.get("failure"):
        lines.extend(["", f"- Failure: `{payload['failure']}`"])
    primary = payload.get("primary") or {}
    if primary:
        lines.extend(
            [
                "",
                "## Primary (elapsed_ms treatment/control)",
                "",
                f"- Geomean of 8 position medians: **{primary.get('geomean')}**",
                f"- Bootstrap 95% CI: **[{primary.get('ci_lo')}, {primary.get('ci_hi')}]**",
                f"- Max position median ratio: **{primary.get('max_position_median')}**",
                f"- Gates: geomean<=0.90 {primary.get('gate_geomean')}; "
                f"CI upper<1.0 {primary.get('gate_ci')}; "
                f"worst position<=1.25 {primary.get('gate_max_pos')}.",
                "",
                "| position_id | trace | turn | median_ratio | control_median_ms | treatment_median_ms |",
                "| ---: | --- | ---: | ---: | ---: | ---: |",
            ]
        )
        for row in primary.get("per_position") or []:
            lines.append(
                f"| {row['position_id']} | `{row['trace']}` | {row['turn_index']} | "
                f"{row['median_ratio']} | {row.get('control_median')} | {row.get('treatment_median')} |"
            )
    secondary = payload.get("secondary") or {}
    if secondary:
        lines.extend(["", "## Secondary (descriptive)", ""])
        for name, block in secondary.items():
            if not isinstance(block, dict):
                continue
            if block.get("ratio_undefined"):
                lines.append(f"- {name}: ratio_undefined=true (non-positive paired values)")
                for row in block.get("per_position") or []:
                    lines.append(
                        f"  - position {row['position_id']}: control_median={row.get('control_median')} "
                        f"treatment_median={row.get('treatment_median')}"
                    )
            else:
                lines.append(
                    f"- {name} geomean of position medians: **{block.get('geomean')}** "
                    f"CI [{block.get('ci_lo')}, {block.get('ci_hi')}]"
                )
    integrity = payload.get("integrity") or {}
    if integrity:
        lines.extend(
            [
                "",
                "## Integrity",
                "",
                f"- All complete no fallback: **{integrity.get('all_complete')}**",
                f"- Score-diff parity all pairs: **{integrity.get('score_diff_parity_all')}**",
                f"- Legal action parity all pairs: **{integrity.get('action_parity_all')}**",
            ]
        )
    lines.extend(
        [
            "",
            "## Limitations",
            "",
            "Local public-state reconstruction and bounded diagnostic exact replays. "
            "Not a game, not paired court, not Macondo, not promotion, and not a transfer "
            "check onto unbounded production SearchAgent exact. Passing this screen does "
            "not change champion/defaults.",
            "",
        ]
    )
    OUT_MD.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _compact_metric(block: dict) -> dict:
    out = {
        "ratio_undefined": bool(block.get("ratio_undefined")),
        "geomean": block.get("geomean"),
        "ci_lo": block.get("ci_lo"),
        "ci_hi": block.get("ci_hi"),
        "max_position_median": block.get("max_position_median"),
    }
    if "gate_geomean" in block:
        out["gate_geomean"] = block["gate_geomean"]
        out["gate_ci"] = block["gate_ci"]
        out["gate_max_pos"] = block["gate_max_pos"]
    out["per_position"] = [
        {
            "position_id": row["position_id"],
            "trace": row["trace"],
            "turn_index": row["turn_index"],
            "median_ratio": row.get("median_ratio"),
            "control_median": row.get("control_median"),
            "treatment_median": row.get("treatment_median"),
        }
        for row in block.get("per_position") or []
    ]
    return out


def main() -> int:
    payload: dict = {
        "status": "FAIL",
        "candidate": "none",
        "preregistration": PREREG.name,
        "diagnostic_rng_seed": DIAGNOSTIC_SEED,
        "threshold": THRESHOLD,
        "budget_ms": BUDGET_MS,
        "n_repeats": N_REPEATS,
        "n_timed_solves": 0,
        "failure": None,
        "integrity": {},
        "primary": None,
        "secondary": None,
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
            "budget_ms": BUDGET_MS,
            "control_streaming": CONTROL_STREAMING,
            "treatment_streaming": TREATMENT_STREAMING,
            "root_order": 0,
            "internal_order": 0,
            "tt_action_ordering": False,
            "fallback_policy": 0,
            "preserve_completed_root_action": False,
            "max_rack_tiles": THRESHOLD,
        }
    )

    try:
        if os.environ.get("SCRABBLE_ENGINE") != "rust":
            raise RuntimeError("Set SCRABBLE_ENGINE=rust before running the screen")
        if not hasattr(native_bridge, "native_solve_exact_bounded_diagnostic"):
            raise RuntimeError("native_solve_exact_bounded_diagnostic missing")

        experiment = PACKAGE.parent / "ai-vault-scrabble/AI_Vault/experiments/M-951"
        paths = sorted(experiment.glob("data/*/independent_sampling/turns.jsonl"))
        if len(paths) != 20:
            raise RuntimeError(f"Expected 20 completed control traces, got {len(paths)}")

        eligible: dict[tuple[str, int], dict] = {}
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
        if eligible_total != 8:
            raise RuntimeError(f"expected 8 eligible states, got {eligible_total}")
        frozen_keys = {(item["trace"], item["turn_index"]) for item in FROZEN_STATES}
        if frozen_keys != set(eligible.keys()):
            raise RuntimeError("frozen (trace, turn_index) set does not match eligible set")
        for item in FROZEN_STATES:
            sizes = eligible[(item["trace"], item["turn_index"])]
            if (
                sizes["own_rack_size"] != item["own_rack_size"]
                or sizes["opponent_rack_size_before"] != item["opponent_rack_size_before"]
                or sizes["combined_rack_tiles"] != item["combined_rack_tiles"]
            ):
                raise RuntimeError(
                    f"size mismatch vs frozen table at {item['trace']} {item['turn_index']}"
                )

        lexicon = get_cached_lexicon(PACKAGE / "lexicons/nwl23.txt")
        native_bridge._ensure_trie(lexicon)
        views = []
        for item in FROZEN_STATES:
            row = eligible[(item["trace"], item["turn_index"])]["row"]
            view = _view(row, lexicon)
            if not public_view_exact_eligible(view, THRESHOLD):
                raise RuntimeError(
                    f"view failed exact eligibility at {item['trace']} {item['turn_index']}"
                )
            game = game_from_public_view(view)
            if not bag_empty_exact_eligible(game, THRESHOLD):
                raise RuntimeError(
                    f"game failed exact eligibility at {item['trace']} {item['turn_index']}"
                )
            views.append(view)

        for streaming in (CONTROL_STREAMING, TREATMENT_STREAMING):
            game = game_from_public_view(views[0])
            _solve(game, streaming=streaming)
            _persist(
                {
                    "record_type": "warmup",
                    "streaming": streaming,
                    "discarded": True,
                }
            )

        timed: list[dict] = []
        pair_meta: dict[tuple[int, int], dict] = {}
        for item, view in zip(FROZEN_STATES, views):
            for repeat in range(N_REPEATS):
                order = ("control", "treatment") if repeat % 2 == 0 else ("treatment", "control")
                pair_scores: dict[str, int] = {}
                pair_actions: dict[str, tuple] = {}
                pair_legal: dict[str, bool] = {}
                for arm in order:
                    streaming = TREATMENT_STREAMING if arm == "treatment" else CONTROL_STREAMING
                    game = game_from_public_view(view)
                    started = time.perf_counter()
                    result, complete, elapsed_ms, stats = _solve(game, streaming=streaming)
                    wall_ms = (time.perf_counter() - started) * 1000.0
                    exact_flag = bool(getattr(result, "exact", complete))
                    fallback = (not complete) or (not exact_flag)
                    if fallback:
                        rec = {
                            "record_type": "incomplete",
                            "position_id": item["position_id"],
                            "trace": item["trace"],
                            "turn_index": item["turn_index"],
                            "arm": arm,
                            "streaming": streaming,
                            "root_order": 0,
                            "internal_order": 0,
                            "repeat_index": repeat,
                            "complete": complete,
                            "exact": exact_flag,
                            "fallback": True,
                            "wall_ms": wall_ms,
                            "elapsed_ms": elapsed_ms,
                            "nodes": int(result.nodes),
                            "generated_actions": int(stats["generated_actions"]),
                            "streamed_cutoff_nodes": int(stats["streamed_cutoff_nodes"]),
                            "deadline_movegen_interruptions": int(
                                stats["deadline_movegen_interruptions"]
                            ),
                        }
                        timed.append(rec)
                        _persist(rec)
                        payload["n_timed_solves"] = len(timed)
                        payload["failure"] = (
                            f"incomplete/fallback solve position={item['position_id']} "
                            f"repeat={repeat} arm={arm}"
                        )
                        payload["status"] = "INVALID"
                        payload["candidate"] = "none"
                        _persist({"record_type": "FAIL", "error": payload["failure"]})
                        _write_md(payload)
                        return 1
                    if elapsed_ms <= 0:
                        raise RuntimeError(
                            f"non-positive elapsed_ms at position {item['position_id']} "
                            f"repeat={repeat} arm={arm}"
                        )
                    legal = _move_legal(game, result.move)
                    rec = {
                        "record_type": "solve",
                        "position_id": item["position_id"],
                        "trace": item["trace"],
                        "turn_index": item["turn_index"],
                        "own_rack_size": item["own_rack_size"],
                        "opponent_rack_size_before": item["opponent_rack_size_before"],
                        "combined_rack_tiles": item["combined_rack_tiles"],
                        "bag_count_before": 0,
                        "arm": arm,
                        "streaming": streaming,
                        "root_order": 0,
                        "internal_order": 0,
                        "repeat_index": repeat,
                        "order": "".join("A" if name == "control" else "B" for name in order),
                        "wall_ms": wall_ms,
                        "elapsed_ms": elapsed_ms,
                        "nodes": int(result.nodes),
                        "generated_actions": int(stats["generated_actions"]),
                        "streamed_cutoff_nodes": int(stats["streamed_cutoff_nodes"]),
                        "deadline_movegen_interruptions": int(
                            stats["deadline_movegen_interruptions"]
                        ),
                        "complete": complete,
                        "exact": exact_flag,
                        "fallback": False,
                    }
                    timed.append(rec)
                    _persist(rec)
                    pair_scores[arm] = int(result.score_diff)
                    pair_actions[arm] = _action_token(result.move)
                    pair_legal[arm] = bool(legal)
                score_parity = pair_scores["control"] == pair_scores["treatment"]
                action_parity = (
                    pair_legal["control"]
                    and pair_legal["treatment"]
                    and pair_actions["control"] == pair_actions["treatment"]
                )
                pair_rec = {
                    "record_type": "pair_integrity",
                    "position_id": item["position_id"],
                    "repeat_index": repeat,
                    "score_diff_parity": score_parity,
                    "action_parity": action_parity,
                    "legal_control": pair_legal["control"],
                    "legal_treatment": pair_legal["treatment"],
                }
                _persist(pair_rec)
                pair_meta[(item["position_id"], repeat)] = pair_rec
                if not score_parity or not action_parity:
                    payload["n_timed_solves"] = len(timed)
                    payload["failure"] = (
                        f"parity failure position={item['position_id']} repeat={repeat} "
                        f"score_diff_parity={score_parity} action_parity={action_parity}"
                    )
                    payload["status"] = "INVALID"
                    payload["candidate"] = "none"
                    _persist({"record_type": "FAIL", "error": payload["failure"]})
                    _write_md(payload)
                    return 1

        payload["n_timed_solves"] = len(timed)
        if len(timed) != 80:
            raise RuntimeError(f"expected 80 timed solves, got {len(timed)}")

        primary = _summarize_metric(timed, "elapsed_ms", require_positive=True)
        nodes = _summarize_metric(timed, "nodes", require_positive=False)
        generated = _summarize_metric(timed, "generated_actions", require_positive=False)
        streamed = _summarize_metric(timed, "streamed_cutoff_nodes", require_positive=False)
        interruptions = _summarize_metric(
            timed, "deadline_movegen_interruptions", require_positive=False
        )
        all_complete = all(r["complete"] and r["exact"] and not r["fallback"] for r in timed)
        score_all = all(v["score_diff_parity"] for v in pair_meta.values())
        action_all = all(v["action_parity"] for v in pair_meta.values())
        integrity = {
            "all_complete": all_complete,
            "score_diff_parity_all": score_all,
            "action_parity_all": action_all,
            "n_pairs": len(pair_meta),
        }
        payload["integrity"] = integrity
        payload["primary"] = _compact_metric(primary)
        payload["secondary"] = {
            "nodes": _compact_metric(nodes),
            "generated_actions": _compact_metric(generated),
            "streamed_cutoff_nodes": _compact_metric(streamed),
            "deadline_movegen_interruptions": _compact_metric(interruptions),
        }
        passed = (
            all_complete
            and score_all
            and action_all
            and primary.get("gate_geomean") is True
            and primary.get("gate_ci") is True
            and primary.get("gate_max_pos") is True
        )
        payload["status"] = "PASS" if passed else "NO_CANDIDATE"
        payload["candidate"] = "streaming_bounded_diagnostic" if passed else "none"
        _persist({"record_type": "summary", **payload["primary"], "status": payload["status"]})
        _persist({"record_type": "secondary", **payload["secondary"]})
        _persist({"record_type": "integrity", **integrity, "status": payload["status"]})
        _write_md(payload)
        return 0
    except Exception as exc:
        failure = f"{type(exc).__name__}: {exc}"
        payload["failure"] = failure
        payload["status"] = "FAIL"
        payload["candidate"] = "none"
        _persist(
            {
                "record_type": "FAIL",
                "error": failure,
                "traceback": traceback.format_exc(),
            }
        )
        _write_md(payload)
        print(failure, file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
