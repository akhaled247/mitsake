"""Frozen M951 coarse scan-line TSC diagnostic replay.

Isolated release maxscore-profile wheel under %TEMP%. Does not install into
mitsake/.venv or modify engine/TASK/RESEARCH_LOG. Writes JSON/report/harness
under session_checkpoints only. Preserves prior TSC artifacts.
No games, Macondo, pytest, or official seeds.

Per position: 1 ordinary best_play warmup, then 80 matched pairs of
best_play_profiled(split_clock='tsc_lines', split_timers=true) vs
best_play_profiled(split_timers=false) in balanced AB/BA blocks of 16.
Windows: pin only this process to one allowed logical CPU; restore after.
"""

from __future__ import annotations

import ctypes
import hashlib
import json
import math
import os
import shutil
import subprocess
import sys
import time
import zipfile
from collections import defaultdict
from ctypes import POINTER, c_uint64, c_void_p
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
HARNESS_PATH = CHECKPOINTS / "2026-12-07-m951-tsc-lines-replay.py"
OUT_JSON = CHECKPOINTS / "2026-12-07-m951-tsc-lines-replay.json"
OUT_MD = CHECKPOINTS / "2026-12-07-m951-tsc-lines-replay.md"
PREREG_PATH = CHECKPOINTS / "2026-12-07-m951-tsc-lines-preregistration.md"
FULLOP_MD = CHECKPOINTS / "2026-12-07-m951-tsc-fullop-replay.md"
OLD_TSC_MD = CHECKPOINTS / "2026-12-07-m951-tsc-replay.md"

POSITION_COUNT = 20
WARMUP_ORDINARY = 1
PAIRS_PER_POSITION = 80
AB_BLOCK = 16
BOOTSTRAP_SEED = 20261209
BOOTSTRAP_REPLICATES = 5000
DIAGNOSTIC_RNG_SEED = 0
MAX_FIRST_TIMED_S = 10.0
MAX_PROJECTED_LOOP_S = 60.0 * 60.0
PERTURB_CI_LO = 0.95
PERTURB_CI_HI = 1.05
VIF_MAX = 10.0
COND_MAX = 30.0
LOO_R2_MIN = 0.70
RMSE_IMPROVE_MIN = 0.20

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
    "empty_cell_process_ops",
    "empty_cell_process_sampled_ops",
    "terminal_record_prologue_ops",
    "terminal_record_prologue_sampled_ops",
    "walk_elapsed_ns",
    "remaining_traversal_ns",
    "walk_elapsed_ticks",
    "tsc_migration_rejected_intervals",
    "walk_node_visits",
    "dedup_key_construct_lookup_insert_ns",
    "placement_scored_play_ns",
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


def parse_line_profiles(raw) -> list[dict]:
    lines = []
    for item in raw or []:
        horizontal, fixed, elapsed, occ, empty, term = item
        lines.append(
            {
                "horizontal": bool(horizontal),
                "fixed_lane": int(fixed),
                "elapsed_ticks": None if elapsed is None else int(elapsed),
                "occupied_ops": int(occ),
                "empty_ops": int(empty),
                "terminal_ops": int(term),
            }
        )
    return lines


def line_reject_count(lines: list[dict]) -> int:
    return sum(1 for ln in lines if ln["elapsed_ticks"] is None)


def line_ticks_sum(lines: list[dict]) -> int | None:
    if any(ln["elapsed_ticks"] is None for ln in lines):
        return None
    return sum(int(ln["elapsed_ticks"]) for ln in lines)


def counts_nonnegative(lines: list[dict]) -> bool:
    return all(
        ln["occupied_ops"] >= 0 and ln["empty_ops"] >= 0 and ln["terminal_ops"] >= 0
        for ln in lines
    )


def extract_call(profile: dict, **extra) -> dict:
    rec = {k: profile[k] for k in CALL_KEYS if k in profile}
    rec.update(extra)
    lines = parse_line_profiles(profile.get("walk_line_profiles"))
    rec["walk_line_profiles"] = lines
    rec["n_lines"] = len(lines)
    rec["line_aux_rejects"] = line_reject_count(lines)
    rec["line_ticks_sum"] = line_ticks_sum(lines)
    rec["line_counts_nonnegative"] = counts_nonnegative(lines)
    parent = int(rec.get("walk_elapsed_ticks", 0) or 0)
    rejects = int(rec.get("tsc_migration_rejected_intervals", 1) or 0)
    line_sum = rec["line_ticks_sum"]
    rec["line_sum_le_parent"] = line_sum is not None and parent > 0 and line_sum <= parent
    rec["kept_for_tick_sum"] = (
        rejects == 0
        and rec["line_aux_rejects"] == 0
        and parent > 0
        and rec["line_counts_nonnegative"]
        and rec["line_sum_le_parent"]
        and rec["n_lines"] > 0
    )
    rec["drop_reason"] = None
    if not rec["kept_for_tick_sum"]:
        reasons = []
        if rejects:
            reasons.append(f"migration_rejects={rejects}")
        if rec["line_aux_rejects"]:
            reasons.append(f"line_aux_none={rec['line_aux_rejects']}")
        if parent <= 0:
            reasons.append("parent_ticks_nonpositive")
        if not rec["line_counts_nonnegative"]:
            reasons.append("negative_line_counts")
        if line_sum is not None and parent > 0 and line_sum > parent:
            reasons.append("line_sum_gt_parent")
        if rec["n_lines"] == 0:
            reasons.append("no_line_profiles")
        rec["drop_reason"] = ",".join(reasons) if reasons else "unspecified"
    return rec


