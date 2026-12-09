"""Frozen M951 TSC full-op (period=1) diagnostic replay.

Isolated release maxscore-profile wheel under %TEMP%. Does not install into
mitsake/.venv or modify engine/TASK/RESEARCH_LOG. Writes JSON/report/harness
under session_checkpoints only. Preserves 2026-12-07-m951-tsc-replay.*.
No games, Macondo, pytest, or official seeds.

Per position: 1 ordinary best_play warmup, then 80 matched pairs of
best_play_profiled(split_clock='tsc', split_timers=true) vs
best_play_profiled(split_timers=false) in balanced AB/BA blocks of 16.
Windows: pin only this process to one allowed logical CPU; restore after.
"""

from __future__ import annotations

import ctypes
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
import zipfile
from collections import Counter, defaultdict
from ctypes import POINTER, c_uint32, c_uint64, c_void_p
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
HARNESS_PATH = CHECKPOINTS / "2026-12-07-m951-tsc-fullop-replay.py"
OUT_JSON = CHECKPOINTS / "2026-12-07-m951-tsc-fullop-replay.json"
OUT_MD = CHECKPOINTS / "2026-12-07-m951-tsc-fullop-replay.md"
OLD_TSC_MD = CHECKPOINTS / "2026-12-07-m951-tsc-replay.md"

POSITION_COUNT = 20
WARMUP_ORDINARY = 1
PAIRS_PER_POSITION = 80
AB_BLOCK = 16
TSC_SAMPLE_PERIOD = 1
BOOTSTRAP_SEED = 202612071
BOOTSTRAP_REPLICATES = 5000
BOOTSTRAP_POS_SEED = 202612072
DIAGNOSTIC_RNG_SEED = 0
MAX_FIRST_TIMED_S = 10.0
MAX_PROJECTED_LOOP_S = 60.0 * 60.0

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
    "tsc_migration_rejected_intervals",
    "walk_node_visits",
    "dedup_key_construct_lookup_insert_ns",
    "placement_scored_play_ns",
    "occupied_child_lookup_scaled_ns",
    "empty_cell_process_scaled_ns",
    "terminal_callback_scaled_ns",
)

kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
kernel32.GetCurrentProcess.restype = c_void_p
kernel32.GetProcessAffinityMask.argtypes = [
    c_void_p,
    POINTER(c_uint64),
    POINTER(c_uint64),
]
kernel32.GetProcessAffinityMask.restype = ctypes.c_int
kernel32.SetProcessAffinityMask.argtypes = [c_void_p, c_uint64]
kernel32.SetProcessAffinityMask.restype = ctypes.c_int
kernel32.VirtualAlloc.argtypes = [c_void_p, ctypes.c_size_t, ctypes.c_uint32, ctypes.c_uint32]
kernel32.VirtualAlloc.restype = c_void_p
kernel32.VirtualFree.argtypes = [c_void_p, ctypes.c_size_t, ctypes.c_uint32]
kernel32.VirtualFree.restype = ctypes.c_int
kernel32.FlushInstructionCache.argtypes = [c_void_p, c_void_p, ctypes.c_size_t]
kernel32.FlushInstructionCache.restype = ctypes.c_int

MEM_COMMIT = 0x1000
MEM_RESERVE = 0x2000
MEM_RELEASE = 0x8000
PAGE_EXECUTE_READWRITE = 0x40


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


def mask_cpus(mask: int) -> list[int]:
    out = []
    bit = 0
    while mask:
        if mask & 1:
            out.append(bit)
        mask >>= 1
        bit += 1
    return out


def get_affinity() -> tuple[int, int]:
    proc = kernel32.GetCurrentProcess()
    process_mask = c_uint64()
    system_mask = c_uint64()
    if not kernel32.GetProcessAffinityMask(proc, ctypes.byref(process_mask), ctypes.byref(system_mask)):
        raise OSError(f"GetProcessAffinityMask failed winerr={ctypes.get_last_error()}")
    return int(process_mask.value), int(system_mask.value)


def set_affinity(mask: int) -> None:
    proc = kernel32.GetCurrentProcess()
    if not kernel32.SetProcessAffinityMask(proc, c_uint64(mask)):
        raise OSError(f"SetProcessAffinityMask({mask:#x}) failed winerr={ctypes.get_last_error()}")


def pin_this_process_one_cpu(original_process_mask: int) -> dict:
    if original_process_mask == 0:
        raise RuntimeError("process affinity mask is empty")
    selected = original_process_mask & -original_process_mask
    set_affinity(selected)
    after_proc, after_sys = get_affinity()
    return {
        "original_process_mask": original_process_mask,
        "original_process_mask_hex": hex(original_process_mask),
        "original_logical_cpus": mask_cpus(original_process_mask),
        "selected_mask": selected,
        "selected_mask_hex": hex(selected),
        "selected_logical_cpu": mask_cpus(selected)[0],
        "after_pin_process_mask": after_proc,
        "after_pin_process_mask_hex": hex(after_proc),
        "after_pin_system_mask": after_sys,
        "after_pin_system_mask_hex": hex(after_sys),
        "pid": os.getpid(),
    }


