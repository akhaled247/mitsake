"""Diagnostic-only M951 exact-endgame eligibility and workload audit.

Parses local M-951 independent_sampling control traces. Uses only predecision
public position fields. Diagnostic SearchAgent RNG seed is 0, not archived
game seeds. Does not inspect post-move outcomes, reserve official seeds, or
edit engine/native/test/frozen M951/M959 data.
"""

from __future__ import annotations

import json
import os
import statistics
import sys
import time
import traceback
from pathlib import Path

PACKAGE = Path(__file__).resolve().parents[3] / "mitsake"
sys.path.insert(0, str(PACKAGE))

from scrabble_engine.agents import SearchAgent
from scrabble_engine.endgame import EXACT_ENDGAME_TILE_THRESHOLD, public_view_exact_eligible
from scrabble_engine.lexicon import get_cached_lexicon
from scripts.m312_posterior_phase_audit import _view

OUT_JSONL = Path(__file__).with_name("2026-12-07-exact-endgame-profile.jsonl")
OUT_JSON = Path(__file__).with_name("2026-12-07-exact-endgame-profile.json")
OUT_MD = Path(__file__).with_name("2026-12-07-exact-endgame-profile.md")
DIAGNOSTIC_SEED = 0
MAX_SOLVES = 12
THRESHOLD = EXACT_ENDGAME_TILE_THRESHOLD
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


def _persist(path: Path, obj: dict) -> None:
    with path.open("a", encoding="utf-8", newline="\n") as handle:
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
    own_from_acting = len(acting)
    public_view = row["public_view_before"]
    pv_own = public_view.get("rack")
    if not isinstance(pv_own, (str, list, tuple)):
        raise RuntimeError("public_view_before.rack is not a public rack sequence")
    own_from_pv = len(pv_own)
    if "opponent_rack_size" not in public_view:
        raise RuntimeError("public_view_before missing opponent_rack_size")
    opp_from_pv = int(public_view["opponent_rack_size"])
    if "bag_count" not in public_view:
        raise RuntimeError("public_view_before missing bag_count")
    bag_from_pv = int(public_view["bag_count"])
    bag = int(row["bag_count_before"])
    if own_from_sizes != own_from_acting or own_from_sizes != own_from_pv:
        raise RuntimeError("public own-rack size fields disagree")
    if opp_from_sizes != opp_from_pv:
        raise RuntimeError("public opponent-rack size fields disagree")
    if bag != bag_from_pv:
        raise RuntimeError("public bag_count fields disagree")
    combined = own_from_sizes + opp_from_sizes
    return {
        "own_rack_size": own_from_sizes,
        "opponent_rack_size_before": opp_from_sizes,
        "bag_count_before": bag,
        "combined_rack_tiles": combined,
    }


def _is_search_seat(row: dict) -> bool:
    return int(row["player"]) == int(row["search_seat"]) and row["agent_id"] == "search"


def _eligible(sizes: dict) -> bool:
    return sizes["bag_count_before"] == 0 and sizes["combined_rack_tiles"] <= THRESHOLD


def _select_across_traces(by_trace: dict[str, list[dict]], limit: int) -> list[dict]:
    selected: list[dict] = []
    cursors = {trace: 0 for trace in by_trace}
    while len(selected) < limit:
        progressed = False
        for trace in by_trace:
            index = cursors[trace]
            rows = by_trace[trace]
            if index >= len(rows):
                continue
            selected.append(rows[index])
            cursors[trace] = index + 1
            progressed = True
            if len(selected) >= limit:
                break
        if not progressed:
            break
    return selected


def _agent() -> SearchAgent:
    return SearchAgent(
        seed=DIAGNOSTIC_SEED,
        candidates=12,
        trials=8,
        rollout_depth=2,
        rollout_depth_ms_cap=6000,
        candidate_pool="equity_score_union",
        depth2_inner_eval="score",
        exact_endgame=True,
        exact_endgame_tile_threshold=THRESHOLD,
    )


def _timing_summary(values: list[float]) -> dict:
    if not values:
        return {"count": 0, "min": None, "median": None, "mean": None, "max": None}
    return {
        "count": len(values),
        "min": min(values),
        "median": statistics.median(values),
        "mean": statistics.mean(values),
        "max": max(values),
    }


