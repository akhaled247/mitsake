"""Frozen M925 paired test of stack-backed static-equity rack leaves."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import platform
import shutil
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import psutil

REPO = Path(__file__).resolve().parents[2]
PACKAGE = REPO / "mitsake"
sys.path.insert(0, str(PACKAGE))
EXP = REPO / "ai-vault-scrabble/AI_Vault/experiments"
OUT = EXP / "M-925"
DATA = OUT / "data"
FREEZE = OUT / "source_freeze.json"
PREFLIGHT = OUT / "preflight.json"
PROGRESS = OUT / "progress.jsonl"
PREREG = EXP / "M-925_equity_stack_timing_preregistration.md"
RESERVATION = EXP / "M-925_seed_reservation.json"
MASTER_SEED = EXP / "M-925_master_seed.txt"
SEEDS = list(range(20297911, 20298011))
ARMS = ("baseline", "treatment")
PANEL = PACKAGE / "scripts/ex043_macondo_panel.py"
MACONDO = REPO / ".tools/macondo-v0.13.9"
HELPER = REPO / ".tools/macondo-cgp-bot-linux"
KLV2 = MACONDO / "data/lexica/gaddag/NWL23.klv2"
LEXICON = PACKAGE / "lexicons/nwl23.txt"
BASELINE_SO = REPO / ".tools/m924-baseline/scrabble_native.cpython-312-x86_64-linux-gnu.so"
TREATMENT_SO = REPO / ".tools/m924-treatment/scrabble_native.cpython-312-x86_64-linux-gnu.so"
INSTALLED_SO = REPO / ".venv/lib/python3.12/site-packages/scrabble_native/scrabble_native.cpython-312-x86_64-linux-gnu.so"
WORD_COUNT = 196_601
MAX_ARM_SECONDS = 36_000
MAX_TOTAL_SECONDS = 57_600

SOURCE_FILES = (
    "mitsake/scrabble_native/src/evaluate.rs",
    "mitsake/scrabble_native/src/rules.rs",
    "mitsake/scrabble_native/src/klv2.rs",
    "mitsake/scrabble_native/src/lib.rs",
    "mitsake/scrabble_native/src/search.rs",
    "mitsake/scrabble_native/Cargo.toml",
    "mitsake/scrabble_native/Cargo.lock",
    "mitsake/pyproject.toml",
    "mitsake/scripts/ex043_macondo_panel.py",
    "mitsake/scripts/m925_equity_stack_timing_replication.py",
    "ai-vault-scrabble/AI_Vault/experiments/M-925_equity_stack_timing_preregistration.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-925_seed_reservation.json",
    "ai-vault-scrabble/AI_Vault/experiments/M-925_master_seed.txt",
    "ai-vault-scrabble/AI_Vault/experiments/M-924_seed_reservation.json",
    "ai-vault-scrabble/AI_Vault/experiments/M-924/progress.jsonl",
    "docs/plan/benchmark-seeds.md",
)


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def source_payload() -> dict:
    paths = [REPO / p for p in SOURCE_FILES]
    paths += [BASELINE_SO, TREATMENT_SO, LEXICON, KLV2,
              MACONDO / "macondo", HELPER]
    missing = [str(p) for p in paths if not p.is_file()]
    if missing:
        raise RuntimeError(f"missing frozen input(s): {missing}")
    from scrabble_engine.benchmark_seeds import validate_panel_seeds
    err = validate_panel_seeds(SEEDS[0], len(SEEDS))
    if err:
        raise RuntimeError(err)
    for reservation_path in EXP.glob("M-*seed_reservation.json"):
        if reservation_path == RESERVATION:
            continue
        try:
            reserved = json.loads(reservation_path.read_text(encoding="utf-8-sig"))
        except (OSError, json.JSONDecodeError):
            continue
        used = set(reserved.get("cluster_seeds", [])) | set(reserved.get("seeds", []))
        used |= set(reserved.get("invoked_seeds", []))
        if set(SEEDS) & used:
            raise RuntimeError(f"M925 seed collision with {reservation_path.name}")
    ledger = (REPO / "docs/plan/benchmark-seeds.md").read_bytes().decode("utf-8", errors="replace")
    if any(str(seed) in ledger.split("## M925", 1)[0] for seed in SEEDS):
        raise RuntimeError("M925 seed collision in prior benchmark ledger")
    master_seed = MASTER_SEED.read_text().strip()
    if len(master_seed) != 64 or any(ch not in "0123456789abcdefABCDEF" for ch in master_seed):
        raise RuntimeError("M925 master seed must be exactly 64 hexadecimal characters")
    if sha(BASELINE_SO) != "67aa0531d46cd5e04f795dde75e5b302ccb6ef6ebc7d3943e6fdf558d9d1a395":
        raise RuntimeError("M925 baseline extension hash changed")
    if sha(TREATMENT_SO) != "8bd3ee56cd46e98e3b520050dbf44bd029d1ee022274e63087117987bdab7c1c":
        raise RuntimeError("M925 treatment extension hash changed")
    import psutil as _psutil
    return {
        "experiment_id": "M-925-equity-stack-leave-timing",
        "git_head": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=REPO, text=True).strip(),
        "files_sha256": {str(p.relative_to(REPO)): sha(p) for p in paths},
        "runtime": {"python": sys.version, "platform": platform.platform(),
                    "machine": platform.machine(), "logical_cpus": _psutil.cpu_count(),
                    "physical_cpus": _psutil.cpu_count(logical=False),
                    "memory_bytes": _psutil.virtual_memory().total},
        "lexicon_words": WORD_COUNT,
        "baseline_extension_sha256": sha(BASELINE_SO),
        "treatment_extension_sha256": sha(TREATMENT_SO),
        "seeds": SEEDS,
        "arms": {"baseline": "pre-change binary", "treatment": "stack-backed leave binary"},
        "threads": {"native": 4, "macondo": 4},
        "limits_seconds": {"arm": MAX_ARM_SECONDS, "total": MAX_TOTAL_SECONDS},
        "preregistration_sha256": sha(PREREG),
        "master_seed_sha256": hashlib.sha256(MASTER_SEED.read_bytes()).hexdigest(),
    }


def freeze() -> None:
    reservation = json.loads(RESERVATION.read_text())
    if reservation.get("status") != "RESERVED_NOT_INVOKED" or FREEZE.exists():
        raise RuntimeError("reservation must be unused and source freeze absent")
    OUT.mkdir(parents=True, exist_ok=True)
    FREEZE.write_text(json.dumps(source_payload(), indent=2) + "\n")


def check_freeze() -> dict:
    frozen = json.loads(FREEZE.read_text())
    if frozen != source_payload():
        raise RuntimeError("frozen source, binary, protocol, assets, or runtime changed")
    return frozen


def preflight() -> dict:
    check_freeze()
    from scrabble_engine.lexicon import get_cached_lexicon
    words = get_cached_lexicon(str(LEXICON))
    if len(words) != WORD_COUNT:
        raise RuntimeError(f"unexpected NWL23 lexicon word count: {len(words)}")
    if not INSTALLED_SO.is_file():
        raise RuntimeError(f"installed extension missing: {INSTALLED_SO}")
    prior = json.loads((EXP / "M-924_seed_reservation.json").read_text())
    prior_records = [json.loads(s) for s in (EXP / "M-924/progress.jsonl").read_text().splitlines() if s]
    if (prior.get("status") != "RETIRED_STOP" or prior.get("outcome_analysis_performed") is not False
            or len(prior_records) != 1 or prior_records[0].get("status") != "INTEGRITY_STOP"):
        raise RuntimeError("M924 must remain retired without outcome analysis")
    return {"experiment_id": "M-925", "preflight_pass": True,
            "games_invoked": 0, "lexicon": "NWL23", "word_count": len(words),
            "baseline_sha256": sha(BASELINE_SO), "treatment_sha256": sha(TREATMENT_SO),
            "freeze_sha256": sha(FREEZE)}


def command(seed: int, arm: str, folder: Path) -> tuple[list[str], dict[str, str]]:
    arm_dir = folder / arm
    cmd = [sys.executable, str(PANEL), "--base-seed", str(seed), "--games", "1",
           "--macondo-dir", str(MACONDO), "--macondo-opponent", "macondo-simming",
           "--experiment-id", f"M-925-{arm}", "--search-candidates", "12",
           "--search-trials", "8", "--search-depth2-allocator", "uniform",
           "--search-rollout-depth", "2", "--search-rollout-depth-ms-cap", "6000",
           "--search-candidate-pool", "equity_score_union", "--search-depth2-objective", "spread",
           "--search-exact-endgame-tile-threshold", "6", "--search-warmup-native",
           "--search-decision-diagnostics", "--include-search-rack-in-turns",
           "--include-search-public-views-in-turns", "--json-out", str(arm_dir / "panel.json"),
           "--turn-jsonl-out", str(arm_dir / "turns.jsonl"), "--search-parallel-rollouts"]
    env = os.environ.copy()
    env.update({"SCRABBLE_ENGINE": "rust", "MACONDO_CGP_BOT_EXE": str(HELPER),
                "MACONDO_CGP_BOT_TIMEOUT_SIM": "600", "MACONDO_BOT_SIM_THREADS": "4",
                "MACONDO_BOT_MASTER_SEED": MASTER_SEED.read_text().strip(),
                "MITSAKE_NWL23_KLV2_PATH": str(KLV2), "GOMAXPROCS": "4",
                "MITSAKE_SEARCH_PARALLEL_WORKERS": "4",
                "EX043_OPPONENT_VERSION": "Macondo-v0.13.9-SIMMING_BOT-Linux-CGP-M925",
                "MITSAKE_MACONDO_HELPER_TRACE_JSONL": str(arm_dir / "helper_trace.jsonl")})
    for name in ("MACONDO_BOT_SEED", "MACONDO_BOT_DECISION_TIMEOUT_SEC",
                 "MITSAKE_MACONDO_HELPER_CPU_LIMIT_SEC"):
        env.pop(name, None)
    return cmd, env


def _search_signature(turns: list[dict]) -> list[dict]:
    signature = []
    for row in turns:
        if row.get("agent_id") != "search":
            continue
        trace = row.get("search_decision_diagnostics") or {}
        view = row.get("public_view_before") or {}
        if sorted(view.get("rack", [])) != sorted(row.get("acting_rack_before", "")):
            raise ValueError("public rack and acting rack differ")
        schema = trace.get("schema")
        roots = []
        if schema == "native-depth2-root-work-v1":
            candidates = trace.get("candidates", [])
            if int(trace.get("candidate_count", -1)) != len(candidates):
                raise ValueError("root candidate count mismatch")
            if any(c.get("observed_trials") != 8 for c in candidates):
                raise ValueError("candidate trial count mismatch")
            if any(not isinstance(c.get("mean_utility"), (int, float))
                   or not math.isfinite(c["mean_utility"]) for c in candidates):
                raise ValueError("candidate utility missing or nonfinite")
            roots = [c.get("root_id") for c in candidates]
        elif schema != "exact-endgame-decision-v1":
            raise ValueError(f"unexpected search trace schema: {schema}")
        signature.append({"view": view, "rack": row.get("acting_rack_before"),
                          "roots": roots, "move": row.get("move_notation")})
    return signature


def run_arm(seed: int, arm: str, folder: Path, started: float, arm_elapsed: float) -> dict:
    arm_dir = folder / arm
    arm_dir.mkdir(parents=True, exist_ok=False)
    binary = BASELINE_SO if arm == "baseline" else TREATMENT_SO
    shutil.copy2(binary, INSTALLED_SO)
    if sha(INSTALLED_SO) != sha(binary):
        raise RuntimeError(f"could not install frozen {arm} extension")
    cmd, env = command(seed, arm, folder)
    (arm_dir / "command.json").write_text(json.dumps({"argv": cmd, "seed": seed,
        "arm": arm, "cwd": str(PACKAGE), "binary_sha256": sha(binary),
        "freeze_sha256": sha(FREEZE)}, indent=2) + "\n")
    arm_start = time.monotonic()
    timed_out = False
    panel_cpu = 0.0
    with (arm_dir / "stdout.log").open("w") as out, (arm_dir / "stderr.log").open("w") as err:
        proc = subprocess.Popen(cmd, cwd=PACKAGE, env=env, stdout=out, stderr=err)
        parent = psutil.Process(proc.pid)
        while proc.poll() is None:
            try:
                times = parent.cpu_times()
                panel_cpu = max(panel_cpu, times.user + times.system)
            except psutil.Error:
                pass
            if arm_elapsed + time.monotonic() - arm_start > MAX_ARM_SECONDS or time.monotonic() - started > MAX_TOTAL_SECONDS:
                timed_out = True
                for child in parent.children(recursive=True):
                    try: child.kill()
                    except psutil.Error: pass
                proc.kill()
                break
            time.sleep(.2)
        rc = proc.wait()
        try:
            times = parent.cpu_times()
            panel_cpu = max(panel_cpu, times.user + times.system)
        except psutil.Error:
            pass
    elapsed = time.monotonic() - arm_start
    (arm_dir / "process_record.json").write_text(json.dumps({"return_code": rc,
        "timed_out": timed_out, "elapsed_seconds": elapsed,
        "arm_limit_seconds": MAX_ARM_SECONDS, "panel_process_cpu_seconds": panel_cpu}, indent=2) + "\n")
    panel = json.loads((arm_dir / "panel.json").read_text()) if (arm_dir / "panel.json").exists() else {}
    turns = [json.loads(s) for s in (arm_dir / "turns.jsonl").read_text().splitlines() if s] if (arm_dir / "turns.jsonl").exists() else []
    helpers = [json.loads(s) for s in (arm_dir / "helper_trace.jsonl").read_text().splitlines() if s] if (arm_dir / "helper_trace.jsonl").exists() else []
    games = panel.get("games_detail", [])
    search_turns = [r for r in turns if r.get("agent_id") == "search"]
    macondo_turns = sum(r.get("agent_id") == "macondo-simming" for r in turns)
    good = (rc == 0 and not timed_out and panel.get("experiment_id") == f"M-925-{arm}"
        and panel.get("seed") == seed and panel.get("lexicon", "").lower() == "nwl23"
        and panel.get("opponent_bot") == "macondo-simming"
        and panel.get("opponent_version") == "Macondo-v0.13.9-SIMMING_BOT-Linux-CGP-M925"
        and panel.get("agent_a") == "search" and panel.get("agent_b") == "macondo"
        and panel.get("games") == 1 and panel.get("scheduled_games") == 1
        and panel.get("truncated_games") == 0 and len(games) == 1
        and panel.get("candidates") == 12 and panel.get("trials") == 8
        and panel.get("search_rollout_depth") == 2
        and panel.get("search_rollout_depth_ms_cap") == 6000.0
        and panel.get("search_candidate_pool") == "equity_score_union"
        and panel.get("search_parallel_rollouts") is True
        and panel.get("search_adaptive_late_game_depth") is False
        and games[0].get("seed") == seed and not games[0].get("truncated")
        and games[0].get("end_reason") != "turn_limit" and len(search_turns) > 0
        and len(helpers) == macondo_turns
        and all(t.get("returncode") == 0 and not t.get("timed_out")
                and not t.get("cpu_limit_fired") for t in helpers))
    signature = []
    try:
        signature = _search_signature(search_turns)
    except (ValueError, TypeError, KeyError):
        good = False
    observed_trials = sum(c.get("observed_trials", 0)
                         for r in search_turns
                         for c in ((r.get("search_decision_diagnostics") or {}).get("candidates") or []))
    if games:
        game = games[0]
        if observed_trials != game.get("depth2_trials_full", -1):
            good = False
        if game.get("depth2_trials_fallback_depth1", -1) != 0 or game.get("depth2_cap_hits", -1) != 0:
            good = False
        if not signature:
            good = False
    return {"integrity_pass": bool(good), "signature": signature,
            "search_turns": len(search_turns), "turns": len(turns),
            "helper_calls": len(helpers), "observed_root_visits": observed_trials,
            "elapsed_seconds": elapsed}


def execute() -> dict:
    check_freeze()
    if json.loads(PREFLIGHT.read_text()).get("preflight_pass") is not True:
        raise RuntimeError("M925 preflight missing/failed")
    reservation = json.loads(RESERVATION.read_text())
    if reservation.get("status") != "RESERVED_NOT_INVOKED" or reservation.get("cluster_seeds") != SEEDS:
        raise RuntimeError("M925 reservation is not untouched")
    if DATA.exists() or PROGRESS.exists():
        raise RuntimeError("refusing to overwrite M925 data")
    DATA.mkdir(parents=True)
    reservation.update({"status": "IN_PROGRESS", "invoked_seeds": [],
                        "started_at_utc": datetime.now(timezone.utc).isoformat()})
    RESERVATION.write_text(json.dumps(reservation, indent=2) + "\n")
    started = time.monotonic()
    valid, invoked = [], []
    arm_elapsed = {arm: 0.0 for arm in ARMS}
    stop = "all one hundred clusters passed"
    try:
        for i, seed in enumerate(SEEDS):
            cluster = DATA / str(seed)
            cluster.mkdir()
            invoked.append(seed)
            reservation["invoked_seeds"] = invoked
            RESERVATION.write_text(json.dumps(reservation, indent=2) + "\n")
            order = ARMS if i % 2 == 0 else tuple(reversed(ARMS))
            rows = {}
            for arm in order:
                rows[arm] = run_arm(seed, arm, cluster, started, arm_elapsed[arm])
                arm_elapsed[arm] += rows[arm]["elapsed_seconds"]
                if not rows[arm]["integrity_pass"]:
                    stop = "first runtime or integrity failure"
                    break
            paired = len(rows) == 2 and all(row["integrity_pass"] for row in rows.values())
            if paired:
                left = rows["baseline"]["signature"]
                right = rows["treatment"]["signature"]
                paired = bool(left and right) and all(
                    left[0][key] == right[0][key] for key in ("view", "rack", "roots"))
            safe = {arm: {key: row.get(key) for key in ("integrity_pass", "search_turns", "turns",
                    "helper_calls", "observed_root_visits", "elapsed_seconds")} for arm, row in rows.items()}
            record = {"experiment_id": "M-925", "seed": seed, "arm_order": order,
                      "status": "INTEGRITY_PASS" if paired else "INTEGRITY_STOP",
                      "matched_initial_state_root_parity": paired, "arms": safe, "integrity_only": True}
            with PROGRESS.open("a") as f:
                f.write(json.dumps(record, sort_keys=True) + "\n")
                f.flush()
                os.fsync(f.fileno())
            if not paired:
                stop = "first runtime or integrity failure"
                break
            valid.append(seed)
    finally:
        shutil.copy2(TREATMENT_SO, INSTALLED_SO)
    complete = len(valid) == len(SEEDS)
    reservation.update({"status": "COMPLETE_UNANALYZED" if complete else "RETIRED_STOP",
        "closed_at_utc": datetime.now(timezone.utc).isoformat(),
        "uninvoked_seeds_retired": [s for s in SEEDS if s not in invoked],
        "valid_clusters": len(valid), "stop_reason": stop,
        "outcome_analysis_performed": False})
    RESERVATION.write_text(json.dumps(reservation, indent=2) + "\n")
    return {"status": reservation["status"], "invoked": len(invoked),
            "valid": len(valid), "stop_reason": stop}


def analyze() -> dict:
    reservation = json.loads(RESERVATION.read_text())
    records = [json.loads(s) for s in PROGRESS.read_text().splitlines() if s]
    if (reservation.get("status") != "COMPLETE_UNANALYZED" or len(records) != len(SEEDS)
            or any(r.get("status") != "INTEGRITY_PASS" for r in records)):
        raise RuntimeError("integrity closure incomplete; M925 outcome analysis forbidden")
    import scipy.stats as stats

    def ci(values: list[float], one: bool = False) -> dict:
        n = len(values)
        mean = sum(values) / n
        sd = float(stats.tstd(values))
        se = sd / math.sqrt(n)
        q = float(stats.t.ppf(0.95 if one else 0.975, n - 1))
        return {"n": n, "mean": mean, "sd": sd, "lower": mean - q * se,
                "upper": mean + q * se, "confidence": 0.95, "one_sided": one}

    per = {arm: [] for arm in ARMS}
    all_lat = {arm: [] for arm in ARMS}
    hashes = {}
    clusters = []
    for row in records:
        seed = row["seed"]
        games = {}
        for arm in ARMS:
            path = DATA / str(seed) / arm
            panel = json.loads((path / "panel.json").read_text())
            game = panel["games_detail"][0]
            turns = [json.loads(s) for s in (path / "turns.jsonl").read_text().splitlines() if s]
            search_turns = [t for t in turns if t.get("agent_id") == "search"]
            process = json.loads((path / "process_record.json").read_text())
            helpers = [json.loads(s) for s in (path / "helper_trace.jsonl").read_text().splitlines() if s]
            record = {"spread": game["spread_search"],
                "thinking_wall_ms": sum(game.get("full_decision_wall_ms_by_decision", [])),
                "full_game_wall_seconds": game["wall_seconds"],
                "search_decisions": game["search_decisions"],
                "depth2_trials_full": game["depth2_trials_full"],
                "observed_root_visits": row["arms"][arm]["observed_root_visits"],
                "helper_cpu_seconds": sum(x.get("user_cpu_seconds", 0) + x.get("kernel_cpu_seconds", 0) for x in helpers),
                "helper_wall_seconds": sum(x.get("wall_seconds", 0) for x in helpers),
                "panel_cpu_seconds": process.get("panel_process_cpu_seconds", 0)}
            per[arm].append(record)
            games[arm] = record
            all_lat[arm].extend(float(x.get("decision_elapsed_ms", 0)) for x in search_turns)
            for name in ("panel.json", "turns.jsonl", "helper_trace.jsonl", "process_record.json",
                         "command.json", "stdout.log", "stderr.log"):
                hashes[str((path / name).relative_to(OUT))] = sha(path / name)
        clusters.append({"seed": seed,
            "paired_spread_delta": games["treatment"]["spread"] - games["baseline"]["spread"],
            "thinking_time_ratio": games["treatment"]["thinking_wall_ms"] / max(1, games["baseline"]["thinking_wall_ms"])})
    spread = ci([r["paired_spread_delta"] for r in clusters])
    strength_lower = ci([r["paired_spread_delta"] for r in clusters], one=True)
    logs = [math.log(r["thinking_time_ratio"]) for r in clusters]
    log_ci = ci(logs)
    time_upper = math.exp(ci(logs, one=True)["upper"])
    time_ratio = math.exp(sum(logs) / len(logs))

    def percentile(values: list[float], q: float) -> float | None:
        values = sorted(values)
        return values[round((len(values) - 1) * q)] if values else None

    timing = {arm: {"decision_count": len(all_lat[arm]),
        "decision_elapsed_ms": {"p50": percentile(all_lat[arm], .50), "p90": percentile(all_lat[arm], .90),
            "p95": percentile(all_lat[arm], .95), "p99": percentile(all_lat[arm], .99),
            "max": max(all_lat[arm]) if all_lat[arm] else None},
        "mean_thinking_wall_ms_per_game": sum(x["thinking_wall_ms"] for x in per[arm]) / len(SEEDS),
        "mean_full_game_wall_seconds": sum(x["full_game_wall_seconds"] for x in per[arm]) / len(SEEDS),
        "mean_panel_cpu_seconds_per_game": sum(x["panel_cpu_seconds"] for x in per[arm]) / len(SEEDS),
        "mean_helper_wall_seconds_per_game": sum(x["helper_wall_seconds"] for x in per[arm]) / len(SEEDS),
        "mean_helper_cpu_seconds_per_game": sum(x["helper_cpu_seconds"] for x in per[arm]) / len(SEEDS)} for arm in ARMS}
    strength_pass = strength_lower["lower"] > -15
    efficiency_pass = time_upper < .95
    result = {"experiment_id": "M-925", "clusters": clusters,
        "paired_spread_delta": spread, "paired_spread_delta_one_sided95_lower": strength_lower,
        "thinking_time_ratio_geomean": time_ratio, "thinking_time_log_ratio_95_ci": log_ci,
        "thinking_time_ratio_one_sided95_upper": time_upper,
        "timing": timing, "integrity": {"valid_clusters": len(records),
            "all_initial_state_rack_root_pairs_matched": True},
        "efficiency_pass": efficiency_pass, "strength_pass": strength_pass,
        "integration_recommendation_only": efficiency_pass and strength_pass,
        "promotion_authorized": False, "raw_sha256": hashes}
    (OUT / "analysis.json").write_text(json.dumps(result, indent=2) + "\n")
    (OUT / "results.md").write_text(
        "# M925 stack-backed equity leave replication\n\n"
        "One hundred fresh paired games; NWL23 and Macondo v0.13.9 SIMMING_BOT. All pairs passed the preregistered initial public-state, rack, and ordered-root parity checks.\n\n"
        f"Treatment/control thinking-wall ratio: **{time_ratio:.3f}**, paired log-ratio 95% CI "
        f"[{math.exp(log_ci['lower']):.3f}, {math.exp(log_ci['upper']):.3f}], one-sided 95% upper {time_upper:.3f}.\n\n"
        f"Paired spread delta: **{spread['mean']:.2f} points/game**, 95% CI "
        f"[{spread['lower']:.2f}, {spread['upper']:.2f}], one-sided lower {strength_lower['lower']:.2f}.\n\n"
        f"Efficiency gate: **{efficiency_pass}**; strength gate: **{strength_pass}**. "
        "This experiment cannot establish world-class strength or authorize champion promotion.\n")
    reservation.update({"status": "COMPLETE_ANALYZED", "outcome_analysis_performed": True,
        "closed_at_utc": datetime.now(timezone.utc).isoformat(),
        "efficiency_pass": efficiency_pass, "strength_pass": strength_pass,
        "promotion_authorized": False})
    RESERVATION.write_text(json.dumps(reservation, indent=2) + "\n")
    return {"time_ratio": time_ratio, "time_ratio_one_sided95_upper": time_upper,
            "spread": spread, "spread_one_sided95_lower": strength_lower["lower"],
            "efficiency_pass": efficiency_pass, "strength_pass": strength_pass}


def main() -> int:
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--freeze", action="store_true")
    group.add_argument("--preflight", action="store_true")
    group.add_argument("--execute", action="store_true")
    group.add_argument("--analyze", action="store_true")
    args = parser.parse_args()
    if args.freeze:
        freeze()
        print(FREEZE)
    elif args.preflight:
        if PREFLIGHT.exists():
            raise RuntimeError("refusing to overwrite M925 preflight")
        result = preflight()
        PREFLIGHT.write_text(json.dumps(result, indent=2) + "\n")
        print(json.dumps(result))
    elif args.execute:
        print(json.dumps(execute()))
    else:
        print(json.dumps(analyze()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