def timed_first(pair_i: int) -> bool:
    block = pair_i // AB_BLOCK
    return (block % 2) == 0


def jsonable(obj):
    if isinstance(obj, dict):
        return {str(k): jsonable(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [jsonable(v) for v in obj]
    if isinstance(obj, float):
        if math.isnan(obj) or math.isinf(obj):
            return None
        return obj
    if isinstance(obj, (int, str, bool)) or obj is None:
        return obj
    return obj


def _ols(X, y):
    import numpy as np

    beta, _resid, rank, _s = np.linalg.lstsq(X, y, rcond=None)
    yhat = X @ beta
    resid = y - yhat
    return beta, yhat, resid, int(rank)


def _r2(y, yhat) -> float:
    import numpy as np

    ss_res = float(np.sum((y - yhat) ** 2))
    ss_tot = float(np.sum((y - np.mean(y)) ** 2))
    if ss_tot == 0:
        return float("nan")
    return 1.0 - ss_res / ss_tot


def _rmse(y, yhat) -> float:
    import numpy as np

    return float(np.sqrt(np.mean((y - yhat) ** 2)))


def _vif(X) -> list[float]:
    import numpy as np

    p = X.shape[1]
    out = [float("nan")] * p
    for j in range(1, p):
        yj = X[:, j]
        others = np.delete(X, j, axis=1)
        beta, yhat, _resid, rank = _ols(others, yj)
        _ = (beta, rank)
        r2 = _r2(yj, yhat)
        if r2 >= 1.0:
            out[j] = float("inf")
        elif math.isnan(r2):
            out[j] = float("nan")
        else:
            out[j] = 1.0 / (1.0 - r2)
    return out


def _std_cond(X) -> float:
    import numpy as np

    xs = np.array(X, dtype=float, copy=True)
    for j in range(1, xs.shape[1]):
        sd = float(np.std(xs[:, j], ddof=1))
        mean = float(np.mean(xs[:, j]))
        if sd > 0:
            xs[:, j] = (xs[:, j] - mean) / sd
        else:
            xs[:, j] = 0.0
    return float(np.linalg.cond(xs))


def aggregate_line_means(kept_calls: list[dict]) -> list[dict]:
    buckets: dict[tuple[int, bool, int], dict] = {}
    for call in kept_calls:
        pos = int(call["position_index"])
        for ln in call["walk_line_profiles"]:
            key = (pos, bool(ln["horizontal"]), int(ln["fixed_lane"]))
            bucket = buckets.get(key)
            if bucket is None:
                bucket = {
                    "position_index": pos,
                    "horizontal": bool(ln["horizontal"]),
                    "fixed_lane": int(ln["fixed_lane"]),
                    "n": 0,
                    "ticks_sum": 0.0,
                    "occupied_sum": 0.0,
                    "empty_sum": 0.0,
                    "terminal_sum": 0.0,
                }
                buckets[key] = bucket
            bucket["n"] += 1
            bucket["ticks_sum"] += float(ln["elapsed_ticks"])
            bucket["occupied_sum"] += float(ln["occupied_ops"])
            bucket["empty_sum"] += float(ln["empty_ops"])
            bucket["terminal_sum"] += float(ln["terminal_ops"])
    rows = []
    for key in sorted(buckets):
        b = buckets[key]
        n = b["n"]
        rows.append(
            {
                "position_index": b["position_index"],
                "horizontal": b["horizontal"],
                "orientation": 1 if b["horizontal"] else 0,
                "fixed_lane": b["fixed_lane"],
                "n_repeats": n,
                "line_ticks": b["ticks_sum"] / n,
                "occupied_ops": b["occupied_sum"] / n,
                "empty_ops": b["empty_sum"] / n,
                "terminal_ops": b["terminal_sum"] / n,
            }
        )
    return rows


def fit_regression(agg_rows: list[dict]) -> dict:
    import numpy as np

    if not agg_rows:
        return {"ok": False, "reason": "no aggregated rows"}
    y = np.array([r["line_ticks"] for r in agg_rows], dtype=float)
    occ = np.array([r["occupied_ops"] for r in agg_rows], dtype=float)
    empty = np.array([r["empty_ops"] for r in agg_rows], dtype=float)
    term = np.array([r["terminal_ops"] for r in agg_rows], dtype=float)
    ori = np.array([r["orientation"] for r in agg_rows], dtype=float)
    pos = np.array([r["position_index"] for r in agg_rows], dtype=int)
    intercept = np.ones(len(agg_rows), dtype=float)
    x_full = np.column_stack([intercept, ori, occ, empty, term])
    x_base = np.column_stack([intercept, ori])
    names_full = ["intercept", "orientation", "occupied_ops", "empty_ops", "terminal_ops"]
    names_base = ["intercept", "orientation"]
    beta, yhat, resid, rank = _ols(x_full, y)
    beta_b, yhat_b, resid_b, rank_b = _ols(x_base, y)
    vif = _vif(x_full)
    cond = _std_cond(x_full)
    in_r2 = _r2(y, yhat)
    in_rmse = _rmse(y, yhat)
    base_r2 = _r2(y, yhat_b)
    base_rmse = _rmse(y, yhat_b)

    unique_pos = sorted(set(int(p) for p in pos))
    loo_pred = np.full(len(agg_rows), np.nan)
    loo_pred_b = np.full(len(agg_rows), np.nan)
    loo_ok = True
    loo_fail = None
    for held in unique_pos:
        train = pos != held
        test = pos == held
        if int(np.sum(train)) < x_full.shape[1] or int(np.sum(test)) == 0:
            loo_ok = False
            loo_fail = f"insufficient rows holding out position {held}"
            break
        b_tr, _, _, rank_tr = _ols(x_full[train], y[train])
        bb_tr, _, _, _ = _ols(x_base[train], y[train])
        if rank_tr < x_full.shape[1]:
            loo_ok = False
            loo_fail = f"rank-deficient full model holding out position {held}"
            break
        loo_pred[test] = x_full[test] @ b_tr
        loo_pred_b[test] = x_base[test] @ bb_tr
    loo_r2 = _r2(y, loo_pred) if loo_ok and not np.any(np.isnan(loo_pred)) else float("nan")
    loo_rmse = _rmse(y, loo_pred) if loo_ok and not np.any(np.isnan(loo_pred)) else float("nan")
    loo_r2_b = _r2(y, loo_pred_b) if loo_ok and not np.any(np.isnan(loo_pred_b)) else float("nan")
    loo_rmse_b = _rmse(y, loo_pred_b) if loo_ok and not np.any(np.isnan(loo_pred_b)) else float("nan")
    rmse_improve = None
    if loo_ok and loo_rmse_b and loo_rmse_b > 0 and not math.isnan(loo_rmse):
        rmse_improve = 1.0 - (loo_rmse / loo_rmse_b)

    groups: dict[int, list[int]] = defaultdict(list)
    for i, p in enumerate(pos):
        groups[int(p)].append(i)
    pos_keys = list(groups.keys())
    lcg = Lcg(BOOTSTRAP_SEED)
    boot_betas: list[list[float]] = []
    skipped_singular = 0
    for _ in range(BOOTSTRAP_REPLICATES):
        drawn_idx: list[int] = []
        for _k in range(len(pos_keys)):
            p = pos_keys[lcg.randint(len(pos_keys))]
            drawn_idx.extend(groups[p])
        Xb = x_full[drawn_idx]
        yb = y[drawn_idx]
        try:
            bb, _, _, rb = _ols(Xb, yb)
        except np.linalg.LinAlgError:
            skipped_singular += 1
            continue
        if rb < x_full.shape[1]:
            skipped_singular += 1
            continue
        boot_betas.append([float(v) for v in bb])
    coef_ci = {}
    for j, name in enumerate(names_full):
        samples = [row[j] for row in boot_betas]
        lo, hi = percentile_ci(samples) if samples else (float("nan"), float("nan"))
        coef_ci[name] = {"point": float(beta[j]), "ci95": [lo, hi], "n_boot": len(samples)}

    cat_names = ["occupied_ops", "empty_ops", "terminal_ops"]
    slopes_positive = all(coef_ci[n]["point"] > 0 for n in cat_names)
    slopes_ci_above_zero = all(
        (not math.isnan(coef_ci[n]["ci95"][0])) and coef_ci[n]["ci95"][0] > 0 for n in cat_names
    )
    vif_vals = [vif[names_full.index(n)] for n in cat_names + ["orientation"]]
    finite_vif = [v for v in vif_vals if v == v and not math.isinf(v)]
    max_vif = max(finite_vif) if finite_vif else float("nan")
    if any(math.isinf(v) for v in vif if isinstance(v, float)):
        max_vif = float("inf")
    vif_ok = (not math.isnan(max_vif)) and max_vif < VIF_MAX
    cond_ok = (not math.isnan(cond)) and cond < COND_MAX
    loo_r2_ok = loo_ok and (not math.isnan(loo_r2)) and loo_r2 >= LOO_R2_MIN
    rmse_ok = (
        loo_ok
        and rmse_improve is not None
        and (not math.isnan(rmse_improve))
        and rmse_improve >= RMSE_IMPROVE_MIN
    )
    qualify = (
        vif_ok
        and cond_ok
        and slopes_positive
        and slopes_ci_above_zero
        and loo_r2_ok
        and rmse_ok
        and rank == x_full.shape[1]
    )
    reasons = []
    if not vif_ok:
        reasons.append(f"max_vif={max_vif} (need <{VIF_MAX})")
    if not cond_ok:
        reasons.append(f"std_cond={cond} (need <{COND_MAX})")
    if not slopes_positive:
        reasons.append("category_slope_nonpositive")
    if not slopes_ci_above_zero:
        reasons.append("category_slope_ci_not_strictly_above_zero")
    if not loo_r2_ok:
        reasons.append(f"loo_r2={loo_r2} (need >={LOO_R2_MIN}); {loo_fail}")
    if not rmse_ok:
        reasons.append(f"loo_rmse_improve={rmse_improve} (need >={RMSE_IMPROVE_MIN})")
    if rank != x_full.shape[1]:
        reasons.append(f"rank={rank}<{x_full.shape[1]}")

    return {
        "ok": True,
        "n_rows": len(agg_rows),
        "n_positions": len(unique_pos),
        "predictor_names": names_full,
        "baseline_names": names_base,
        "coefficients": {n: float(beta[i]) for i, n in enumerate(names_full)},
        "baseline_coefficients": {n: float(beta_b[i]) for i, n in enumerate(names_base)},
        "coefficient_cluster_ci": coef_ci,
        "vif": {n: vif[i] for i, n in enumerate(names_full)},
        "max_vif": max_vif,
        "standardized_condition_number": cond,
        "rank": rank,
        "baseline_rank": rank_b,
        "in_sample_r2": in_r2,
        "in_sample_rmse": in_rmse,
        "baseline_in_sample_r2": base_r2,
        "baseline_in_sample_rmse": base_rmse,
        "residual": {
            "mean": float(np.mean(resid)),
            "sd": float(np.std(resid, ddof=1)) if len(resid) > 1 else 0.0,
            "min": float(np.min(resid)),
            "max": float(np.max(resid)),
            "baseline_mean": float(np.mean(resid_b)),
            "baseline_sd": float(np.std(resid_b, ddof=1)) if len(resid_b) > 1 else 0.0,
        },
        "loo": {
            "ok": loo_ok,
            "fail_reason": loo_fail,
            "r2": loo_r2,
            "rmse": loo_rmse,
            "baseline_r2": loo_r2_b,
            "baseline_rmse": loo_rmse_b,
            "rmse_relative_improvement": rmse_improve,
        },
        "bootstrap": {
            "seed": BOOTSTRAP_SEED,
            "n_replicates_requested": BOOTSTRAP_REPLICATES,
            "n_replicates_kept": len(boot_betas),
            "skipped_singular": skipped_singular,
            "scheme": "position-cluster resample with replacement; all aggregated rows of drawn positions",
        },
        "gates": {
            "vif_ok": vif_ok,
            "cond_ok": cond_ok,
            "slopes_positive": slopes_positive,
            "slopes_ci_above_zero": slopes_ci_above_zero,
            "loo_r2_ok": loo_r2_ok,
            "rmse_improve_ok": rmse_ok,
            "qualify": qualify,
            "fail_reasons": reasons,
        },
        "aggregated_rows": agg_rows,
    }


def write_md(summary: dict) -> None:
    integ = summary["integrity"]
    tsc = summary.get("tsc", {})
    uncert = summary.get("uncertainty", {})
    aff = summary.get("affinity", {})
    cpuid = summary.get("cpuid", {})
    stop = summary.get("stop", {})
    reg = summary.get("regression", {})
    gates = reg.get("gates", {}) if isinstance(reg, dict) else {}
    coef_ci = reg.get("coefficient_cluster_ci", {}) if isinstance(reg, dict) else {}
    lines = [
        "---",
        "title: M951 frozen coarse scan-line TSC diagnostic replay",
        "audience: agent",
        "agent_load: default",
        "date: 2026-12-07",
        "---",
        "",
        "# M951 frozen coarse scan-line TSC diagnostic replay",
        "",
        "## Decision",
        "",
        f"**{integ.get('attribution_verdict', 'INCOMPLETE')}.** Protocol `{integ.get('protocol_status', 'na')}`; "
        f"perturbation `{integ.get('perturbation_status', 'na')}`; "
        f"regression `{integ.get('regression_status', 'na')}`. "
        f"{integ.get('reason', '')}",
        "",
        "## Protocol",
        "",
        f"- Preregistration: `{PREREG_PATH.name}`.",
        "- Frozen 20 M951 `independent_sampling` mid-bag public turns, seeds `20298091`–`20298110`, same loader as `2026-12-07-m951-tsc-fullop-replay.py`.",
        "- Position-major: 1 ordinary `best_play` warmup then 80 matched pairs per position: TSC line mode `best_play_profiled(split_clock='tsc_lines', split_timers=true)` vs counts-only `best_play_profiled(split_timers=false)`.",
        "- Pair order: blocks of 16, AB then BA repeating (timed-then-counts, then counts-then-timed).",
        "- Isolated release `maxscore-profile` wheel under `%TEMP%`; venv `.pyd` not installed.",
        f"- Isolated `__file__`: `{summary.get('build', {}).get('isolated_init')}`",
        f"- Isolated `.pyd` SHA-256: `{summary.get('build', {}).get('isolated_pyd_sha256')}`",
        f"- Venv `.pyd` before/after: `{summary.get('venv_pyd_sha256_before')}` / `{summary.get('venv_pyd_sha256_after')}` unchanged **{summary.get('venv_pyd_unchanged')}**",
        f"- Prior full-op TSC md preserved: `{FULLOP_MD.name}` exists **{FULLOP_MD.is_file()}**",
        f"- Prior sampled TSC md preserved: `{OLD_TSC_MD.name}` exists **{OLD_TSC_MD.is_file()}**",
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
        "## Parity / ops / lines",
        "",
        f"- Best parity timed: **{summary.get('aggregate_timed_best_parity_ok')}/{summary.get('timed_calls')}**; counts-only: **{summary.get('aggregate_counts_best_parity_ok')}/{summary.get('counts_calls')}**",
        f"- Count parity timed: **{summary.get('aggregate_timed_count_parity_ok')}**; counts-only: **{summary.get('aggregate_counts_count_parity_ok')}**",
        f"- Warmup match timed/counts: **{summary.get('aggregate_timed_warmup_ok')}** / **{summary.get('aggregate_counts_warmup_ok')}**",
        f"- Op-count stable positions: **{summary.get('ops_stable_positions')}** / finished",
        f"- Line identity stable positions: **{summary.get('line_identity_stable_positions')}** / finished",
        f"- Timed clock==tsc_lines: **{summary.get('timed_clock_all_tsc_lines')}**",
        "",
        "## RDTSCP / AUX / dropped",
        "",
        f"- `walk_split_clock` unique (timed): `{tsc.get('clocks')}`",
        f"- `walk_split_unit` unique (timed): `{tsc.get('units')}`",
        f"- `walk_split_tsc_available` timed True: `{tsc.get('available_true')}/{summary.get('timed_calls')}`",
        f"- Engine `tsc_migration_rejected_intervals` sum: **{tsc.get('migration_rejects_sum')}**; timed calls with engine rejects: **{tsc.get('calls_with_migration_rejects')}**",
        f"- Line records with `elapsed_ticks=None` (AUX): **{tsc.get('line_aux_none_sum')}**; calls with any None: **{tsc.get('calls_with_line_aux_none')}**",
        f"- Timed walk_ticks==0: **{tsc.get('walk_ticks_zero_calls')}**",
        f"- Line-sum > parent: **{tsc.get('line_sum_gt_parent_calls')}**",
        f"- Negative line counts: **{tsc.get('negative_count_calls')}**",
        f"- Dropped from parent/line timing ratios: **{summary.get('dropped_tick_calls')}**",
        f"- Kept (positive parent, zero rejects, line-sum ≤ parent, nonnegative counts): **{summary.get('kept_tick_calls')}**",
        "",
        "## Line ticks vs parent ticks (kept timed calls only)",
        "",
        f"- Parent `walk_elapsed_ticks` sum: **{summary.get('kept_walk_elapsed_ticks_sum')}**",
        f"- Line-tick sum: **{summary.get('kept_line_ticks_sum')}** (ratio **{summary.get('kept_line_over_walk_ratio')}**)",
        f"- Residual parent−lines: **{summary.get('kept_residual_ticks_sum')}**",
        "",
        "## Matched timed vs counts-only walk_elapsed_ns",
        "",
        f"- Timed walk_elapsed_ns sum: **{summary.get('timed_walk_elapsed_ns_sum')}**",
        f"- Counts-only walk_elapsed_ns sum: **{summary.get('counts_walk_elapsed_ns_sum')}**",
        f"- Overhead (timed−counts) sum ns: **{summary.get('walk_ns_overhead_sum')}**",
        f"- Overhead ratio timed/counts: **{summary.get('walk_ns_overhead_ratio')}**",
        f"- Paired bootstrap 95% CI (seed {BOOTSTRAP_SEED}): **{uncert.get('walk_ns_ratio_ci')}**",
        f"- Perturbation gate CI in [{PERTURB_CI_LO}, {PERTURB_CI_HI}]: **{integ.get('perturbation_status')}**",
        "",
        "## Regression (position × orientation × lane means)",
        "",
        f"- Aggregated rows: **{reg.get('n_rows')}** from **{reg.get('n_positions')}** positions",
        f"- Model: `line_ticks ~ intercept + orientation + occupied_ops + empty_ops + terminal_ops`",
        f"- Standardized design condition number: **{reg.get('standardized_condition_number')}** (need < {COND_MAX})",
        f"- Max VIF (non-intercept): **{reg.get('max_vif')}** (need < {VIF_MAX})",
        f"- In-sample R² / RMSE: **{reg.get('in_sample_r2')}** / **{reg.get('in_sample_rmse')}**",
        f"- Orientation-only in-sample R² / RMSE: **{reg.get('baseline_in_sample_r2')}** / **{reg.get('baseline_in_sample_rmse')}**",
        f"- LOO R² / RMSE: **{reg.get('loo', {}).get('r2')}** / **{reg.get('loo', {}).get('rmse')}** (need R² ≥ {LOO_R2_MIN})",
        f"- LOO orientation-only R² / RMSE: **{reg.get('loo', {}).get('baseline_r2')}** / **{reg.get('loo', {}).get('baseline_rmse')}**",
        f"- LOO RMSE relative improvement: **{reg.get('loo', {}).get('rmse_relative_improvement')}** (need ≥ {RMSE_IMPROVE_MIN})",
        f"- Residual mean/sd/min/max: **{reg.get('residual', {}).get('mean')}** / **{reg.get('residual', {}).get('sd')}** / **{reg.get('residual', {}).get('min')}** / **{reg.get('residual', {}).get('max')}**",
        f"- Cluster bootstrap kept/requested: **{reg.get('bootstrap', {}).get('n_replicates_kept')}**/{BOOTSTRAP_REPLICATES}; skipped singular **{reg.get('bootstrap', {}).get('skipped_singular')}**",
        f"- Regression qualify: **{gates.get('qualify')}**. Fail reasons: `{gates.get('fail_reasons')}`",
        "",
        "| Coefficient | Point | Cluster 95% CI | VIF |",
        "| --- | ---: | --- | ---: |",
    ]
    vif_map = reg.get("vif", {}) if isinstance(reg, dict) else {}
    for name in reg.get("predictor_names", []) if isinstance(reg, dict) else []:
        ci = coef_ci.get(name, {})
        lines.append(
            f"| {name} | {ci.get('point')} | {ci.get('ci95')} | {vif_map.get(name)} |"
        )
    lines.extend(
        [
            "",
            "## Uncertainty (perturbation)",
            "",
            f"- Walk-ns overhead ratio point: **{uncert.get('walk_ns_ratio_point')}**; pair-bootstrap 95% CI **{uncert.get('walk_ns_ratio_ci')}**; n_boot **{uncert.get('n_boot')}**; seed **{uncert.get('seed')}**.",
            f"- Position-cluster walk-ns ratio 95% CI: **{uncert.get('position_block_walk_ns_ratio_ci')}**",
            f"- Kept line/walk ticks point: **{summary.get('kept_line_over_walk_ratio')}**; position-cluster 95% CI **{uncert.get('line_over_walk_ci')}**",
            "",
            "## Per position",
            "",
            "| pos | seed | kept | dropped | line/walk | walk_ns ratio | ops_stable | line_id_stable | parity T/C | rejects |",
            "| ---:| ---:| ---:| ---:| ---:| ---:| --- | --- | --- | ---:|",
        ]
    )
    for row in summary.get("per_position", []):
        lines.append(
            f"| {row['position_index']} | {row['trace_seed']} | {row['kept']}/{row['n_timed']} | "
            f"{row['dropped']} | {row['line_over_walk']} | {row['walk_ns_overhead_ratio']} | "
            f"{row['ops_stable']} | {row['line_identity_stable']} | "
            f"{row['timed_best_parity_ok']}/{row['counts_best_parity_ok']} | "
            f"{row['migration_rejects']} |"
        )
    drop_rows = summary.get("rejected_calls", [])
    lines.extend(
        [
            "",
            "## Rejected / dropped timed calls",
            "",
            f"- Count: **{len(drop_rows)}**. Raw rows retained in JSON `timed_records` and `rejected_calls`.",
        ]
    )
    if drop_rows:
        lines.append("")
        lines.append("| pos | pair | reason | parent_ticks | line_sum | aux_none | engine_rejects |")
        lines.append("| ---:| ---:| --- | ---:| ---:| ---:| ---:|")
        for row in drop_rows[:50]:
            lines.append(
                f"| {row.get('position_index')} | {row.get('pair_index_in_position')} | "
                f"{row.get('drop_reason')} | {row.get('walk_elapsed_ticks')} | "
                f"{row.get('line_ticks_sum')} | {row.get('line_aux_rejects')} | "
                f"{row.get('tsc_migration_rejected_intervals')} |"
            )
        if len(drop_rows) > 50:
            lines.append(f"- … {len(drop_rows) - 50} more in JSON.")
    else:
        lines.append("- None.")
    lines.extend(
        [
            "",
            "## Scope",
            "",
            "- Diagnostic only. No game, Macondo, benchmark, official seed, Moves/Sec, Win Rate, or default change.",
            "- If protocol, perturbation, or regression fails: attribution **NO-GO**; do not tune the model or choose an optimization from these data.",
            f"- Raw JSON: `{OUT_JSON.name}`. Harness: `{HARNESS_PATH.name}`.",
            "",
        ]
    )
    OUT_MD.write_text("\n".join(lines), encoding="utf-8")


def dump_partial(summary: dict) -> None:
    OUT_JSON.write_text(json.dumps(jsonable(summary), indent=2) + "\n", encoding="utf-8")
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
    clocks = sorted({str(c.get("walk_split_clock")) for c in timed_calls}) if timed_calls else []
    units = sorted({str(c.get("walk_split_unit")) for c in timed_calls}) if timed_calls else []
    available_true = sum(1 for c in timed_calls if c.get("walk_split_tsc_available"))
    migration_sum = sum(int(c.get("tsc_migration_rejected_intervals") or 0) for c in timed_calls)
    calls_with_rejects = sum(
        1 for c in timed_calls if int(c.get("tsc_migration_rejected_intervals") or 0) > 0
    )
    line_aux_sum = sum(int(c.get("line_aux_rejects") or 0) for c in timed_calls)
    calls_line_aux = sum(1 for c in timed_calls if int(c.get("line_aux_rejects") or 0) > 0)
    line_gt = sum(1 for c in timed_calls if c.get("line_ticks_sum") is not None and int(c.get("walk_elapsed_ticks") or 0) > 0 and c["line_ticks_sum"] > int(c["walk_elapsed_ticks"]))
    neg_counts = sum(1 for c in timed_calls if not c.get("line_counts_nonnegative", True))
    timed_best = sum(1 for c in timed_calls if c.get("best_parity_ok"))
    timed_count = sum(1 for c in timed_calls if c.get("count_parity_ok"))
    timed_warm = sum(1 for c in timed_calls if c.get("warmup_match_ok"))
    counts_best = sum(1 for c in counts_calls if c.get("best_parity_ok"))
    counts_count = sum(1 for c in counts_calls if c.get("count_parity_ok"))
    counts_warm = sum(1 for c in counts_calls if c.get("warmup_match_ok"))
    ops_stable_n = sum(1 for r in per_pos_ops if r.get("ops_stable"))
    line_id_n = sum(1 for r in per_pos_ops if r.get("line_identity_stable"))
    venv_unchanged = (
        venv_sha_before == venv_sha_after == build.get("venv_sha_after_build", venv_sha_before)
        if build
        else venv_sha_before == venv_sha_after
    )

    walk_sum = sum(int(c["walk_elapsed_ticks"]) for c in kept)
    line_sum = sum(int(c["line_ticks_sum"]) for c in kept if c["line_ticks_sum"] is not None)
    residual_sum = walk_sum - line_sum
    clock_ok = clocks == ["tsc_lines"] if timed_calls else False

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
        e = sum(int(c["line_ticks_sum"]) for c in tkept if c["line_ticks_sum"] is not None)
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
                "line_ticks_sum_kept": e,
                "line_over_walk": (e / w) if w else None,
                "walk_ns_overhead_ratio": (tns / cns) if cns else None,
                "ops_stable": per_pos_ops[pos_i]["ops_stable"] if pos_i < len(per_pos_ops) else None,
                "line_identity_stable": per_pos_ops[pos_i].get("line_identity_stable") if pos_i < len(per_pos_ops) else None,
                "timed_best_parity_ok": sum(1 for c in tsub if c["best_parity_ok"]),
                "counts_best_parity_ok": sum(1 for c in csub if c["best_parity_ok"]),
                "migration_rejects": sum(int(c.get("tsc_migration_rejected_intervals") or 0) for c in tsub),
            }
        )

    walk_ns_ci = (float("nan"), float("nan"))
    pos_ns_ci = (float("nan"), float("nan"))
    line_ratio_ci = (float("nan"), float("nan"))
    if pairs:
        lcg = Lcg(BOOTSTRAP_SEED)
        ns_reps = []
        n_pairs = len(pairs)
        for _ in range(BOOTSTRAP_REPLICATES):
            tsum = 0
            csum = 0
            for _k in range(n_pairs):
                p = pairs[lcg.randint(n_pairs)]
                tsum += p["timed_walk_elapsed_ns"]
                csum += p["counts_walk_elapsed_ns"]
            ns_reps.append((tsum / csum) if csum else float("nan"))
        walk_ns_ci = percentile_ci(ns_reps)

        cells: dict[int, list[int]] = defaultdict(list)
        for i, p in enumerate(pairs):
            cells[int(p["position_index"])].append(i)
        pos_keys = list(cells.keys())
        lcg2 = Lcg(BOOTSTRAP_SEED)
        pos_ns_reps = []
        if pos_keys:
            for _ in range(BOOTSTRAP_REPLICATES):
                tsum = 0
                csum = 0
                for _k in range(len(pos_keys)):
                    pk = pos_keys[lcg2.randint(len(pos_keys))]
                    for idx in cells[pk]:
                        tsum += pairs[idx]["timed_walk_elapsed_ns"]
                        csum += pairs[idx]["counts_walk_elapsed_ns"]
                pos_ns_reps.append((tsum / csum) if csum else float("nan"))
            pos_ns_ci = percentile_ci(pos_ns_reps)

    if kept and walk_sum:
        cells_k: dict[int, list[int]] = defaultdict(list)
        for i, c in enumerate(kept):
            cells_k[int(c["position_index"])].append(i)
        keys = list(cells_k.keys())
        lcg3 = Lcg(BOOTSTRAP_SEED)
        reps = []
        for _ in range(BOOTSTRAP_REPLICATES):
            w = 0
            e = 0
            for _k in range(len(keys)):
                pk = keys[lcg3.randint(len(keys))]
                for idx in cells_k[pk]:
                    w += int(kept[idx]["walk_elapsed_ticks"])
                    e += int(kept[idx]["line_ticks_sum"] or 0)
            reps.append((e / w) if w else float("nan"))
        line_ratio_ci = percentile_ci(reps)

    regression: dict = {"ok": False, "reason": "insufficient kept calls"}
    try:
        if kept:
            agg = aggregate_line_means(kept)
            regression = fit_regression(agg)
    except Exception as exc:
        regression = {"ok": False, "reason": f"{type(exc).__name__}: {exc}"}

    expected_timed = POSITION_COUNT * PAIRS_PER_POSITION
    complete = status == "ok" and timed_n == expected_timed and counts_n == expected_timed
    tsc_ok = (
        complete
        and clocks == ["tsc_lines"]
        and units == ["tsc_ticks"]
        and available_true == timed_n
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
        and line_id_n == POSITION_COUNT
        and venv_unchanged
        and tsc_ok
        and affinity.get("restored") is True
        and all(c.get("line_counts_nonnegative") for c in timed_calls)
    )
    kept_ok = complete and len(dropped) == 0 and walk_sum > 0 and all(
        c.get("kept_for_tick_sum") for c in timed_calls
    )
    ci_lo, ci_hi = walk_ns_ci
    perturb_ok = (
        complete
        and overhead_ratio is not None
        and not math.isnan(ci_lo)
        and not math.isnan(ci_hi)
        and ci_lo >= PERTURB_CI_LO
        and ci_hi <= PERTURB_CI_HI
    )
    reg_qualify = bool(regression.get("ok") and regression.get("gates", {}).get("qualify"))
    if not complete:
        verdict = "STOPPED_INCOMPLETE" if status != "ok" else "PROTOCOL_FAIL"
        protocol_status = "FAIL"
        perturb_status = "na"
        reg_status = "na"
    else:
        protocol_status = "PASS" if protocol_ok and kept_ok else "FAIL"
        perturb_status = "PASS" if perturb_ok else "FAIL"
        reg_status = "PASS" if reg_qualify else "FAIL"
        if protocol_status == "PASS" and perturb_status == "PASS" and reg_status == "PASS":
            verdict = "ATTRIBUTION_GO"
        else:
            verdict = "ATTRIBUTION_NO_GO"
    reason = (
        f"status={status}; timed={timed_n}/{expected_timed}; counts={counts_n}/{expected_timed}; "
        f"best_parity_t={timed_best}/{timed_n}; best_parity_c={counts_best}/{counts_n}; "
        f"ops_stable={ops_stable_n}; line_id_stable={line_id_n}; kept={len(kept)}; dropped={len(dropped)}; "
        f"venv_unchanged={venv_unchanged}; clock={clocks}; unit={units}; "
        f"tsc_available={available_true}/{timed_n}; cpuid_rdtscp={cpuid.get('rdtscp_edx_bit27')}; "
        f"migration_rejects={migration_sum}; line_aux_none={line_aux_sum}; "
        f"line/walk_kept={(line_sum / walk_sum) if walk_sum else None}; "
        f"walk_ns_overhead_ratio={overhead_ratio}; walk_ns_ci={list(walk_ns_ci)}; "
        f"affinity_restored={affinity.get('restored')}; regression_qualify={reg_qualify}"
    )
    rejected_calls = [
        {
            "position_index": c["position_index"],
            "pair_index_in_position": c["pair_index_in_position"],
            "trace_seed": c.get("trace_seed"),
            "drop_reason": c.get("drop_reason"),
            "walk_elapsed_ticks": c.get("walk_elapsed_ticks"),
            "line_ticks_sum": c.get("line_ticks_sum"),
            "line_aux_rejects": c.get("line_aux_rejects"),
            "tsc_migration_rejected_intervals": c.get("tsc_migration_rejected_intervals"),
            "n_lines": c.get("n_lines"),
        }
        for c in dropped
    ]
    return {
        "status": status,
        "diagnostic_rng_seed": DIAGNOSTIC_RNG_SEED,
        "started_utc": datetime.now(timezone.utc).isoformat(),
        "integrity": {
            "protocol_status": protocol_status,
            "perturbation_status": perturb_status,
            "regression_status": reg_status,
            "attribution_verdict": verdict,
            "reason": reason,
            "kept_calls_ok": kept_ok,
        },
        "stop": stop,
        "workload_protocol": {
            "source": "2026-12-07-m951-tsc-fullop-replay.py loader + tsc_lines AB/BA blocks",
            "preregistration": str(PREREG_PATH),
            "api_timed": "best_play_profiled(split_clock='tsc_lines', split_timers=true)",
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
        "line_identity_stable_positions": line_id_n,
        "timed_clock_all_tsc_lines": clock_ok,
        "kept_tick_calls": len(kept),
        "dropped_tick_calls": len(dropped),
        "kept_walk_elapsed_ticks_sum": walk_sum,
        "kept_line_ticks_sum": line_sum,
        "kept_residual_ticks_sum": residual_sum,
        "kept_line_over_walk_ratio": (line_sum / walk_sum) if walk_sum else None,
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
            "line_aux_none_sum": line_aux_sum,
            "calls_with_line_aux_none": calls_line_aux,
            "walk_ticks_zero_calls": sum(1 for c in timed_calls if int(c.get("walk_elapsed_ticks") or 0) == 0),
            "line_sum_gt_parent_calls": line_gt,
            "negative_count_calls": neg_counts,
            "phases": sorted({int(c.get("walk_split_sample_phase") or 0) for c in timed_calls}),
        },
        "uncertainty": {
            "scheme": "pair nonparametric bootstrap on matched walk_elapsed_ns; position-cluster secondary",
            "seed": BOOTSTRAP_SEED,
            "n_boot": BOOTSTRAP_REPLICATES,
            "walk_ns_ratio_point": overhead_ratio,
            "walk_ns_ratio_ci": list(walk_ns_ci),
            "position_block_walk_ns_ratio_ci": list(pos_ns_ci),
            "line_over_walk_point": (line_sum / walk_sum) if walk_sum else None,
            "line_over_walk_ci": list(line_ratio_ci),
            "perturbation_ci_window": [PERTURB_CI_LO, PERTURB_CI_HI],
        },
        "regression": regression,
        "per_position": per_position,
        "positions_meta": meta,
        "rejected_calls": rejected_calls,
        "pairs": pairs,
        "timed_records": timed_calls,
        "counts_records": counts_calls,
        "fullop_artifacts_preserved": FULLOP_MD.is_file(),
        "old_tsc_artifacts_preserved": OLD_TSC_MD.is_file(),
    }