def _write_md(aggregate: dict) -> None:
    census = aggregate.get("census") or {}
    solves = aggregate.get("solves") or []
    lines = [
        "---",
        "title: M-951 diagnostic exact-endgame workload audit",
        "audience: agent",
        "agent_load: default",
        "date: 2026-12-07",
        "---",
        "",
        "# 2026-12-07 exact-endgame profile",
        "",
        "## Scope",
        "",
        "Diagnostic-only audit of local M951 `independent_sampling` control traces. "
        "Only predecision public position fields were parsed. Search-seat rows are "
        "`player == search_seat` and `agent_id == search`. Exact-endgame eligibility "
        f"is `bag_count_before == 0` and public own rack size + mapped "
        f"`opponent_rack_size_before` <= **{THRESHOLD}** (current "
        "`EXACT_ENDGAME_TILE_THRESHOLD`). The named field `opponent_rack_size_before` "
        "is absent at row top-level; it is taken as `rack_sizes_before[1-player]` "
        "and cross-checked against `public_view_before.opponent_rack_size`. "
        "PublicView reconstruction used `scripts.m312_posterior_phase_audit._view`. "
        "SearchAgent RNG seed is the fixed diagnostic value **0**, not archived "
        "game seeds. No engine/native/test/frozen M951/M959 edits. No games, "
        "benchmarks, pytest, or official seed reservation. Outputs omit rack "
        "letters, moves, scores, and boards.",
        "",
        f"Raw JSONL: `{OUT_JSONL.name}`. Aggregate JSON: `{OUT_JSON.name}`.",
        "",
        "## Census",
        "",
        f"- Traces: **{census.get('n_traces', 0)}**.",
        f"- Search-seat decisions scanned: **{census.get('search_seat_decisions', 0)}**.",
        f"- Eligible total: **{census.get('eligible_total', 0)}**.",
        f"- Bag-empty but over threshold: **{census.get('bag_empty_over_threshold_total', 0)}**.",
        "",
        "| trace | search_seat | eligible | bag_empty_over_threshold |",
        "| --- | ---: | ---: | ---: |",
    ]
    for row in census.get("by_trace") or []:
        lines.append(
            f"| `{row['trace']}` | {row['search_seat_decisions']} | "
            f"{row['eligible']} | {row['bag_empty_over_threshold']} |"
        )
    if aggregate.get("failure"):
        lines.extend(
            [
                "",
                "## Status",
                "",
                f"- **FAIL closed:** `{aggregate['failure']}`",
            ]
        )
    elif int(census.get("eligible_total") or 0) == 0:
        lines.extend(
            [
                "",
                "## Solves",
                "",
                "No eligible positions. Count-only audit. Missing evidence: no "
                "search-seat predecision public state in these 20 control traces "
                f"has empty bag and combined public rack tiles <= {THRESHOLD}. "
                "No SearchAgent exact solve was run.",
            ]
        )
    else:
        completed = [row for row in solves if row.get("status") == "ok"]
        walls = [float(row["wall_ms"]) for row in completed]
        exact_s = [float(row["exact_seconds"]) for row in completed]
        nodes = [int(row["exact_nodes"]) for row in completed]
        fallbacks = sum(1 for row in completed if row["exact_endgame_fallback"])
        verified = sum(1 for row in completed if row["exact_solve_verified"])
        lines.extend(
            [
                "",
                "## Solves",
                "",
                f"- Selected (cap {MAX_SOLVES}, round-robin across traces): **{len(solves)}**.",
                f"- Recorded ok: **{len(completed)}**.",
                f"- Verified exact completes (`exact_solves==1` and not fallback): **{verified}**.",
                f"- `exact_endgame_fallback` true: **{fallbacks}**.",
                f"- Diagnostic RNG seed: **{DIAGNOSTIC_SEED}**.",
                "",
                "### wall_ms",
                "",
                f"- min/median/mean/max: "
                f"{_timing_summary(walls)['min']}/"
                f"{_timing_summary(walls)['median']}/"
                f"{_timing_summary(walls)['mean']}/"
                f"{_timing_summary(walls)['max']}",
                "",
                "### last_stats.exact_seconds",
                "",
                f"- min/median/mean/max: "
                f"{_timing_summary(exact_s)['min']}/"
                f"{_timing_summary(exact_s)['median']}/"
                f"{_timing_summary(exact_s)['mean']}/"
                f"{_timing_summary(exact_s)['max']}",
                "",
                "### last_stats.exact_nodes",
                "",
                f"- min/median/mean/max: "
                f"{_timing_summary([float(n) for n in nodes])['min']}/"
                f"{_timing_summary([float(n) for n in nodes])['median']}/"
                f"{_timing_summary([float(n) for n in nodes])['mean']}/"
                f"{_timing_summary([float(n) for n in nodes])['max']}",
                "",
                "| trace | turn | own | opp | combined | wall_ms | exact_seconds | exact_nodes | exact_solves | fallback | verified | warmup |",
                "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | --- | --- |",
            ]
        )
        for row in solves:
            lines.append(
                f"| `{row['trace']}` | {row['turn_index']} | "
                f"{row['own_rack_size']} | {row['opponent_rack_size_before']} | "
                f"{row['combined_rack_tiles']} | {row.get('wall_ms')} | "
                f"{row.get('exact_seconds')} | {row.get('exact_nodes')} | "
                f"{row.get('exact_solves')} | {row.get('exact_endgame_fallback')} | "
                f"{row.get('exact_solve_verified')} | {row.get('includes_trie_warmup_cost')} |"
            )
    lines.extend(
        [
            "",
            "## Limitations",
            "",
            "Local public-state reconstruction and optional exact SearchAgent "
            "replays. Not a game, not paired court, not Macondo, not a keep/revert "
            "or promotion result. Do not infer strength, move quality, or production "
            "thinking-time. Diagnostic seed 0 is not an official benchmark seed. "
            "`scores_before` is passed into PublicView because `_view` requires it; "
            "scores, winners, spreads, and post-move fields were not analyzed or written.",
            "",
        ]
    )
    OUT_MD.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    aggregate: dict = {
        "status": "FAIL",
        "diagnostic_rng_seed": DIAGNOSTIC_SEED,
        "threshold": THRESHOLD,
        "schema_mapping": {
            "opponent_rack_size_before": "rack_sizes_before[1-player] == public_view_before.opponent_rack_size",
            "own_rack_size": "len(acting_rack_before) == rack_sizes_before[player] == len(public_view_before.rack)",
            "top_level_opponent_rack_size_before": False,
        },
        "census": {},
        "solves": [],
        "failure": None,
    }
    OUT_JSONL.write_text("", encoding="utf-8")

    try:
        if os.environ.get("SCRABBLE_ENGINE") != "rust":
            raise RuntimeError("Set SCRABBLE_ENGINE=rust before running the profile")

        experiment = PACKAGE.parent / "ai-vault-scrabble/AI_Vault/experiments/M-951"
        paths = sorted(experiment.glob("data/*/independent_sampling/turns.jsonl"))
        if len(paths) != 20:
            raise ValueError(f"Expected 20 completed control traces, got {len(paths)}")

        by_trace: dict[str, list[dict]] = {}
        census_rows = []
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
            eligible_here = []
            search_here = 0
            over_here = 0
            for raw in turns:
                if raw.get("player") != raw.get("search_seat") or raw.get("agent_id") != "search":
                    continue
                row = _public_row(raw)
                if not _is_search_seat(row):
                    raise RuntimeError("search-seat filter/public-row mismatch")
                search_here += 1
                sizes = _sizes(row)
                if sizes["bag_count_before"] == 0 and sizes["combined_rack_tiles"] > THRESHOLD:
                    over_here += 1
                if _eligible(sizes):
                    eligible_here.append(
                        {
                            "trace": trace,
                            "turn_index": int(row["turn_index"]),
                            "own_rack_size": sizes["own_rack_size"],
                            "opponent_rack_size_before": sizes["opponent_rack_size_before"],
                            "combined_rack_tiles": sizes["combined_rack_tiles"],
                            "bag_count_before": sizes["bag_count_before"],
                            "_row": row,
                        }
                    )
            eligible_here.sort(key=lambda item: item["turn_index"])
            by_trace[trace] = eligible_here
            search_total += search_here
            eligible_total += len(eligible_here)
            over_total += over_here
            census_row = {
                "trace": trace,
                "search_seat_decisions": search_here,
                "eligible": len(eligible_here),
                "bag_empty_over_threshold": over_here,
            }
            census_rows.append(census_row)
            _persist(
                OUT_JSONL,
                {"record_type": "census_trace", **census_row},
            )

        census = {
            "n_traces": len(paths),
            "search_seat_decisions": search_total,
            "eligible_total": eligible_total,
            "bag_empty_over_threshold_total": over_total,
            "by_trace": census_rows,
        }
        aggregate["census"] = census
        _persist(OUT_JSONL, {"record_type": "census_total", **census})

        if eligible_total == 0:
            aggregate["status"] = "COUNT_ONLY"
            aggregate["missing_evidence"] = (
                "No search-seat predecision public state with bag_count_before==0 "
                f"and combined public rack tiles <= {THRESHOLD}."
            )
            OUT_JSON.write_text(json.dumps(aggregate, indent=2) + "\n", encoding="utf-8")
            _write_md(aggregate)
            return 0

        selected = _select_across_traces(by_trace, MAX_SOLVES)
        lexicon = get_cached_lexicon(PACKAGE / "lexicons/nwl23.txt")
        agent = _agent()
        first_view = _view(selected[0]["_row"], lexicon)
        if not public_view_exact_eligible(first_view, THRESHOLD):
            raise RuntimeError("selected view failed public_view_exact_eligible")
        agent.rng.seed(DIAGNOSTIC_SEED)
        agent.choose(first_view)

        solves = []
        for index, item in enumerate(selected):
            row = item["_row"]
            view = _view(row, lexicon)
            if not public_view_exact_eligible(view, THRESHOLD):
                raise RuntimeError(
                    f"selected {item['trace']} turn {item['turn_index']} failed exact eligibility"
                )
            agent.rng.seed(DIAGNOSTIC_SEED)
            started = time.perf_counter()
            agent.choose(view)
            wall_ms = (time.perf_counter() - started) * 1000.0
            stats = agent.last_stats
            if stats is None:
                raise RuntimeError(f"no last_stats on {item['trace']} turn {item['turn_index']}")
            fallback = bool(stats.exact_endgame_fallback)
            exact_solves = int(stats.exact_solves)
            if fallback == (exact_solves == 1):
                raise RuntimeError("exact completion/fallback flags conflict")
            verified = exact_solves == 1 and not fallback
            if not verified:
                raise RuntimeError(
                    f"exact solve did not complete on {item['trace']} turn {item['turn_index']}: "
                    f"exact_solves={exact_solves} fallback={fallback}"
                )
            solve = {
                "record_type": "solve",
                "status": "ok",
                "trace": item["trace"],
                "turn_index": item["turn_index"],
                "own_rack_size": item["own_rack_size"],
                "opponent_rack_size_before": item["opponent_rack_size_before"],
                "combined_rack_tiles": item["combined_rack_tiles"],
                "bag_count_before": item["bag_count_before"],
                "diagnostic_rng_seed": DIAGNOSTIC_SEED,
                "wall_ms": wall_ms,
                "exact_seconds": float(stats.exact_seconds),
                "exact_nodes": int(stats.exact_nodes),
                "exact_solves": exact_solves,
                "exact_endgame_fallback": fallback,
                "exact_solve_verified": True,
                "includes_trie_warmup_cost": False,
                "sample_index": index,
            }
            solves.append(solve)
            _persist(OUT_JSONL, solve)

        aggregate["solves"] = [
            {key: value for key, value in row.items() if key != "_row"}
            for row in solves
        ]
        aggregate["status"] = "OK"
        OUT_JSON.write_text(
            json.dumps(
                {
                    **aggregate,
                    "solves": aggregate["solves"],
                },
                indent=2,
            )
            + "\n",
            encoding="utf-8",
        )
        _write_md(aggregate)
        return 0
    except Exception as exc:
        failure = f"{type(exc).__name__}: {exc}"
        aggregate["failure"] = failure
        aggregate["status"] = "FAIL"
        _persist(
            OUT_JSONL,
            {
                "record_type": "FAIL",
                "error": failure,
                "traceback": traceback.format_exc(),
            },
        )
        OUT_JSON.write_text(json.dumps(aggregate, indent=2) + "\n", encoding="utf-8")
        _write_md(aggregate)
        print(failure, file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
