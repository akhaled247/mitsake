"""Frozen M951 TSC (RDTSCP) diagnostic replay.

Isolated release maxscore-profile wheel under %TEMP%. Does not install into
mitsake/.venv or modify engine/TASK/RESEARCH_LOG. Writes JSON/report/harness
under session_checkpoints only. No games, Macondo, pytest, or official seeds.
"""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
import zipfile
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

REPO = Path(r"C:\GitHub\scrabble")
MITSAKE = REPO / "mitsake"
VENV_PYTHON = MITSAKE / ".venv" / "Scripts" / "python.exe"
VENV_PYD = (
    MITSAKE
    / ".venv"
    / "Lib"
    / "site-packages"
    / "scrabble_native"
    / "scrabble_native.cp313-win_amd64.pyd"
)
M951_TRACES = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments" / "M-951"
CHECKPOINTS = REPO / "ai-vault-scrabble" / "AI_Vault" / "session_checkpoints"
HARNESS_PATH = CHECKPOINTS / "2026-12-07-m951-tsc-replay.py"
OUT_JSON = CHECKPOINTS / "2026-12-07-m951-tsc-replay.json"
OUT_MD = CHECKPOINTS / "2026-12-07-m951-tsc-replay.md"

POSITION_COUNT = 20
WARMUP_ORDINARY = 1
PROFILED_PER_POSITION = 80
SAMPLE_PERIOD = 32
BOOTSTRAP_SEED = 20261207
BOOTSTRAP_REPLICATES = 5000
BOOTSTRAP_POS_SEED = 20261208
DIAGNOSTIC_RNG_SEED = 0

CALL_KEYS = (
    "walk_split_sample_phase",
    "walk_split_timing_enabled",
    "walk_split_clock",
    "walk_split_unit",
    "walk_split_tsc_available",
    "walk_split_tsc_unavailable_reason",
    "walk_split_timer_pair_overhead_ns",
    "walk_split_sample_period",
    "count",
    "occupied_child_lookup_ops",
    "occupied_child_lookup_sampled_ops",
    "occupied_child_lookup_sampled_ns",
    "occupied_child_lookup_sampled_ticks",
    "occupied_child_lookup_scaled_ticks",
    "empty_cell_process_ops",
    "empty_cell_process_sampled_ops",
    "empty_cell_process_sampled_ns",
    "empty_cell_process_sampled_segments",
    "empty_cell_process_sampled_ticks",
    "empty_cell_process_scaled_ticks",
    "placed_stack_sampled_ops",
    "terminal_record_prologue_ops",
    "terminal_record_prologue_sampled_ops",
    "terminal_record_prologue_sampled_ns",
    "terminal_record_prologue_sampled_ticks",
    "terminal_callback_scaled_ticks",
    "walk_elapsed_ns",
    "remaining_traversal_ns",
    "walk_elapsed_ticks",
    "walk_split_scaled_sum_ticks",
    "traversal_control_residual_ticks",
    "split_overshoot_ticks",
    "split_trustworthy_ticks",
    "split_overshoot_ns",
    "split_trustworthy",
    "tsc_migration_rejected_intervals",
    "walk_node_visits",
    "dedup_key_construct_lookup_insert_ns",
    "placement_scored_play_ns",
    "occupied_child_lookup_scaled_ns",
    "empty_cell_process_scaled_ns",
    "terminal_callback_scaled_ns",
)


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def python_home() -> str:
    env = os.environ.copy()
    env.pop("PYTHONPATH", None)
    env["PYO3_PYTHON"] = str(VENV_PYTHON)
    out = subprocess.check_output(
        [str(VENV_PYTHON), "-c", "import sys; print(sys.base_prefix)"],
        env=env,
        text=True,
    )
    return out.strip()


def clean_env(cargo_target: Path) -> dict[str, str]:
    env = os.environ.copy()
    env.pop("PYTHONPATH", None)
    env["PYO3_PYTHON"] = str(VENV_PYTHON)
    env["PYTHONHOME"] = python_home()
    env["CARGO_TARGET_DIR"] = str(cargo_target)
    env["SCRABBLE_ENGINE"] = "rust"
    return env