def cpuid_probe(work: Path) -> dict:
    src = work / "cpuid_rdtscp.rs"
    exe = work / "cpuid_rdtscp.exe"
    src.write_text(
        "fn main() {\n"
        "    #[cfg(target_arch = \"x86_64\")]\n"
        "    unsafe {\n"
        "        let max = std::arch::x86_64::__cpuid(0x8000_0000);\n"
        "        if max.eax >= 0x8000_0001 {\n"
        "            let e = std::arch::x86_64::__cpuid(0x8000_0001);\n"
        "            println!(\"{} {} {} {} {} {}\", max.eax, e.eax, e.ebx, e.ecx, e.edx, (e.edx & (1u32 << 27)) != 0);\n"
        "        } else {\n"
        "            println!(\"{} 0 0 0 0 false\", max.eax);\n"
        "        }\n"
        "    }\n"
        "    #[cfg(not(target_arch = \"x86_64\"))]\n"
        "    println!(\"0 0 0 0 0 false\");\n"
        "}\n",
        encoding="utf-8",
    )
    proc = subprocess.run(
        ["rustc", str(src), "-O", "-o", str(exe)],
        capture_output=True,
        text=True,
    )
    if proc.returncode != 0 or not exe.is_file():
        return {
            "ok": False,
            "rustc_rc": proc.returncode,
            "rustc_stderr": (proc.stderr or "")[-2000:],
            "rdtscp_edx_bit27": None,
        }
    out = subprocess.check_output([str(exe)], text=True).strip().split()
    max_ext = int(out[0])
    eax1, ebx1, ecx1, edx1 = (int(out[1]), int(out[2]), int(out[3]), int(out[4]))
    rdtscp = out[5].lower() == "true"
    return {
        "ok": True,
        "method": "isolated rustc __cpuid in %TEMP%",
        "max_extended_leaf": max_ext,
        "max_extended_leaf_hex": hex(max_ext),
        "leaf_80000001_eax": eax1,
        "leaf_80000001_ebx": ebx1,
        "leaf_80000001_ecx": ecx1,
        "leaf_80000001_edx": edx1,
        "leaf_80000001_edx_hex": hex(edx1),
        "rdtscp_edx_bit27": rdtscp,
    }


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


def exclusive_ticks(call: dict) -> int:
    return (
        int(call["occupied_child_lookup_sampled_ticks"])
        + int(call["empty_cell_process_sampled_ticks"])
        + int(call["terminal_record_prologue_sampled_ticks"])
    )


def extract_call(profile: dict, **extra) -> dict:
    rec = {k: profile[k] for k in CALL_KEYS if k in profile}
    rec.update(extra)
    rec["exclusive_sampled_ticks"] = exclusive_ticks(rec) if "occupied_child_lookup_sampled_ticks" in rec else 0
    rec["sampled_equals_total"] = (
        int(rec.get("occupied_child_lookup_sampled_ops", -1))
        == int(rec.get("occupied_child_lookup_ops", -2))
        and int(rec.get("empty_cell_process_sampled_ops", -1))
        == int(rec.get("empty_cell_process_ops", -2))
        and int(rec.get("terminal_record_prologue_sampled_ops", -1))
        == int(rec.get("terminal_record_prologue_ops", -2))
    )
    rec["kept_for_tick_sum"] = (
        int(rec.get("tsc_migration_rejected_intervals", 1)) == 0
        and int(rec.get("walk_elapsed_ticks", 0)) > 0
    )
    return rec


def timed_first(pair_i: int) -> bool:
    block = pair_i // AB_BLOCK
    return (block % 2) == 0