def main() -> int:
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    work = Path(os.environ["TEMP"]) / f"m951_tsc_lines_replay_{stamp}"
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
            line_ids = []
            for pair_i in range(PAIRS_PER_POSITION):
                run_timed_first = timed_first(pair_i)

                def run_timed():
                    return native.best_play_profiled(
                        board, rack, masks, split_timers=True, split_clock="tsc_lines"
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
                            "probe_clock": tp.get("walk_split_clock"),
                            "probe_n_lines": len(tp.get("walk_line_profiles") or []),
                            "probe_walk_ticks": tp.get("walk_elapsed_ticks"),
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
                                "clock": stop["probe_clock"],
                                "n_lines": stop["probe_n_lines"],
                                "walk_ticks": stop["probe_walk_ticks"],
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
                            f"tsc_lines first pair too expensive: first_timed_s={timed_s:.6f} "
                            f"(max {MAX_FIRST_TIMED_S}), projected_loop_s={projected:.3f} "
                            f"(max {MAX_PROJECTED_LOOP_S})"
                        )
                t_rec = extract_call(
                    tp,
                    position_index=pos_i,
                    pair_index_in_position=pair_i,
                    global_pair_index=len(pairs),
                    trace_seed=meta[pos_i]["trace_seed"],
                    mode="timed_tsc_lines",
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
                        int(t_rec.get("occupied_child_lookup_ops") or 0),
                        int(t_rec.get("empty_cell_process_ops") or 0),
                        int(t_rec.get("terminal_record_prologue_ops") or 0),
                        int(c_rec.get("occupied_child_lookup_ops") or 0),
                        int(c_rec.get("empty_cell_process_ops") or 0),
                        int(c_rec.get("terminal_record_prologue_ops") or 0),
                    )
                )
                line_ids.append(
                    tuple(
                        (ln["horizontal"], ln["fixed_lane"], ln["occupied_ops"], ln["empty_ops"], ln["terminal_ops"])
                        for ln in t_rec["walk_line_profiles"]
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
                            "line_identity_stable": len(set(line_ids)) == 1,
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
                    "line_identity_stable": len(set(line_ids)) == 1,
                    "n_line_id_unique": len(set(line_ids)),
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
                        "line_identity_stable": per_pos_ops[-1]["line_identity_stable"],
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
                    "perturbation": summary["integrity"]["perturbation_status"],
                    "regression": summary["integrity"]["regression_status"],
                    "json": str(OUT_JSON),
                    "md": str(OUT_MD),
                    "venv_unchanged": summary["venv_pyd_unchanged"],
                    "kept": summary["kept_tick_calls"],
                    "dropped": summary["dropped_tick_calls"],
                    "line_over_walk": summary["kept_line_over_walk_ratio"],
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