def build_isolated(work: Path, venv_sha_before: str) -> dict:
    wheel_dir = work / "wheels"
    isolated_site = work / "isolated_site"
    cargo_target = work / "cargo_target"
    wheel_dir.mkdir(parents=True, exist_ok=True)
    cargo_target.mkdir(parents=True, exist_ok=True)
    env = clean_env(cargo_target)
    cmd = [
        str(VENV_PYTHON),
        "-m",
        "maturin",
        "build",
        "--release",
        "--features",
        "maxscore-profile",
        "--out",
        str(wheel_dir),
    ]
    proc = subprocess.run(
        cmd,
        cwd=str(MITSAKE),
        env=env,
        text=True,
        capture_output=True,
    )
    log = work / "maturin_build.log"
    log.write_text(
        "cmd="
        + " ".join(cmd)
        + "\n"
        + f"PYO3_PYTHON={env.get('PYO3_PYTHON')}\n"
        + f"PYTHONHOME={env.get('PYTHONHOME')}\n"
        + f"PYTHONPATH={env.get('PYTHONPATH')!r}\n"
        + f"CARGO_TARGET_DIR={env.get('CARGO_TARGET_DIR')}\n"
        + "--- stdout ---\n"
        + (proc.stdout or "")
        + "\n--- stderr ---\n"
        + (proc.stderr or ""),
        encoding="utf-8",
    )
    if proc.returncode != 0:
        raise RuntimeError(f"maturin build failed rc={proc.returncode}; see {log}")
    wheels = sorted(wheel_dir.glob("*.whl"))
    if not wheels:
        raise RuntimeError("no wheel produced")
    wheel = wheels[-1]
    if isolated_site.exists():
        shutil.rmtree(isolated_site)
    isolated_site.mkdir(parents=True)
    with zipfile.ZipFile(wheel) as zf:
        zf.extractall(isolated_site)
    init_py = isolated_site / "scrabble_native" / "__init__.py"
    pyds = list((isolated_site / "scrabble_native").glob("*.pyd"))
    if not pyds:
        raise RuntimeError("isolated wheel has no .pyd")
    isolated_pyd = pyds[0]
    venv_sha_after_build = sha256_file(VENV_PYD)
    return {
        "work": str(work),
        "wheel": str(wheel),
        "wheel_sha256": sha256_file(wheel),
        "isolated_site": str(isolated_site),
        "isolated_init": str(init_py),
        "isolated_pyd": str(isolated_pyd),
        "isolated_pyd_sha256": sha256_file(isolated_pyd),
        "venv_sha_before": venv_sha_before,
        "venv_sha_after_build": venv_sha_after_build,
        "venv_unchanged_after_build": venv_sha_after_build == venv_sha_before,
        "pythonhome": env["PYTHONHOME"],
        "pyo3_python": env["PYO3_PYTHON"],
        "pythonpath_in_build_env": env.get("PYTHONPATH"),
        "cargo_target_dir": str(cargo_target),
        "maturin_log": str(log),
    }


def load_isolated_native(isolated_site: Path):
    os.environ.pop("PYTHONPATH", None)
    os.environ["PYO3_PYTHON"] = str(VENV_PYTHON)
    os.environ["PYTHONHOME"] = python_home()
    os.environ["SCRABBLE_ENGINE"] = "rust"
    sys.path.insert(0, str(isolated_site))
    sys.path.insert(1, str(MITSAKE))
    import scrabble_native

    native_file = Path(scrabble_native.__file__).resolve()
    if isolated_site.resolve() not in native_file.parents:
        raise RuntimeError(f"loaded native from {native_file}, expected under {isolated_site}")
    if not hasattr(scrabble_native, "best_play_profiled"):
        raise RuntimeError("best_play_profiled missing")
    if not hasattr(scrabble_native, "max_play_score_profiled"):
        raise RuntimeError("max_play_score_profiled missing; isolated feature build not loaded")
    return scrabble_native