def write_md(summary: dict) -> None:
    integ = summary["integrity"]
    tsc = summary.get("tsc", {})
    cats = summary.get("categories_kept", {})
    uncert = summary.get("uncertainty", {})
    aff = summary.get("affinity", {})
    cpuid = summary.get("cpuid", {})
    stop = summary.get("stop", {})
    lines = [
        "---",
        "title: M951 frozen TSC full-op (period=1) diagnostic replay",
        "audience: agent",
        "agent_load: default",
        "date: 2026-12-07",
        "---",
        "",
        "# M951 frozen TSC full-op diagnostic replay",
        "",
        "## Decision",
        "",
        f"**{integ.get('attribution_verdict', 'INCOMPLETE')}.** Protocol `{integ.get('protocol_status', 'na')}`; "
        f"tick-split `{integ.get('split_status', 'na')}`. "
        f"{integ.get('reason', '')}",
        "",
        "## Protocol",
        "",
        "- Frozen 20 M951 `independent_sampling` mid-bag public turns, seeds `20298091`–`20298110`, same loader as `2026-12-07-m951-tsc-replay.py`.",
        "- Position-major: 1 ordinary `best_play` warmup then 80 matched pairs per position: TSC timed `best_play_profiled(split_clock='tsc', split_timers=true)` vs counts-only `best_play_profiled(split_timers=false)`.",
        "- Pair order: blocks of 16, AB then BA repeating (timed-then-counts, then counts-then-timed).",
        "- Isolated release `maxscore-profile` wheel under `%TEMP%`; venv `.pyd` not installed.",
        f"- Isolated `__file__`: `{summary.get('build', {}).get('isolated_init')}`",
        f"- Isolated `.pyd` SHA-256: `{summary.get('build', {}).get('isolated_pyd_sha256')}`",
        f"- Venv `.pyd` before/after: `{summary.get('venv_pyd_sha256_before')}` / `{summary.get('venv_pyd_sha256_after')}` unchanged **{summary.get('venv_pyd_unchanged')}**",
        f"- Old TSC artifacts preserved: `{OLD_TSC_MD.name}` exists **{OLD_TSC_MD.is_file()}**",
        "",
        "## Affinity / CPUID",
        "",
        f"- PID: **{aff.get('pid')}**",
        f"- Original process affinity: `{aff.get('original_process_mask_hex')}` cpus `{aff.get('original_logical_cpus')}`",
        f"- Selected pin: `{aff.get('selected_mask_hex')}` logical CPU **{aff.get('selected_logical_cpu')}**",
        f"- After pin: `{aff.get('after_pin_process_mask_hex')}`",
        f"- Restored: **{aff.get('restored')}** to `{aff.get('restored_mask_hex')}`",
        f"- CPUID max extended leaf: `{cpuid.get('max_extended_leaf_hex')}`",
        f"- CPUID `0x80000001` EDX: `{cpuid.get('leaf_80000001_edx_hex')}` RDTSCP bit 27 **{cpuid.get('rdtscp_edx_bit27')}**",
        "",
        "## Stop / progress",
        "",
        f"- Status: **{summary.get('status')}**",
        f"- Completed pairs: **{summary.get('completed_pairs', 0)}/{POSITION_COUNT * PAIRS_PER_POSITION}**",
        f"- Positions finished: **{summary.get('positions_finished', 0)}/{POSITION_COUNT}**",
        f"- Stop reason: `{stop.get('reason', 'na')}`",
        f"- First timed call s: **{stop.get('first_timed_s')}**; projected loop s: **{stop.get('projected_loop_s')}**",
        f"- Recorded loop: **{summary.get('recorded_loop_s')} s**",
        "",
        "## Parity / ops / period",
        "",
        f"- Best parity timed: **{summary.get('aggregate_timed_best_parity_ok')}/{summary.get('timed_calls')}**; counts-only: **{summary.get('aggregate_counts_best_parity_ok')}/{summary.get('counts_calls')}**",
        f"- Count parity timed: **{summary.get('aggregate_timed_count_parity_ok')}**; counts-only: **{summary.get('aggregate_counts_count_parity_ok')}**",
        f"- Warmup match timed/counts: **{summary.get('aggregate_timed_warmup_ok')}** / **{summary.get('aggregate_counts_warmup_ok')}**",
        f"- Op-count stable positions: **{summary.get('ops_stable_positions')}** / finished",
        f"- Timed period==1: **{summary.get('timed_period_all_1')}** (`{summary.get('timed_period_ok')}/{summary.get('timed_calls')}`)",
        f"- Timed sampled_ops==total_ops all categories: **{summary.get('timed_sampled_eq_total_all')}** (`{summary.get('timed_sampled_eq_total_ok')}/{summary.get('timed_calls')}`)",
        "",
        "## RDTSCP / AUX / dropped",
        "",
        f"- `walk_split_clock` unique (timed): `{tsc.get('clocks')}`",
        f"- `walk_split_unit` unique (timed): `{tsc.get('units')}`",
        f"- `walk_split_tsc_available` timed True: `{tsc.get('available_true')}/{summary.get('timed_calls')}`",
        f"- TSC_AUX migration rejects sum: **{tsc.get('migration_rejects_sum')}**; timed calls with rejects: **{tsc.get('calls_with_migration_rejects')}**",
        f"- Timed walk_ticks==0: **{tsc.get('walk_ticks_zero_calls')}**",
        f"- Dropped from parent/category sum (reject>0 or walk_ticks==0): **{summary.get('dropped_tick_calls')}**",
        f"- Kept (reject==0 and walk_ticks>0): **{summary.get('kept_tick_calls')}**",
        "",
        "## Category ticks vs walk ticks (kept timed calls only)",
        "",
        f"- Parent `walk_elapsed_ticks` sum: **{summary.get('kept_walk_elapsed_ticks_sum')}**",
        f"- Exclusive sampled ticks sum: **{summary.get('kept_exclusive_sampled_ticks_sum')}** (ratio **{summary.get('kept_exclusive_over_walk_ratio')}**)",
        f"- Engine `walk_split_scaled_sum_ticks` sum: **{summary.get('kept_engine_scaled_sum_ticks_sum')}**",
        f"- Residual ticks sum: **{summary.get('kept_residual_ticks_sum')}**; overshoot ticks sum: **{summary.get('kept_overshoot_ticks_sum')}**",
        f"- `split_trustworthy_ticks` among kept: **{summary.get('kept_trustworthy_ok')}**",
        "",
        "| Category | Total ops | Sampled ops | Sampled ticks | Engine scaled sum |",
        "| --- | ---: | ---: | ---: | ---: |",
    ]
    for name, row in cats.items():
        lines.append(
            f"| {name} | {row['total_ops']:,} | {row['sampled_ops']:,} | "
            f"{row['sampled_ticks']:,} | {row['engine_scaled_sum']:,} |"
        )
    lines.extend(
        [
            "",
            "## Matched timed vs counts-only walk_elapsed_ns",
            "",
            f"- Timed walk_elapsed_ns sum: **{summary.get('timed_walk_elapsed_ns_sum')}**",
            f"- Counts-only walk_elapsed_ns sum: **{summary.get('counts_walk_elapsed_ns_sum')}**",
            f"- Overhead (timed−counts) sum ns: **{summary.get('walk_ns_overhead_sum')}**",
            f"- Overhead ratio timed/counts: **{summary.get('walk_ns_overhead_ratio')}**",
            "",
            "## Uncertainty",
            "",
            f"- Primary kept exclusive/walk: position-stratified nonparametric bootstrap, {uncert.get('n_boot')} replicates, seed **{uncert.get('seed')}**.",
            f"- Exclusive/walk point: **{uncert.get('ratio_point')}**; 95% CI **{uncert.get('ratio_ci')}**",
            f"- Residual fraction point: **{uncert.get('residual_frac_point')}**; 95% CI **{uncert.get('residual_frac_ci')}**",
            f"- Secondary position-block bootstrap seed **{uncert.get('position_block_seed')}**: ratio 95% CI **{uncert.get('position_block_ratio_ci')}**",
            f"- Walk-ns overhead ratio point: **{uncert.get('walk_ns_ratio_point')}**; pair-bootstrap 95% CI **{uncert.get('walk_ns_ratio_ci')}**",
            "",
            "## Per position",
            "",
            "| pos | seed | kept | dropped | exclusive/walk | walk_ns overhead ratio | ops_stable | parity T/C | rejects |",
            "| ---:| ---:| ---:| ---:| ---:| ---:| --- | --- | ---:|",
        ]
    )
    for row in summary.get("per_position", []):
        lines.append(
            f"| {row['position_index']} | {row['trace_seed']} | {row['kept']}/{row['n_timed']} | "
            f"{row['dropped']} | {row['exclusive_over_walk']} | {row['walk_ns_overhead_ratio']} | "
            f"{row['ops_stable']} | {row['timed_best_parity_ok']}/{row['counts_best_parity_ok']} | "
            f"{row['migration_rejects']} |"
        )
    lines.extend(
        [
            "",
            "## Scope",
            "",
            "- Diagnostic only. No game, Macondo, benchmark, official seed, Moves/Sec, Win Rate, or default change.",
            f"- Raw JSON: `{OUT_JSON.name}`. Harness: `{HARNESS_PATH.name}`. Prior sampled TSC replay preserved.",
            "",
        ]
    )
    OUT_MD.write_text("\n".join(lines), encoding="utf-8")


def dump_partial(summary: dict) -> None:
    OUT_JSON.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    write_md(summary)


def analyze(
    timed_calls: list[dict],
    counts_calls: list[dict],
    pairs: list[dict],
    per_pos_ops: list[dict],
    meta: list[dict],
    build: dict,
    affinity: dict,
    cpuid: dict,
    venv_sha_before: str,
    venv_sha_after: str,
    recorded_loop_s: float,
    status: str,
    stop: dict,
    positions_finished: int,
) -> dict:
    timed_n = len(timed_calls)
    counts_n = len(counts_calls)
    kept = [c for c in timed_calls if c["kept_for_tick_sum"]]
    dropped = [c for c in timed_calls if not c["kept_for_tick_sum"]]
    clocks = sorted({c["walk_split_clock"] for c in timed_calls}) if timed_calls else []
    units = sorted({c["walk_split_unit"] for c in timed_calls}) if timed_calls else []
    available_true = sum(1 for c in timed_calls if c["walk_split_tsc_available"])
    migration_sum = sum(int(c["tsc_migration_rejected_intervals"]) for c in timed_calls)
    calls_with_rejects = sum(
        1 for c in timed_calls if int(c["tsc_migration_rejected_intervals"]) > 0
    )
    period_ok = sum(1 for c in timed_calls if int(c["walk_split_sample_period"]) == TSC_SAMPLE_PERIOD)
    sampled_eq = sum(1 for c in timed_calls if c["sampled_equals_total"])
    timed_best = sum(1 for c in timed_calls if c["best_parity_ok"])
    timed_count = sum(1 for c in timed_calls if c["count_parity_ok"])
    timed_warm = sum(1 for c in timed_calls if c["warmup_match_ok"])
    counts_best = sum(1 for c in counts_calls if c["best_parity_ok"])
    counts_count = sum(1 for c in counts_calls if c["count_parity_ok"])
    counts_warm = sum(1 for c in counts_calls if c["warmup_match_ok"])
    ops_stable_n = sum(1 for r in per_pos_ops if r["ops_stable"])
    venv_unchanged = (
        venv_sha_before == venv_sha_after == build.get("venv_sha_after_build", venv_sha_before)
        if build
        else venv_sha_before == venv_sha_after
    )

    walk_sum = sum(int(c["walk_elapsed_ticks"]) for c in kept)
    exclusive_sum = sum(int(c["exclusive_sampled_ticks"]) for c in kept)
    engine_scaled_sum = sum(int(c["walk_split_scaled_sum_ticks"]) for c in kept)
    residual_sum = sum(int(c["traversal_control_residual_ticks"]) for c in kept)
    overshoot_sum = sum(int(c["split_overshoot_ticks"]) for c in kept)
    trustworthy_ok = sum(1 for c in kept if c["split_trustworthy_ticks"])
    overshoot_calls = sum(1 for c in kept if int(c["split_overshoot_ticks"]) > 0)

    def cat(prefix_ops, sampled_ops_key, sampled_ticks_key, scaled_key):
        return {
            "total_ops": sum(int(c[prefix_ops]) for c in kept),
            "sampled_ops": sum(int(c[sampled_ops_key]) for c in kept),
            "sampled_ticks": sum(int(c[sampled_ticks_key]) for c in kept),
            "engine_scaled_sum": sum(int(c[scaled_key]) for c in kept),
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

    timed_walk_ns = sum(int(c["walk_elapsed_ns"]) for c in timed_calls)
    counts_walk_ns = sum(int(c["walk_elapsed_ns"]) for c in counts_calls)
    overhead_ns = timed_walk_ns - counts_walk_ns
    overhead_ratio = (timed_walk_ns / counts_walk_ns) if counts_walk_ns else None

    per_position = []
    for pos_i in range(positions_finished):
        tsub = [c for c in timed_calls if c["position_index"] == pos_i]
        csub = [c for c in counts_calls if c["position_index"] == pos_i]
        tkept = [c for c in tsub if c["kept_for_tick_sum"]]
        w = sum(int(c["walk_elapsed_ticks"]) for c in tkept)
        e = sum(int(c["exclusive_sampled_ticks"]) for c in tkept)
        tns = sum(int(c["walk_elapsed_ns"]) for c in tsub)
        cns = sum(int(c["walk_elapsed_ns"]) for c in csub)
        per_position.append(
            {
                "position_index": pos_i,
                "trace_seed": meta[pos_i]["trace_seed"],
                "n_timed": len(tsub),
                "kept": len(tkept),
                "dropped": len(tsub) - len(tkept),
                "walk_elapsed_ticks_sum_kept": w,
                "exclusive_sampled_ticks_sum_kept": e,
                "exclusive_over_walk": (e / w) if w else None,
                "walk_ns_overhead_ratio": (tns / cns) if cns else None,
                "ops_stable": per_pos_ops[pos_i]["ops_stable"] if pos_i < len(per_pos_ops) else None,
                "timed_best_parity_ok": sum(1 for c in tsub if c["best_parity_ok"]),
                "counts_best_parity_ok": sum(1 for c in csub if c["best_parity_ok"]),
                "migration_rejects": sum(int(c["tsc_migration_rejected_intervals"]) for c in tsub),
            }
        )

    ratio_ci = (float("nan"), float("nan"))
    resid_ci = (float("nan"), float("nan"))
    pos_ratio_ci = (float("nan"), float("nan"))
    walk_ns_ci = (float("nan"), float("nan"))
    if kept and walk_sum:
        cells: dict[int, list[int]] = defaultdict(list)
        for idx, c in enumerate(kept):
            cells[int(c["position_index"])].append(idx)

        def stats_for(indices: list[int]) -> tuple[float, float]:
            w = sum(int(kept[i]["walk_elapsed_ticks"]) for i in indices)
            e = sum(int(kept[i]["exclusive_sampled_ticks"]) for i in indices)
            ratio = (e / w) if w else float("nan")
            residual_frac = ((w - e) / w) if w else float("nan")
            return ratio, residual_frac

        lcg = Lcg(BOOTSTRAP_SEED)
        ratio_reps = []
        resid_reps = []
        cell_items = list(cells.items())
        for _ in range(BOOTSTRAP_REPLICATES):
            drawn: list[int] = []
            for _, idxs in cell_items:
                n = len(idxs)
                if n == 0:
                    continue
                for _k in range(n):
                    drawn.append(idxs[lcg.randint(n)])
            ratio, resid = stats_for(drawn)
            ratio_reps.append(ratio)
            resid_reps.append(resid)
        ratio_ci = percentile_ci(ratio_reps)
        resid_ci = percentile_ci(resid_reps)

        lcg2 = Lcg(BOOTSTRAP_POS_SEED)
        pos_indices = [p for p in cells if cells[p]]
        pos_ratio_reps = []
        if pos_indices:
            for _ in range(BOOTSTRAP_REPLICATES):
                drawn = []
                for _k in range(len(pos_indices)):
                    p = pos_indices[lcg2.randint(len(pos_indices))]
                    drawn.extend(cells[p])
                ratio, _resid = stats_for(drawn)
                pos_ratio_reps.append(ratio)
            pos_ratio_ci = percentile_ci(pos_ratio_reps)

        if pairs:
            lcg3 = Lcg(BOOTSTRAP_SEED + 17)
            ns_reps = []
            n_pairs = len(pairs)
            for _ in range(BOOTSTRAP_REPLICATES):
                tsum = 0
                csum = 0
                for _k in range(n_pairs):
                    p = pairs[lcg3.randint(n_pairs)]
                    tsum += p["timed_walk_elapsed_ns"]
                    csum += p["counts_walk_elapsed_ns"]
                ns_reps.append((tsum / csum) if csum else float("nan"))
            walk_ns_ci = percentile_ci(ns_reps)

    expected_timed = POSITION_COUNT * PAIRS_PER_POSITION
    complete = status == "ok" and timed_n == expected_timed and counts_n == expected_timed
    tsc_ok = (
        complete
        and clocks == ["tsc"]
        and units == ["tsc_ticks"]
        and available_true == timed_n
        and period_ok == timed_n
        and sampled_eq == timed_n
        and cpuid.get("rdtscp_edx_bit27") is True
    )
    protocol_ok = (
        complete
        and timed_best == timed_n
        and timed_count == timed_n
        and timed_warm == timed_n
        and counts_best == counts_n
        and counts_count == counts_n
        and counts_warm == counts_n
        and ops_stable_n == POSITION_COUNT
        and venv_unchanged
        and tsc_ok
        and affinity.get("restored") is True
    )
    split_ok = (
        complete
        and len(dropped) == 0
        and trustworthy_ok == len(kept)
        and overshoot_calls == 0
        and overshoot_sum == 0
        and walk_sum > 0
    )
    if not complete:
        verdict = "STOPPED_INCOMPLETE" if status != "ok" else "PROTOCOL_FAIL"
        protocol_status = "FAIL"
        split_status = "na"
    elif protocol_ok and split_ok:
        verdict = "ATTRIBUTION_GO_PROTOCOL_PASS"
        protocol_status = "PASS"
        split_status = "PASS"
    elif protocol_ok:
        verdict = "ATTRIBUTION_NO_GO_PROTOCOL_PASS"
        protocol_status = "PASS"
        split_status = "FAIL"
    else:
        verdict = "PROTOCOL_FAIL"
        protocol_status = "FAIL"
        split_status = "PASS" if split_ok else "FAIL"
    reason = (
        f"status={status}; timed={timed_n}/{expected_timed}; counts={counts_n}/{expected_timed}; "
        f"best_parity_t={timed_best}/{timed_n}; best_parity_c={counts_best}/{counts_n}; "
        f"ops_stable={ops_stable_n}; period1={period_ok}/{timed_n}; "
        f"sampled_eq_total={sampled_eq}/{timed_n}; kept={len(kept)}; dropped={len(dropped)}; "
        f"trustworthy_kept={trustworthy_ok}/{len(kept)}; overshoot_kept={overshoot_calls}; "
        f"venv_unchanged={venv_unchanged}; clock={clocks}; unit={units}; "
        f"tsc_available={available_true}/{timed_n}; cpuid_rdtscp={cpuid.get('rdtscp_edx_bit27')}; "
        f"migration_rejects={migration_sum}; exclusive/walk_kept="
        f"{(exclusive_sum / walk_sum) if walk_sum else None}; "
        f"walk_ns_overhead_ratio={overhead_ratio}; affinity_restored={affinity.get('restored')}"
    )
    return {
        "status": status,
        "diagnostic_rng_seed": DIAGNOSTIC_RNG_SEED,
        "started_utc": datetime.now(timezone.utc).isoformat(),
        "integrity": {
            "protocol_status": protocol_status,
            "split_status": split_status,
            "attribution_verdict": verdict,
            "reason": reason,
        },
        "stop": stop,
        "workload_protocol": {
            "source": "2026-12-07-m951-tsc-replay.py loader + timer-overhead AB/BA blocks",
            "api_timed": "best_play_profiled(split_clock='tsc', split_timers=true)",
            "api_counts": "best_play_profiled(split_timers=false)",
            "warmup_passes": WARMUP_ORDINARY,
            "pairs_per_position": PAIRS_PER_POSITION,
            "ab_block": AB_BLOCK,
            "position_count": POSITION_COUNT,
            "expected_pairs": expected_timed,
        },
        "build": build,
        "affinity": affinity,
        "cpuid": cpuid,
        "venv_pyd_sha256_before": venv_sha_before,
        "venv_pyd_sha256_after": venv_sha_after,
        "venv_pyd_unchanged": venv_unchanged,
        "recorded_loop_s": recorded_loop_s,
        "completed_pairs": len(pairs),
        "positions_finished": positions_finished,
        "timed_calls": timed_n,
        "counts_calls": counts_n,
        "aggregate_timed_best_parity_ok": timed_best,
        "aggregate_counts_best_parity_ok": counts_best,
        "aggregate_timed_count_parity_ok": timed_count,
        "aggregate_counts_count_parity_ok": counts_count,
        "aggregate_timed_warmup_ok": timed_warm,
        "aggregate_counts_warmup_ok": counts_warm,
        "ops_stable_positions": ops_stable_n,
        "timed_period_ok": period_ok,
        "timed_period_all_1": period_ok == timed_n and timed_n > 0,
        "timed_sampled_eq_total_ok": sampled_eq,
        "timed_sampled_eq_total_all": sampled_eq == timed_n and timed_n > 0,
        "kept_tick_calls": len(kept),
        "dropped_tick_calls": len(dropped),
        "kept_trustworthy_ok": trustworthy_ok,
        "kept_overshoot_calls": overshoot_calls,
        "kept_walk_elapsed_ticks_sum": walk_sum,
        "kept_exclusive_sampled_ticks_sum": exclusive_sum,
        "kept_engine_scaled_sum_ticks_sum": engine_scaled_sum,
        "kept_residual_ticks_sum": residual_sum,
        "kept_overshoot_ticks_sum": overshoot_sum,
        "kept_exclusive_over_walk_ratio": (exclusive_sum / walk_sum) if walk_sum else None,
        "timed_walk_elapsed_ns_sum": timed_walk_ns,
        "counts_walk_elapsed_ns_sum": counts_walk_ns,
        "walk_ns_overhead_sum": overhead_ns,
        "walk_ns_overhead_ratio": overhead_ratio,
        "tsc": {
            "clocks": clocks,
            "units": units,
            "available_true": available_true,
            "migration_rejects_sum": migration_sum,
            "calls_with_migration_rejects": calls_with_rejects,
            "walk_ticks_zero_calls": sum(1 for c in timed_calls if int(c["walk_elapsed_ticks"]) == 0),
            "phases": sorted({int(c["walk_split_sample_phase"]) for c in timed_calls}),
        },
        "categories_kept": categories,
        "uncertainty": {
            "scheme": "position-stratified nonparametric bootstrap on kept timed calls",
            "seed": BOOTSTRAP_SEED,
            "n_boot": BOOTSTRAP_REPLICATES,
            "ratio_point": (exclusive_sum / walk_sum) if walk_sum else None,
            "ratio_ci": list(ratio_ci),
            "residual_frac_point": ((walk_sum - exclusive_sum) / walk_sum) if walk_sum else None,
            "residual_frac_ci": list(resid_ci),
            "position_block_seed": BOOTSTRAP_POS_SEED,
            "position_block_ratio_ci": list(pos_ratio_ci),
            "walk_ns_ratio_point": overhead_ratio,
            "walk_ns_ratio_ci": list(walk_ns_ci),
        },
        "per_position": per_position,
        "positions_meta": meta,
        "pairs": pairs,
        "timed_records": timed_calls,
        "counts_records": counts_calls,
        "old_tsc_artifacts_preserved": OLD_TSC_MD.is_file(),
    }


def main() -> int:
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    work = Path(os.environ["TEMP"]) / f"m951_tsc_fullop_replay_{stamp}"
    work.mkdir(parents=True, exist_ok=True)
    venv_sha_before = sha256_file(VENV_PYD)
    original_mask, system_mask = get_affinity()
    affinity = {
        "original_process_mask": original_mask,
        "original_process_mask_hex": hex(original_mask),
        "original_logical_cpus": mask_cpus(original_mask),
        "system_mask": system_mask,
        "system_mask_hex": hex(system_mask),
        "pid": os.getpid(),
        "restored": False,
        "restored_mask_hex": None,
    }
    build = {}
    cpuid = {}
    timed_calls: list[dict] = []
    counts_calls: list[dict] = []
    pairs: list[dict] = []
    per_pos_ops: list[dict] = []
    meta: list[dict] = []
    recorded_loop_s = 0.0
    status = "ok"
    stop = {"reason": "complete"}
    positions_finished = 0
    t0 = time.perf_counter()
    try:
        affinity.update(pin_this_process_one_cpu(original_mask))
        cpuid = cpuid_probe(work)
        build = build_isolated(work, venv_sha_before)
        native = load_isolated_native(Path(build["isolated_site"]))
        packed, meta = load_packed_positions()
        os.chdir(MITSAKE)
        stop = {
            "reason": "complete",
            "first_timed_s": None,
            "first_counts_s": None,
            "projected_loop_s": None,
            "max_first_timed_s": MAX_FIRST_TIMED_S,
            "max_projected_loop_s": MAX_PROJECTED_LOOP_S,
        }

        for pos_i, item in enumerate(packed):
            board, rack, masks = item
            warmup = native.best_play(board, rack, masks)
            warmup_key = play_key(warmup)
            warmup_count = 0 if warmup is None else int(warmup[-1])
            ops_seen = []
            for pair_i in range(PAIRS_PER_POSITION):
                run_timed_first = timed_first(pair_i)

                def run_timed():
                    return native.best_play_profiled(
                        board, rack, masks, split_timers=True, split_clock="tsc"
                    )

                def run_counts():
                    return native.best_play_profiled(board, rack, masks, split_timers=False)

                if run_timed_first:
                    t_a = time.perf_counter()
                    tp = run_timed()
                    timed_s = time.perf_counter() - t_a
                    t_b = time.perf_counter()
                    cp = run_counts()
                    counts_s = time.perf_counter() - t_b
                else:
                    t_b = time.perf_counter()
                    cp = run_counts()
                    counts_s = time.perf_counter() - t_b
                    t_a = time.perf_counter()
                    tp = run_timed()
                    timed_s = time.perf_counter() - t_a
                if pos_i == 0 and pair_i == 0:
                    projected = (timed_s + counts_s) * POSITION_COUNT * PAIRS_PER_POSITION
                    stop.update(
                        {
                            "first_timed_s": timed_s,
                            "first_counts_s": counts_s,
                            "probe_period": int(tp.get("walk_split_sample_period", -1)),
                            "probe_clock": tp.get("walk_split_clock"),
                            "probe_sampled_eq_total": (
                                int(tp["occupied_child_lookup_sampled_ops"])
                                == int(tp["occupied_child_lookup_ops"])
                                and int(tp["empty_cell_process_sampled_ops"])
                                == int(tp["empty_cell_process_ops"])
                                and int(tp["terminal_record_prologue_sampled_ops"])
                                == int(tp["terminal_record_prologue_ops"])
                            ),
                            "projected_loop_s": projected,
                        }
                    )
                    print(
                        json.dumps(
                            {
                                "probe": True,
                                "first_timed_s": timed_s,
                                "first_counts_s": counts_s,
                                "projected_loop_s": projected,
                                "period": stop["probe_period"],
                                "clock": stop["probe_clock"],
                                "sampled_eq_total": stop["probe_sampled_eq_total"],
                                "cpuid_rdtscp": cpuid.get("rdtscp_edx_bit27"),
                                "affinity_cpu": affinity.get("selected_logical_cpu"),
                            },
                            indent=2,
                        ),
                        flush=True,
                    )
                    if timed_s > MAX_FIRST_TIMED_S or projected > MAX_PROJECTED_LOOP_S:
                        status = "stopped_impractical"
                        stop["reason"] = (
                            f"period-1 first pair too expensive: first_timed_s={timed_s:.6f} "
                            f"(max {MAX_FIRST_TIMED_S}), projected_loop_s={projected:.3f} "
                            f"(max {MAX_PROJECTED_LOOP_S})"
                        )
                t_rec = extract_call(
                    tp,
                    position_index=pos_i,
                    pair_index_in_position=pair_i,
                    global_pair_index=len(pairs),
                    trace_seed=meta[pos_i]["trace_seed"],
                    mode="timed_tsc",
                    timed_first=run_timed_first,
                )
                c_rec = extract_call(
                    cp,
                    position_index=pos_i,
                    pair_index_in_position=pair_i,
                    global_pair_index=len(pairs),
                    trace_seed=meta[pos_i]["trace_seed"],
                    mode="counts_only",
                    timed_first=run_timed_first,
                )
                t_key = play_key(tp.get("best"))
                c_key = play_key(cp.get("best"))
                t_rec["best_parity_ok"] = t_key == warmup_key
                c_rec["best_parity_ok"] = c_key == warmup_key
                t_rec["count_parity_ok"] = int(tp["count"]) == warmup_count
                c_rec["count_parity_ok"] = int(cp["count"]) == warmup_count
                t_rec["warmup_match_ok"] = t_rec["best_parity_ok"] and t_rec["count_parity_ok"]
                c_rec["warmup_match_ok"] = c_rec["best_parity_ok"] and c_rec["count_parity_ok"]
                t_rec["pair_best_match"] = t_key == c_key
                c_rec["pair_best_match"] = t_key == c_key
                ops_seen.append(
                    (
                        int(t_rec["occupied_child_lookup_ops"]),
                        int(t_rec["empty_cell_process_ops"]),
                        int(t_rec["terminal_record_prologue_ops"]),
                        int(c_rec["occupied_child_lookup_ops"]),
                        int(c_rec["empty_cell_process_ops"]),
                        int(c_rec["terminal_record_prologue_ops"]),
                    )
                )
                pair = {
                    "position_index": pos_i,
                    "pair_index_in_position": pair_i,
                    "timed_first": run_timed_first,
                    "timed_walk_elapsed_ns": int(t_rec["walk_elapsed_ns"]),
                    "counts_walk_elapsed_ns": int(c_rec["walk_elapsed_ns"]),
                    "walk_ns_diff": int(t_rec["walk_elapsed_ns"]) - int(c_rec["walk_elapsed_ns"]),
                    "timed_kept": t_rec["kept_for_tick_sum"],
                }
                timed_calls.append(t_rec)
                counts_calls.append(c_rec)
                pairs.append(pair)
                if status != "ok":
                    unique_ops = {ops[:3] for ops in ops_seen} | {ops[3:] for ops in ops_seen}
                    cross_ok = all(ops[:3] == ops[3:] for ops in ops_seen)
                    per_pos_ops.append(
                        {
                            "position_index": pos_i,
                            "ops_stable": len(unique_ops) == 1 and cross_ok,
                            "ops_unique": len(unique_ops),
                            "timed_counts_ops_equal": cross_ok,
                            "n_pairs": len(ops_seen),
                            "partial": True,
                        }
                    )
                    break
            if status != "ok":
                break
            unique_ops = {ops[:3] for ops in ops_seen} | {ops[3:] for ops in ops_seen}
            cross_ok = all(ops[:3] == ops[3:] for ops in ops_seen)
            per_pos_ops.append(
                {
                    "position_index": pos_i,
                    "ops_stable": len(unique_ops) == 1 and cross_ok,
                    "ops_unique": len(unique_ops),
                    "timed_counts_ops_equal": cross_ok,
                    "n_pairs": len(ops_seen),
                }
            )
            positions_finished += 1
            print(
                json.dumps(
                    {
                        "position_index": pos_i,
                        "trace_seed": meta[pos_i]["trace_seed"],
                        "pairs": PAIRS_PER_POSITION,
                        "ops_stable": per_pos_ops[-1]["ops_stable"],
                        "elapsed_s": time.perf_counter() - t0,
                    }
                ),
                flush=True,
            )
        recorded_loop_s = time.perf_counter() - t0
        try:
            set_affinity(original_mask)
            restored, _sys = get_affinity()
            affinity["restored"] = restored == original_mask
            affinity["restored_mask"] = restored
            affinity["restored_mask_hex"] = hex(restored)
        except Exception as aff_exc:
            affinity["restored"] = False
            affinity["restore_error"] = str(aff_exc)
        venv_sha_after = sha256_file(VENV_PYD)
        summary = analyze(
            timed_calls,
            counts_calls,
            pairs,
            per_pos_ops,
            meta,
            build,
            affinity,
            cpuid,
            venv_sha_before,
            venv_sha_after,
            recorded_loop_s,
            status,
            stop,
            positions_finished,
        )
        dump_partial(summary)
        print(
            json.dumps(
                {
                    "status": summary["status"],
                    "verdict": summary["integrity"]["attribution_verdict"],
                    "protocol": summary["integrity"]["protocol_status"],
                    "split": summary["integrity"]["split_status"],
                    "json": str(OUT_JSON),
                    "md": str(OUT_MD),
                    "venv_unchanged": summary["venv_pyd_unchanged"],
                    "kept": summary["kept_tick_calls"],
                    "dropped": summary["dropped_tick_calls"],
                    "ratio": summary["kept_exclusive_over_walk_ratio"],
                    "walk_ns_overhead_ratio": summary["walk_ns_overhead_ratio"],
                    "migration": summary["tsc"]["migration_rejects_sum"],
                },
                indent=2,
            )
        )
        return 0
    except Exception as exc:
        status = "error"
        stop = {"reason": f"{type(exc).__name__}: {exc}", **stop}
        recorded_loop_s = time.perf_counter() - t0
        try:
            venv_sha_after = sha256_file(VENV_PYD)
            summary = analyze(
                timed_calls,
                counts_calls,
                pairs,
                per_pos_ops,
                meta if meta else [],
                build if build else {},
                affinity,
                cpuid,
                venv_sha_before,
                venv_sha_after,
                recorded_loop_s,
                status,
                stop,
                positions_finished,
            )
            dump_partial(summary)
        except Exception as dump_exc:
            print(f"failed to dump after error: {dump_exc}", flush=True)
        raise
    finally:
        try:
            set_affinity(original_mask)
            restored, _sys = get_affinity()
            affinity["restored"] = restored == original_mask
            affinity["restored_mask"] = restored
            affinity["restored_mask_hex"] = hex(restored)
        except Exception as aff_exc:
            affinity["restored"] = False
            affinity["restore_error"] = str(aff_exc)


if __name__ == "__main__":
    raise SystemExit(main())