def load_packed_positions():
    from scrabble_engine.lexicon import get_cached_lexicon
    from scrabble_engine.native_bridge import (
        _ensure_trie,
        _rack_counts,
        pack_board_cells,
        pack_cross_masks,
    )
    from scripts.m312_posterior_phase_audit import _view

    paths = sorted(M951_TRACES.glob("data/*/independent_sampling/turns.jsonl"))
    if len(paths) != POSITION_COUNT:
        raise ValueError(f"expected {POSITION_COUNT} traces, got {len(paths)}")
    lexicon = get_cached_lexicon(MITSAKE / "lexicons" / "nwl23.txt")
    _ensure_trie(lexicon)
    packed = []
    meta = []
    for path in paths:
        turns = [
            json.loads(line)
            for line in path.read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]
        eligible = [
            raw
            for raw in turns
            if raw["player"] == raw["search_seat"]
            and raw["turn_index"] > 0
            and raw["bag_count_before"] >= 7
        ]
        if not eligible:
            raise RuntimeError(f"no eligible mid-bag public turn in {path}")
        row = eligible[len(eligible) // 2]
        row = dict(row)
        row["consecutive_zeros_before"] = row["public_view_before"]["consecutive_zeros"]
        view = _view(row, lexicon)
        packed.append(
            (
                pack_board_cells(view.board),
                list(_rack_counts(view.rack)),
                pack_cross_masks(view.board, lexicon),
            )
        )
        meta.append(
            {
                "trace_path": str(path),
                "trace_seed": int(path.parts[-3]),
                "eligible_midbag_count": len(eligible),
                "selected_index": len(eligible) // 2,
                "turn_index": int(row["turn_index"]),
                "bag_count_before": int(row["bag_count_before"]),
                "search_seat": row["search_seat"],
            }
        )
    return packed, meta


def play_key(best) -> object:
    if best is None:
        return None
    t = tuple(best)
    return (t[0], t[1], t[2], t[3], t[4], tuple(tuple(x) for x in t[5]), t[6])


def percentile_ci(samples: list[float], lo=2.5, hi=97.5) -> tuple[float, float]:
    if not samples:
        return float("nan"), float("nan")
    xs = sorted(samples)
    n = len(xs)

    def at(p: float) -> float:
        if n == 1:
            return xs[0]
        idx = (p / 100.0) * (n - 1)
        lo_i = int(idx)
        hi_i = min(lo_i + 1, n - 1)
        w = idx - lo_i
        return xs[lo_i] * (1.0 - w) + xs[hi_i] * w

    return at(lo), at(hi)


class Lcg:
    def __init__(self, seed: int):
        self.state = seed & 0xFFFFFFFFFFFFFFFF

    def next_u64(self) -> int:
        self.state = (self.state * 6364136223846793005 + 1) & 0xFFFFFFFFFFFFFFFF
        return self.state

    def randint(self, n: int) -> int:
        return self.next_u64() % n


def pooled_ticks(sampled_ticks: int, sampled_ops: int, total_ops: int) -> float:
    if sampled_ops == 0:
        return 0.0
    return (sampled_ticks / sampled_ops) * total_ops


def exclusive_scaled(call: dict) -> int:
    return (
        int(call["occupied_child_lookup_scaled_ticks"])
        + int(call["empty_cell_process_scaled_ticks"])
        + int(call["terminal_callback_scaled_ticks"])
    )


def write_md(summary: dict) -> None:
    integ = summary["integrity"]
    tsc = summary["tsc"]
    cats = summary["categories"]
    uncert = summary["uncertainty"]
    lines = [
        "---",
        "title: M951 frozen TSC (RDTSCP) diagnostic replay",
        "audience: agent",
        "agent_load: default",
        "date: 2026-12-07",
        "---",
        "",
        "# M951 frozen TSC diagnostic replay",
        "",
        "## Decision",
        "",
        f"**{integ['attribution_verdict']}.** Protocol `{integ['protocol_status']}`; "
        f"tick-split `{integ['split_status']}`. "
        f"{integ['reason']}",
        "",
        "## Protocol",
        "",
        "- Frozen 20 M951 `independent_sampling` mid-bag public turns, seeds `20298091`–`20298110`, same loader as `2026-12-07-m951-perfview-etw-smoke.py`.",
        "- Position-major: 1 ordinary `best_play` warmup then 80 `best_play_profiled(split_clock='tsc', split_timers=true)` per position (**1,600** profiled calls).",
        "- Isolated release `maxscore-profile` wheel under `%TEMP%`; venv `.pyd` not installed.",
        f"- Isolated `__file__`: `{summary['build']['isolated_init']}`",
        f"- Isolated `.pyd` SHA-256: `{summary['build']['isolated_pyd_sha256']}`",
        f"- Venv `.pyd` before/after: `{summary['venv_pyd_sha256_before']}` / `{summary['venv_pyd_sha256_after']}` unchanged **{summary['venv_pyd_unchanged']}**",
        "",
        "## Parity / phases / ops",
        "",
        f"- Best parity: **{summary['aggregate_best_parity_ok']}/1600**; count parity: **{summary['aggregate_count_parity_ok']}/1600**; warmup match: **{summary['aggregate_warmup_match_ok']}/1600**",
        f"- Action-count sum: **{summary['action_count_sum']:,}**",
        f"- Positions covering all 32 phases: **{summary['position_phase_coverage']['positions_covering_all_32']}/20**; all-32 at least twice: **{summary['position_phase_coverage']['positions_all_32_at_least_twice']}/20**",
        f"- Cohort phases 0–31 covered: **{summary['phase_rotation']['covers_0_31']}**; deviations from global call index mod 32: **{summary['phase_rotation']['deviations_from_call_index_mod_32']}**",
        f"- Op-count stable positions: **{summary['ops_stable_positions']}/20**",
        f"- Recorded loop: **{summary['recorded_loop_s']:.6f} s**",
        "",
        "## RDTSCP / migration",
        "",
        f"- `walk_split_clock` unique: `{tsc['clocks']}`",
        f"- `walk_split_unit` unique: `{tsc['units']}`",
        f"- `walk_split_tsc_available` all True: **{tsc['available_all']}** (`{tsc['available_true']}/1600`)",
        f"- Unavailable reasons nonempty: **{tsc['unavailable_reason_nonempty']}**",
        f"- Instant-pair overhead all zero: **{tsc['timer_pair_overhead_all_zero']}**",
        f"- Instant sampled-ns all zero: **{tsc['sampled_ns_all_zero']}**",
        f"- Dedup/score Instant buckets all zero: **{tsc['dedup_score_ns_all_zero']}**",
        f"- TSC_AUX migration rejects total: **{tsc['migration_rejects_sum']:,}**; calls with rejects: **{tsc['calls_with_migration_rejects']}/1600**",
        f"- `walk_elapsed_ticks` zero calls: **{tsc['walk_ticks_zero_calls']}/1600**",
        "",
        "## Scaled category ticks vs walk ticks",
        "",
        f"- Parent `walk_elapsed_ticks` sum: **{summary['walk_elapsed_ticks_sum']:,}**",
        f"- Sum of per-call exclusive scaled ticks: **{summary['exclusive_scaled_ticks_sum']:,}** (ratio **{summary['exclusive_over_walk_ratio']:.9f}**)",
        f"- Engine `walk_split_scaled_sum_ticks` sum: **{summary['engine_scaled_sum_ticks_sum']:,}**",
        f"- Residual ticks sum: **{summary['residual_ticks_sum']:,}**; overshoot ticks sum: **{summary['overshoot_ticks_sum']:,}**",
        f"- `split_trustworthy_ticks`: **{summary['split_trustworthy_ticks_ok']}/1600**; overshoot calls: **{summary['overshoot_tick_calls']}/1600**",
        "",
        "| Category | Total ops | Sampled ops | Sampled ticks | Engine scaled sum | Pooled estimate |",
        "| --- | ---: | ---: | ---: | ---: | ---: |",
    ]
    for name, row in cats.items():
        lines.append(
            f"| {name} | {row['total_ops']:,} | {row['sampled_ops']:,} | "
            f"{row['sampled_ticks']:,} | {row['engine_scaled_sum']:,} | {row['pooled_estimate']:.3f} |"
        )
    lines.extend(
        [
            "",
            f"Pooled exclusive estimate (occupied+empty+terminal): **{summary['pooled_exclusive_estimate']:.3f}**; "
            f"ratio to walk ticks **{summary['pooled_over_walk_ratio']:.9f}**.",
            "",
            "## Uncertainty",
            "",
            f"- Primary: position-and-phase stratified nonparametric bootstrap, {uncert['n_boot']} replicates, seed **{uncert['seed']}**.",
            f"- Exclusive/walk ratio point: **{uncert['ratio_point']:.9f}**; 95% CI **[{uncert['ratio_ci'][0]:.9f}, {uncert['ratio_ci'][1]:.9f}]**",
            f"- Residual fraction point: **{uncert['residual_frac_point']:.9f}**; 95% CI **[{uncert['residual_frac_ci'][0]:.9f}, {uncert['residual_frac_ci'][1]:.9f}]**",
            f"- Secondary position-block bootstrap seed **{uncert['position_block_seed']}**: ratio 95% CI **[{uncert['position_block_ratio_ci'][0]:.9f}, {uncert['position_block_ratio_ci'][1]:.9f}]** (between-position heterogeneity).",
            "",
            "## Per position",
            "",
            "| pos | seed | exclusive/walk | overshoot calls | trustworthy | all32×2 | ops_stable | parity | rejects |",
            "| ---:| ---:| ---:| ---:| ---:| ---:| ---:| ---:| ---:|",
        ]
    )
    for row in summary["per_position"]:
        lines.append(
            f"| {row['position_index']} | {row['trace_seed']} | {row['exclusive_over_walk']:.6f} | "
            f"{row['overshoot_calls']}/{row['n_calls']} | {row['trustworthy_ok']}/{row['n_calls']} | "
            f"{row['all_32_at_least_twice']} | {row['ops_stable']} | {row['best_parity_ok']}/{row['n_calls']} | "
            f"{row['migration_rejects']} |"
        )
    lines.extend(
        [
            "",
            "## Scope",
            "",
            "- Diagnostic only. No game, Macondo, benchmark, official seed, Moves/Sec, Win Rate, or default change.",
            f"- Raw JSON: `{OUT_JSON.name}`. Harness: `{HARNESS_PATH.name}`.",
            "",
        ]
    )
    OUT_MD.write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    work = Path(os.environ["TEMP"]) / f"m951_tsc_replay_{stamp}"
    work.mkdir(parents=True, exist_ok=True)
    venv_sha_before = sha256_file(VENV_PYD)
    build = build_isolated(work, venv_sha_before)
    native = load_isolated_native(Path(build["isolated_site"]))
    packed, meta = load_packed_positions()
    os.chdir(MITSAKE)

    calls: list[dict] = []
    per_pos_ops: list[dict] = []
    t0 = time.perf_counter()
    global_i = 0
    for pos_i, item in enumerate(packed):
        board, rack, masks = item
        warmup = native.best_play(board, rack, masks)
        warmup_key = play_key(warmup)
        warmup_count = 0 if warmup is None else int(warmup[-1])
        ops_seen = []
        pos_calls = []
        for local_i in range(PROFILED_PER_POSITION):
            profile = native.best_play_profiled(
                board, rack, masks, split_timers=True, split_clock="tsc"
            )
            rec = {k: profile[k] for k in CALL_KEYS if k in profile}
            rec["position_index"] = pos_i
            rec["call_index_in_position"] = local_i
            rec["global_profiled_call_index"] = global_i
            rec["trace_seed"] = meta[pos_i]["trace_seed"]
            best_key = play_key(profile.get("best"))
            rec["best_parity_ok"] = best_key == warmup_key
            rec["count_parity_ok"] = int(profile["count"]) == warmup_count
            rec["warmup_match_ok"] = rec["best_parity_ok"] and rec["count_parity_ok"]
            rec["exclusive_scaled_ticks"] = exclusive_scaled(rec)
            rec["phase_matches_global_mod"] = int(rec["walk_split_sample_phase"]) == (
                global_i % SAMPLE_PERIOD
            )
            ops_seen.append(
                (
                    int(rec["occupied_child_lookup_ops"]),
                    int(rec["empty_cell_process_ops"]),
                    int(rec["terminal_record_prologue_ops"]),
                )
            )
            pos_calls.append(rec)
            calls.append(rec)
            global_i += 1
        per_pos_ops.append(
            {
                "position_index": pos_i,
                "ops_stable": len(set(ops_seen)) == 1,
                "ops_unique": len(set(ops_seen)),
                "n_calls": len(pos_calls),
            }
        )
    recorded_loop_s = time.perf_counter() - t0
    venv_sha_after = sha256_file(VENV_PYD)

    phase_counts = Counter(int(c["walk_split_sample_phase"]) for c in calls)
    unique_phases = sorted(phase_counts)
    missing = [p for p in range(SAMPLE_PERIOD) if p not in phase_counts]
    extra = [p for p in unique_phases if p < 0 or p >= SAMPLE_PERIOD]
    pos_phase = []
    for pos_i in range(POSITION_COUNT):
        pc = Counter(
            int(c["walk_split_sample_phase"])
            for c in calls
            if c["position_index"] == pos_i
        )
        pos_phase.append(
            {
                "position_index": pos_i,
                "trace_seed": meta[pos_i]["trace_seed"],
                "unique_phases": sorted(pc),
                "covers_all_32": len(pc) == SAMPLE_PERIOD,
                "all_32_at_least_twice": all(pc.get(p, 0) >= 2 for p in range(SAMPLE_PERIOD)),
                "phase_counts": {str(k): int(v) for k, v in sorted(pc.items())},
            }
        )

    clocks = sorted({c["walk_split_clock"] for c in calls})
    units = sorted({c["walk_split_unit"] for c in calls})
    available_true = sum(1 for c in calls if c["walk_split_tsc_available"])
    reasons = [c["walk_split_tsc_unavailable_reason"] for c in calls]
    migration_sum = sum(int(c["tsc_migration_rejected_intervals"]) for c in calls)
    calls_with_rejects = sum(
        1 for c in calls if int(c["tsc_migration_rejected_intervals"]) > 0
    )

    walk_sum = sum(int(c["walk_elapsed_ticks"]) for c in calls)
    exclusive_sum = sum(int(c["exclusive_scaled_ticks"]) for c in calls)
    engine_scaled_sum = sum(int(c["walk_split_scaled_sum_ticks"]) for c in calls)
    residual_sum = sum(int(c["traversal_control_residual_ticks"]) for c in calls)
    overshoot_sum = sum(int(c["split_overshoot_ticks"]) for c in calls)
    trustworthy_ok = sum(1 for c in calls if c["split_trustworthy_ticks"])
    overshoot_calls = sum(1 for c in calls if int(c["split_overshoot_ticks"]) > 0)

    def cat(prefix_ops, sampled_ops_key, sampled_ticks_key, scaled_key):
        total_ops = sum(int(c[prefix_ops]) for c in calls)
        sampled_ops = sum(int(c[sampled_ops_key]) for c in calls)
        sampled_ticks = sum(int(c[sampled_ticks_key]) for c in calls)
        engine_scaled = sum(int(c[scaled_key]) for c in calls)
        return {
            "total_ops": total_ops,
            "sampled_ops": sampled_ops,
            "sampled_ticks": sampled_ticks,
            "engine_scaled_sum": engine_scaled,
            "pooled_estimate": pooled_ticks(sampled_ticks, sampled_ops, total_ops),
        }

    categories = {
        "occupied_child_lookup": cat(
            "occupied_child_lookup_ops",
            "occupied_child_lookup_sampled_ops",
            "occupied_child_lookup_sampled_ticks",
            "occupied_child_lookup_scaled_ticks",
        ),
        "empty_cell_process": cat(
            "empty_cell_process_ops",
            "empty_cell_process_sampled_ops",
            "empty_cell_process_sampled_ticks",
            "empty_cell_process_scaled_ticks",
        ),
        "terminal_record_prologue": cat(
            "terminal_record_prologue_ops",
            "terminal_record_prologue_sampled_ops",
            "terminal_record_prologue_sampled_ticks",
            "terminal_callback_scaled_ticks",
        ),
    }
    pooled_exclusive = sum(row["pooled_estimate"] for row in categories.values())

    per_position = []
    for pos_i in range(POSITION_COUNT):
        subset = [c for c in calls if c["position_index"] == pos_i]
        w = sum(int(c["walk_elapsed_ticks"]) for c in subset)
        e = sum(int(c["exclusive_scaled_ticks"]) for c in subset)
        per_position.append(
            {
                "position_index": pos_i,
                "trace_seed": meta[pos_i]["trace_seed"],
                "n_calls": len(subset),
                "walk_elapsed_ticks_sum": w,
                "exclusive_scaled_ticks_sum": e,
                "exclusive_over_walk": (e / w) if w else float("nan"),
                "overshoot_calls": sum(1 for c in subset if int(c["split_overshoot_ticks"]) > 0),
                "trustworthy_ok": sum(1 for c in subset if c["split_trustworthy_ticks"]),
                "all_32_at_least_twice": pos_phase[pos_i]["all_32_at_least_twice"],
                "ops_stable": per_pos_ops[pos_i]["ops_stable"],
                "best_parity_ok": sum(1 for c in subset if c["best_parity_ok"]),
                "count_parity_ok": sum(1 for c in subset if c["count_parity_ok"]),
                "migration_rejects": sum(
                    int(c["tsc_migration_rejected_intervals"]) for c in subset
                ),
            }
        )

    cells: dict[tuple[int, int], list[int]] = defaultdict(list)
    for idx, c in enumerate(calls):
        cells[(int(c["position_index"]), int(c["walk_split_sample_phase"]))].append(idx)

    def stats_for(indices: list[int]) -> tuple[float, float, float]:
        w = sum(int(calls[i]["walk_elapsed_ticks"]) for i in indices)
        e = sum(int(calls[i]["exclusive_scaled_ticks"]) for i in indices)
        ratio = (e / w) if w else float("nan")
        residual_frac = ((w - e) / w) if w else float("nan")
        return w, ratio, residual_frac

    lcg = Lcg(BOOTSTRAP_SEED)
    ratio_reps = []
    resid_reps = []
    cell_items = list(cells.items())
    for _ in range(BOOTSTRAP_REPLICATES):
        drawn: list[int] = []
        for _, idxs in cell_items:
            n = len(idxs)
            for _k in range(n):
                drawn.append(idxs[lcg.randint(n)])
        _w, ratio, resid = stats_for(drawn)
        ratio_reps.append(ratio)
        resid_reps.append(resid)
    ratio_ci = percentile_ci(ratio_reps)
    resid_ci = percentile_ci(resid_reps)

    lcg2 = Lcg(BOOTSTRAP_POS_SEED)
    pos_indices = list(range(POSITION_COUNT))
    pos_calls_idx = {
        p: [i for i, c in enumerate(calls) if c["position_index"] == p]
        for p in pos_indices
    }
    pos_ratio_reps = []
    for _ in range(BOOTSTRAP_REPLICATES):
        drawn = []
        for _k in range(POSITION_COUNT):
            p = pos_indices[lcg2.randint(POSITION_COUNT)]
            drawn.extend(pos_calls_idx[p])
        _w, ratio, _resid = stats_for(drawn)
        pos_ratio_reps.append(ratio)
    pos_ratio_ci = percentile_ci(pos_ratio_reps)

    best_ok = sum(1 for c in calls if c["best_parity_ok"])
    count_ok = sum(1 for c in calls if c["count_parity_ok"])
    warmup_ok = sum(1 for c in calls if c["warmup_match_ok"])
    ops_stable_n = sum(1 for r in per_pos_ops if r["ops_stable"])
    covers_twice = sum(1 for r in pos_phase if r["all_32_at_least_twice"])
    covers_all = sum(1 for r in pos_phase if r["covers_all_32"])
    venv_unchanged = venv_sha_before == venv_sha_after == build["venv_sha_after_build"]
    tsc_ok = (
        clocks == ["tsc"]
        and units == ["tsc_ticks"]
        and available_true == 1600
        and all(not r for r in reasons)
    )
    protocol_ok = (
        best_ok == 1600
        and count_ok == 1600
        and warmup_ok == 1600
        and covers_twice == 20
        and ops_stable_n == 20
        and venv_unchanged
        and tsc_ok
        and all(c["phase_matches_global_mod"] for c in calls)
    )
    split_ok = trustworthy_ok == 1600 and overshoot_calls == 0 and overshoot_sum == 0
    if protocol_ok and split_ok:
        verdict = "ATTRIBUTION_GO_PROTOCOL_PASS"
    elif protocol_ok:
        verdict = "ATTRIBUTION_NO_GO_PROTOCOL_PASS"
    else:
        verdict = "PROTOCOL_FAIL"
    reason = (
        f"best_parity={best_ok}/1600; count_parity={count_ok}/1600; "
        f"warmup_match={warmup_ok}/1600; phases_twice={covers_twice}/20; "
        f"ops_stable={ops_stable_n}/20; split_trustworthy_ticks={trustworthy_ok}/1600; "
        f"overshoot_calls={overshoot_calls}/1600; venv_unchanged={venv_unchanged}; "
        f"clock={clocks}; unit={units}; tsc_available={available_true}/1600; "
        f"migration_rejects={migration_sum}; exclusive/walk={exclusive_sum / walk_sum if walk_sum else float('nan')}"
    )

    summary = {
        "status": "ok",
        "diagnostic_rng_seed": DIAGNOSTIC_RNG_SEED,
        "started_utc": datetime.now(timezone.utc).isoformat(),
        "integrity": {
            "protocol_status": "PASS" if protocol_ok else "FAIL",
            "split_status": "PASS" if split_ok else "FAIL",
            "attribution_verdict": verdict,
            "reason": reason,
        },
        "workload_protocol": {
            "source": "2026-12-07-m951-perfview-etw-smoke.py; calibrated/timer-overhead isolated-build pattern",
            "position_loader": "sorted M-951/data/*/independent_sampling/turns.jsonl; player==search_seat and turn_index>0 and bag_count_before>=7; eligible[len//2]",
            "api": "best_play warmup + 80 best_play_profiled(split_clock='tsc', split_timers=true) per position",
            "warmup_passes": WARMUP_ORDINARY,
            "recorded_passes": PROFILED_PER_POSITION,
            "position_count": POSITION_COUNT,
            "expected_recorded_profiled_calls": 1600,
            "loop": "position-major",
        },
        "build": build,
        "native_module": str(Path(native.__file__).resolve()),
        "venv_pyd_sha256_before": venv_sha_before,
        "venv_pyd_sha256_after": venv_sha_after,
        "venv_pyd_unchanged": venv_unchanged,
        "has_best_play_profiled": True,
        "has_max_play_score_profiled": True,
        "recorded_profiled_calls": len(calls),
        "action_count_sum": sum(int(c["count"]) for c in calls),
        "recorded_loop_s": recorded_loop_s,
        "aggregate_best_parity_ok": best_ok,
        "aggregate_count_parity_ok": count_ok,
        "aggregate_warmup_match_ok": warmup_ok,
        "ops_stable_positions": ops_stable_n,
        "split_trustworthy_ticks_ok": trustworthy_ok,
        "overshoot_tick_calls": overshoot_calls,
        "walk_elapsed_ticks_sum": walk_sum,
        "exclusive_scaled_ticks_sum": exclusive_sum,
        "engine_scaled_sum_ticks_sum": engine_scaled_sum,
        "residual_ticks_sum": residual_sum,
        "overshoot_ticks_sum": overshoot_sum,
        "exclusive_over_walk_ratio": (exclusive_sum / walk_sum) if walk_sum else None,
        "pooled_exclusive_estimate": pooled_exclusive,
        "pooled_over_walk_ratio": (pooled_exclusive / walk_sum) if walk_sum else None,
        "phase_rotation": {
            "unique_phases": unique_phases,
            "missing_phases": missing,
            "extra_phases": extra,
            "covers_0_31": not missing and not extra,
            "phase_counts": {str(k): int(v) for k, v in sorted(phase_counts.items())},
            "call_index_mod_32_matches_reported_phase": all(
                c["phase_matches_global_mod"] for c in calls
            ),
            "deviations_from_call_index_mod_32": sum(
                0 if c["phase_matches_global_mod"] else 1 for c in calls
            ),
        },
        "position_phase_coverage": {
            "positions_covering_all_32": covers_all,
            "positions_all_32_at_least_twice": covers_twice,
            "per_position": pos_phase,
        },
        "tsc": {
            "clocks": clocks,
            "units": units,
            "available_true": available_true,
            "available_all": available_true == 1600,
            "unavailable_reason_nonempty": sum(1 for r in reasons if r),
            "timer_pair_overhead_all_zero": all(
                int(c["walk_split_timer_pair_overhead_ns"]) == 0 for c in calls
            ),
            "sampled_ns_all_zero": all(
                int(c["occupied_child_lookup_sampled_ns"]) == 0
                and int(c["empty_cell_process_sampled_ns"]) == 0
                and int(c["terminal_record_prologue_sampled_ns"]) == 0
                for c in calls
            ),
            "dedup_score_ns_all_zero": all(
                int(c["dedup_key_construct_lookup_insert_ns"]) == 0
                and int(c["placement_scored_play_ns"]) == 0
                for c in calls
            ),
            "migration_rejects_sum": migration_sum,
            "calls_with_migration_rejects": calls_with_rejects,
            "walk_ticks_zero_calls": sum(
                1 for c in calls if int(c["walk_elapsed_ticks"]) == 0
            ),
        },
        "categories": categories,
        "uncertainty": {
            "scheme": "position-and-phase stratified nonparametric bootstrap",
            "seed": BOOTSTRAP_SEED,
            "n_boot": BOOTSTRAP_REPLICATES,
            "ratio_point": (exclusive_sum / walk_sum) if walk_sum else None,
            "ratio_ci": list(ratio_ci),
            "residual_frac_point": ((walk_sum - exclusive_sum) / walk_sum)
            if walk_sum
            else None,
            "residual_frac_ci": list(resid_ci),
            "position_block_seed": BOOTSTRAP_POS_SEED,
            "position_block_ratio_ci": list(pos_ratio_ci),
        },
        "per_position": per_position,
        "positions_meta": meta,
        "calls": calls,
    }
    OUT_JSON.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    write_md(summary)
    print(
        json.dumps(
            {
                "status": summary["status"],
                "verdict": verdict,
                "protocol": summary["integrity"]["protocol_status"],
                "split": summary["integrity"]["split_status"],
                "json": str(OUT_JSON),
                "md": str(OUT_MD),
                "venv_unchanged": venv_unchanged,
                "ratio": summary["exclusive_over_walk_ratio"],
                "trustworthy": trustworthy_ok,
                "migration": migration_sum,
            },
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
