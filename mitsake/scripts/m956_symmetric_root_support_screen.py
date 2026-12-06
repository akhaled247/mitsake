"""Frozen integrity-first M956 transpose-orbit root-support screen."""
from __future__ import annotations

import ast
import argparse
import hashlib
import json
import math
import os
import platform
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
OUT = EXP / "M-956"
DATA = OUT / "data"
FREEZE = OUT / "source_freeze.json"
PREFLIGHT = OUT / "preflight.json"
PROGRESS = OUT / "progress.jsonl"
PREREG = EXP / "M-956_symmetric_root_support_preregistration.md"
RESERVATION = EXP / "M-956_seed_reservation.json"
SEEDS = list(range(20298271, 20298311))
CONTROL = "independent_sampling"
TREATMENT = "transpose_orbit_support"
ARMS = (CONTROL, TREATMENT)
PANEL = PACKAGE / "scripts/ex043_macondo_panel.py"
LAUNCHER = PACKAGE / "scripts/m955_panel_launcher.py"
MACONDO = REPO / ".tools/macondo-v0.13.9"
HELPER = REPO / ".tools/macondo-cgp-bot-linux"
KLV2 = MACONDO / "data/lexica/gaddag/NWL23.klv2"
LEXICON = PACKAGE / "lexicons/nwl23.txt"
NATIVE_BINS = {
    CONTROL: Path("/workspace/mitsake/.venv/lib/python3.12/site-packages/scrabble_native/scrabble_native.cpython-312-x86_64-linux-gnu.so"),
    TREATMENT: Path("/workspace/mitsake/.venv/lib/python3.12/site-packages/scrabble_native/scrabble_native.cpython-312-x86_64-linux-gnu.so"),
}
WORD_COUNT = 196_601
MAX_ARM_SECONDS = 21600
MAX_TOTAL_SECONDS = 43200

SOURCE_FILES = tuple(str(p.relative_to(REPO)) for p in sorted((PACKAGE / "scrabble_engine").glob("*.py"))) + tuple(str(p.relative_to(REPO)) for p in sorted((PACKAGE / "scrabble_native/src").rglob("*.rs"))) + (
    "mitsake/scripts/ex043_macondo_panel.py", "mitsake/scripts/m955_panel_launcher.py", "mitsake/scripts/m956_symmetric_root_support_screen.py",
    "mitsake/scripts/m950_common_world_stability.py", "mitsake/scripts/m950_analyze_common_world_stability.py",
    "ai-vault-scrabble/AI_Vault/experiments/M-950/results.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-950/analysis.json",
    "mitsake/tests/test_depth2_rollout.py", "mitsake/tests/test_m943_legacy_terminal_diagnostic.py",
    "ai-vault-scrabble/AI_Vault/experiments/M-944/results.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-945/interruption_closure.json",
    "ai-vault-scrabble/AI_Vault/experiments/M-938/interruption_closure.json",
    "mitsake/pyproject.toml", "mitsake/scrabble_native/Cargo.toml", "mitsake/scrabble_native/Cargo.lock",
    "ai-vault-scrabble/AI_Vault/experiments/M-956_symmetric_root_support_preregistration.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-956_master_seed.txt",
    "mitsake/tests/test_rust_m952_symmetric_root_support.py",
    "mitsake/tests/test_agents.py",
    "mitsake/tests/test_bench_external.py",
    "ai-vault-scrabble/AI_Vault/experiments/M-952/integrity_stop_diagnosis.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-953/integrity_stop_diagnosis.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-954/integrity_stop_diagnosis.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-951/source_freeze.json",
    "docs/plan/benchmark-seeds.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-955/data/20298231/independent_sampling/turns.jsonl",
    "ai-vault-scrabble/AI_Vault/experiments/M-955/data/20298231/transpose_orbit_support/turns.jsonl",
    "ai-vault-scrabble/AI_Vault/experiments/M-955/data/20298268/independent_sampling/turns.jsonl",
    "ai-vault-scrabble/AI_Vault/experiments/M-955/data/20298268/transpose_orbit_support/turns.jsonl",
)


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def _root_orbit(root_id: str) -> tuple:
    root = ast.literal_eval(root_id.replace("false", "False").replace("true", "True"))
    direct = tuple(sorted(tuple(item) for item in root))
    transposed = tuple(sorted((col, row, tile, blank) for row, col, tile, blank in root))
    return min(direct, transposed)


def source_payload() -> dict:
    paths = [REPO / p for p in SOURCE_FILES]
    paths += [LEXICON, KLV2, MACONDO / "data/lexica/gaddag/NWL23.kwg", HELPER, MACONDO / "macondo",
              REPO / ".tools/go-1.26.1/bin/go", *NATIVE_BINS.values()]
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
        reserved = json.loads(reservation_path.read_text(encoding="utf-8-sig"))
        used = reserved.get("cluster_seeds", reserved.get("seeds", []))
        if set(SEEDS).intersection(used):
            raise RuntimeError(f"seed collision: {reservation_path}")
    return {
        "experiment_id": "M-956", "git_head": subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=REPO, text=True).strip(),
        "files_sha256": {str(p.relative_to(REPO)) if p.is_relative_to(REPO) else str(p): sha(p) for p in paths},
        "native_extensions": {a: {"path": str(path), "sha256": sha(path)} for a, path in NATIVE_BINS.items()},
        "runtime": {"python": sys.version, "platform": platform.platform(),
                    "machine": platform.machine(), "logical_cpus": psutil.cpu_count(),
                    "physical_cpus": psutil.cpu_count(logical=False),
                    "memory_bytes": psutil.virtual_memory().total},
        "lexicon_words": WORD_COUNT,
        "arms": {
            CONTROL: {"parallel_rollouts": False, "inner_eval": "score", "pair_trial_samples": False,
                      "symmetric_root_support": False},
            TREATMENT: {"parallel_rollouts": False, "inner_eval": "score", "pair_trial_samples": False,
                        "symmetric_root_support": True},
        },
        "threads": {CONTROL: 1, TREATMENT: 1, "macondo": 4},
        "seeds": SEEDS,
        "preregistration_sha256": sha(PREREG),
        "master_seed_sha256": hashlib.sha256(
            (EXP / "M-956_master_seed.txt").read_bytes()).hexdigest(),
        "limits_seconds": {"arm": MAX_ARM_SECONDS, "total": MAX_TOTAL_SECONDS},
    }


def freeze() -> None:
    reservation = json.loads(RESERVATION.read_text())
    if (reservation.get("status") != "RESERVED_NOT_INVOKED"
            or reservation.get("cluster_seeds") != SEEDS
            or FREEZE.exists()):
        raise RuntimeError("reservation must be unused and source freeze must not exist")
    OUT.mkdir(parents=True, exist_ok=True)
    FREEZE.write_text(json.dumps(source_payload(), indent=2) + "\n")


def check_freeze() -> dict:
    frozen = json.loads(FREEZE.read_text())
    if frozen != source_payload():
        raise RuntimeError("frozen source, protocol, assets, or runtime metadata changed")
    return frozen


def preflight() -> dict:
    check_freeze()
    reservation = json.loads(RESERVATION.read_text())
    if (reservation.get("status") != "RESERVED_NOT_INVOKED"
            or reservation.get("cluster_seeds") != SEEDS):
        raise RuntimeError("M956 reservation must be untouched before preflight")
    from scrabble_engine.lexicon import get_cached_lexicon
    lex = get_cached_lexicon(str(LEXICON))
    if len(lex) != WORD_COUNT:
        raise RuntimeError(f"unexpected NWL23 word count: {len(lex)}")
    master = (EXP / "M-956_master_seed.txt").read_text().strip()
    if len(master) != 64 or any(c not in "0123456789abcdef" for c in master):
        raise RuntimeError("Macondo master seed must be 64 hex characters")
    if sha(NATIVE_BINS[CONTROL]) != sha(NATIVE_BINS[TREATMENT]):
        raise RuntimeError("M956 arms must load the same native binary")
    from scrabble_engine.benchmark_seeds import validate_panel_seeds
    for seed, expected_count in [(20298231, True), (20298268, False)]:
        openings = []
        for arm in ARMS:
            path = EXP / "M-955" / "data" / str(seed) / arm / "turns.jsonl"
            first = json.loads(path.open().readline())
            openings.append(opening_state(first))
        if not opening_matches(*openings) or bool(openings[0]["root_ids"]) != expected_count:
            raise RuntimeError(f"Opening fixture failed at {seed}")
    if validate_panel_seeds(SEEDS[0], len(SEEDS)):
        raise RuntimeError("reserved seeds fail local seed guard")
    return {"experiment_id": "M-956", "preflight_pass": True,
            "games_invoked": 0, "lexicon": "NWL23", "word_count": len(lex),
                "binary_hashes": {arm: sha(path) for arm, path in NATIVE_BINS.items()},
                "seedless_pilot": "M956 symmetry, state-transition, fixed-world value, and equal-work tests passed",
                "freeze_sha256": sha(FREEZE)}


def command(seed: int, arm: str, folder: Path) -> tuple[list[str], dict[str, str]]:
    parallel = False
    arm_dir = folder / arm
    arm_dir.mkdir(parents=True, exist_ok=False)
    cmd = [sys.executable, str(LAUNCHER), "--base-seed", str(seed), "--games", "1",
           "--macondo-dir", str(MACONDO), "--macondo-opponent", "macondo-simming",
           "--experiment-id", f"M-956-{arm}", "--search-candidates", "12",
           "--search-trials", "8", "--search-depth2-inner-eval", "score", "--search-depth2-allocator", "uniform",
           "--search-rollout-depth", "2", "--search-rollout-depth-ms-cap", "6000",
           "--search-candidate-pool", "equity_score_union", "--search-depth2-objective", "spread",
           "--search-exact-endgame-tile-threshold", "6", "--search-warmup-native",
           "--search-decision-diagnostics", "--include-search-rack-in-turns",
           "--include-search-public-views-in-turns", "--json-out", str(arm_dir / "panel.json"),
           "--turn-jsonl-out", str(arm_dir / "turns.jsonl")]
    if parallel:
        cmd.append("--search-parallel-rollouts")
    if arm == TREATMENT:
        cmd.append("--search-depth2-symmetric-root-support")
    env = os.environ.copy()
    extension_record = arm_dir / "native_extension.json"
    env.update({"SCRABBLE_ENGINE": "rust", "MACONDO_CGP_BOT_EXE": str(HELPER),
                "MACONDO_CGP_BOT_TIMEOUT_SIM": "600", "MACONDO_BOT_SIM_THREADS": "4",
                "MACONDO_BOT_MASTER_SEED": (EXP / "M-956_master_seed.txt").read_text().strip(),
                "MITSAKE_NWL23_KLV2_PATH": str(KLV2), "GOMAXPROCS": "4",
                "MITSAKE_SEARCH_PARALLEL_WORKERS": "1",
                "PYTHONPATH": str(NATIVE_BINS[arm].parent),
                "M955_EXPECTED_NATIVE_SHA256": sha(NATIVE_BINS[arm]),
                "M955_EXTENSION_RECORD": str(extension_record),
                "M955_PANEL_SCRIPT": str(PANEL),
                "EX043_OPPONENT_VERSION": "Macondo-v0.13.9-SIMMING_BOT-Linux-CGP-M956",
                "MITSAKE_MACONDO_HELPER_TRACE_JSONL": str(arm_dir / "helper_trace.jsonl")})
    for name in ("MACONDO_BOT_SEED", "MACONDO_BOT_DECISION_TIMEOUT_SEC",
                 "MITSAKE_MACONDO_HELPER_CPU_LIMIT_SEC"):
        env.pop(name, None)
    return cmd, env


def run_arm(seed: int, arm: str, folder: Path, started: float) -> dict:
    arm_dir = folder / arm
    cmd, env = command(seed, arm, folder)
    (arm_dir / "command.json").write_text(json.dumps({"argv": cmd, "seed": seed,
        "expected_native_sha256": sha(NATIVE_BINS[arm]),
        "arm": arm, "cwd": str(PACKAGE), "freeze_sha256": sha(FREEZE)}, indent=2) + "\n")
    arm_start = time.monotonic()
    with (arm_dir / "stdout.log").open("w") as out, (arm_dir / "stderr.log").open("w") as err:
        proc = subprocess.Popen(cmd, cwd=PACKAGE, env=env, stdout=out, stderr=err)
        timed_out = False
        panel_cpu = 0.0
        parent = psutil.Process(proc.pid)
        while proc.poll() is None:
            try:
                times = parent.cpu_times()
                panel_cpu = max(panel_cpu, times.user + times.system)
            except psutil.Error:
                pass
            if time.monotonic() - arm_start > MAX_ARM_SECONDS or time.monotonic() - started > MAX_TOTAL_SECONDS:
                timed_out = True
                parent = psutil.Process(proc.pid)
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
    extension_path = arm_dir / "native_extension.json"
    extension_record = json.loads(extension_path.read_text()) if extension_path.exists() else {}
    turns = [json.loads(s) for s in (arm_dir / "turns.jsonl").read_text().splitlines() if s] if (arm_dir / "turns.jsonl").exists() else []
    helper = [json.loads(s) for s in (arm_dir / "helper_trace.jsonl").read_text().splitlines() if s] if (arm_dir / "helper_trace.jsonl").exists() else []
    games = panel.get("games_detail", [])
    search_turns = [r for r in turns if r.get("agent_id") == "search"]
    macondo_turns = sum(r.get("agent_id") == "macondo-simming" for r in turns)
    good = (rc == 0 and not timed_out and extension_record.get("sha256") == sha(NATIVE_BINS[arm])
        and panel.get("experiment_id") == f"M-956-{arm}"
        and panel.get("seed") == seed and panel.get("lexicon", "").lower() == "nwl23"
        and panel.get("opponent_bot") == "macondo-simming"
        and panel.get("opponent_version") == "Macondo-v0.13.9-SIMMING_BOT-Linux-CGP-M956"
        and panel.get("agent_a") == "search" and panel.get("agent_b") == "macondo"
        and panel.get("games") == 1 and panel.get("scheduled_games") == 1
        and panel.get("truncated_games") == 0 and len(games) == 1
        and panel.get("candidates") == 12 and panel.get("trials") == 8
        and panel.get("search_rollout_depth") == 2
        and panel.get("search_rollout_depth_ms_cap") == 6000.0
        and panel.get("search_candidate_pool") == "equity_score_union"
        and panel.get("search_parallel_rollouts") is False
        and panel.get("search_pair_trial_samples") is False
        and panel.get("search_depth2_symmetric_root_support") is (arm == TREATMENT)
        and panel.get("search_depth2_inner_eval") == "score"
        and panel.get("search_adaptive_late_game_depth") is False
        and games[0].get("seed") == seed and not games[0].get("truncated")
        and games[0].get("end_reason") != "turn_limit" and len(search_turns) > 0
        and len(helper) == macondo_turns
        and all(t.get("returncode") == 0 and not t.get("timed_out")
                and not t.get("cpu_limit_fired") for t in helper))
    observed_root_visits = 0
    native_depth2_decisions = 0
    treatment_symmetric_decisions = 0
    treatment_asymmetric_decisions = 0
    for row in search_turns:
        view = row.get("public_view_before") or {}
        trace = row.get("search_decision_diagnostics") or {}
        if sorted(view.get("rack", [])) != sorted(row.get("acting_rack_before", "")):
            good = False; break
        if trace.get("schema") == "exact-endgame-decision-v1":
            continue
        if trace.get("schema") != "native-depth2-root-work-v1":
            good = False; break
        unseen = int(view.get("bag_count", -1)) + int(view.get("opponent_rack_size", -1))
        depth = 2
        if trace.get("tiles_unseen") != unseen or trace.get("rollout_depth_used") != depth:
            good = False; break
        if trace.get("selected_notation") != row.get("move_notation"):
            good = False; break
        candidates = trace.get("candidates", [])
        if int(trace.get("candidate_count", -1)) != len(candidates):
            good = False; break
        board = view.get("board", [])
        board_symmetric = (
            len(board) == 15
            and all(len(row) == 15 for row in board)
            and all(board[row][col] == board[col][row] for row in range(15) for col in range(15))
        )
        if arm == TREATMENT and candidates:
            if board_symmetric:
                treatment_symmetric_decisions += 1
                roots = [candidate.get("root_id") for candidate in candidates]
                if any(not isinstance(root, str) for root in roots):
                    good = False; break
                if len({_root_orbit(root) for root in roots}) != len(roots):
                    good = False; break
            else:
                treatment_asymmetric_decisions += 1
        if not candidates:
            continue
        native_depth2_decisions += 1
        visits = [candidate.get("observed_trials") for candidate in candidates]
        means = [candidate.get("mean_utility") for candidate in candidates]
        if any(count != 8 for count in visits):
            good = False; break
        if any(not isinstance(value, (int, float)) or not math.isfinite(value) for value in means):
            good = False; break
        observed_root_visits += sum(visits)
    if games:
        game = games[0]
        if observed_root_visits != game.get("depth2_trials_full", -1):
            good = False
        if game.get("depth2_trials_fallback_depth1", -1) != 0 or game.get("depth2_cap_hits", -1) != 0:
            good = False
        if native_depth2_decisions == 0:
            good = False
    first = next((r for r in search_turns if (r.get("search_decision_diagnostics") or {}).get("decision_index") == 0), None)
    state = opening_state(first) if first else None
    return {"integrity_pass": bool(good), "panel": panel, "game": games[0] if games else {},
            "turns": len(turns), "search_turns": len(search_turns), "helper_calls": len(helper),
            "native_depth2_decisions": native_depth2_decisions,
            "treatment_symmetric_decisions": treatment_symmetric_decisions,
            "treatment_asymmetric_decisions": treatment_asymmetric_decisions,
            "observed_root_visits": observed_root_visits,
            "helper_cpu_seconds": sum(t.get("user_cpu_seconds", 0) + t.get("kernel_cpu_seconds", 0) for t in helper),
            "helper_wall_seconds": sum(t.get("wall_seconds", 0) for t in helper),
            "state": state, "elapsed_seconds": elapsed}


def opening_state(row):
    candidates = row["search_decision_diagnostics"].get("candidates", [])
    return {
        "public_view": row["public_view_before"],
        "rack": row["acting_rack_before"],
        "move": row["move_before"],
        "root_ids": [c.get("root_id") for c in candidates],
        "root_visits": [c.get("observed_trials") for c in candidates],
    }


def opening_matches(control, treatment):
    if not control or not treatment:
        return False
    if (control["public_view"] != treatment["public_view"]
            or control["rack"] != treatment["rack"]):
        return False
    count = len(control["root_ids"])
    if (len(treatment["root_ids"]) != count
            or control["root_visits"] != [8] * count
            or treatment["root_visits"] != [8] * count):
        return False
    if count:
        return len({_root_orbit(root) for root in treatment["root_ids"]}) == count
    move = control["move"]
    return move == treatment["move"] and move["kind"] in {"exchange", "pass"}


def execute() -> dict:
    check_freeze()
    if json.loads(PREFLIGHT.read_text()).get("preflight_pass") is not True:
        raise RuntimeError("M956 preflight missing/failed")
    reservation = json.loads(RESERVATION.read_text())
    if reservation.get("cluster_seeds") != SEEDS:
        raise RuntimeError("reservation seed list does not match frozen block")
    if reservation.get("status") == "RESERVED_NOT_INVOKED":
        if DATA.exists() or PROGRESS.exists():
            raise RuntimeError("uninvoked reservation has pre-existing game artifacts")
        DATA.mkdir(parents=True)
        reservation.update({"status":"IN_PROGRESS", "invoked_seeds":[],
                            "started_at_utc":datetime.now(timezone.utc).isoformat(),
                            "elapsed_wall_seconds":0.0})
        RESERVATION.write_text(json.dumps(reservation, indent=2) + "\n")
    elif reservation.get("status") != "IN_PROGRESS":
        raise RuntimeError(f"reservation is not executable: {reservation.get('status')}")

    records = [json.loads(s) for s in PROGRESS.read_text().splitlines() if s] if PROGRESS.exists() else []
    completed = [r.get("seed") for r in records if r.get("status") == "INTEGRITY_PASS"]
    if (len(records) != len(completed) or completed != SEEDS[:len(completed)]
            or any(r.get("experiment_id") != "M-956" for r in records)):
        reservation.update({"status":"RETIRED_STOP", "closed_at_utc":datetime.now(timezone.utc).isoformat(),
                            "stop_reason":"progress ledger is not a clean integrity-passed seed prefix; no resume/retry allowed",
                            "outcome_analysis_performed":False})
        RESERVATION.write_text(json.dumps(reservation,indent=2)+"\n")
        return {"status":"RETIRED_STOP","valid":len(completed),"stop_reason":reservation["stop_reason"]}
    partial_dirs = [p for p in DATA.iterdir() if p.is_dir() and p.name.isdigit()
                    and int(p.name) not in completed]
    if partial_dirs:
        reservation.update({"status":"RETIRED_STOP", "closed_at_utc":datetime.now(timezone.utc).isoformat(),
                            "partial_cluster_seeds_retired":[int(p.name) for p in partial_dirs],
                            "stop_reason":"interruption left a partial cluster; preregistered policy forbids retries",
                            "outcome_analysis_performed":False})
        RESERVATION.write_text(json.dumps(reservation,indent=2)+"\n")
        return {"status":"RETIRED_STOP","valid":len(completed),"stop_reason":reservation["stop_reason"]}
    if not DATA.exists():
        raise RuntimeError("M956 data directory is missing")
    elapsed_before = max(0.0, (datetime.now(timezone.utc) - datetime.fromisoformat(
        reservation["started_at_utc"])).total_seconds())
    if elapsed_before >= MAX_TOTAL_SECONDS:
        reservation.update({"status":"RETIRED_STOP", "closed_at_utc":datetime.now(timezone.utc).isoformat(),
                            "uninvoked_seeds_retired":SEEDS[len(completed):],
                            "valid_clusters":len(completed),"stop_reason":"global wall cap expired",
                            "outcome_analysis_performed":False})
        RESERVATION.write_text(json.dumps(reservation,indent=2)+"\n")
        return {"status":"RETIRED_STOP","valid":len(completed),"stop_reason":"global wall cap expired"}
    started = time.monotonic() - elapsed_before
    valid=list(completed); invoked=list(reservation.get("invoked_seeds",[])); stop="all forty clusters passed"
    for i,seed in enumerate(SEEDS):
        if seed in completed:
            continue
        cluster=DATA/str(seed); cluster.mkdir()
        if seed not in invoked:
            invoked.append(seed)
        reservation["invoked_seeds"]=invoked
        RESERVATION.write_text(json.dumps(reservation,indent=2)+"\n")
        order=ARMS if i%2==0 else tuple(reversed(ARMS))
        rows={}
        for arm in order:
            rows[arm]=run_arm(seed,arm,cluster,started)
            if not rows[arm]["integrity_pass"]:
                stop="first runtime or integrity failure";break
        paired=len(rows)==2 and all(r["integrity_pass"] for r in rows.values())
        if paired:
            a,b=rows[CONTROL]["state"],rows[TREATMENT]["state"]
            control_orbits = {_root_orbit(root) for root in (a or {}).get("root_ids", [])}
            treatment_orbits = {_root_orbit(root) for root in (b or {}).get("root_ids", [])}
            paired = opening_matches(a, b)
            if not paired:
                stop="initial state, support count, orbit, or matched-work integrity failure"
        safe_arms={arm:{k:rows[arm].get(k) for k in ("integrity_pass","turns","search_turns",
            "native_depth2_decisions","observed_root_visits","helper_calls",
            "treatment_symmetric_decisions","treatment_asymmetric_decisions",
            "helper_cpu_seconds","helper_wall_seconds","state","elapsed_seconds")}
            for arm in rows}
        record={"experiment_id":"M-956","seed":seed,"arm_order":order,
                "status":"INTEGRITY_PASS" if paired else "INTEGRITY_STOP",
                "initial_state_and_root_invariants":paired,"control_unique_orbits":len(control_orbits) if paired else None,
                "treatment_unique_orbits":len(treatment_orbits) if paired else None,
                "arms":safe_arms,"integrity_only":True}
        with PROGRESS.open("a") as f:f.write(json.dumps(record,sort_keys=True)+"\n");f.flush();os.fsync(f.fileno())
        reservation["valid_clusters"]=len(valid)+(1 if paired else 0)
        reservation["elapsed_wall_seconds"] = time.monotonic() - started
        RESERVATION.write_text(json.dumps(reservation,indent=2)+"\n")
        if not paired:
            stop="first runtime or integrity failure";break
        valid.append(seed)
    complete=len(valid)==len(SEEDS)
    reservation.update({"status":"COMPLETE_UNANALYZED" if complete else "RETIRED_STOP",
        "closed_at_utc":datetime.now(timezone.utc).isoformat(),"uninvoked_seeds_retired":[s for s in SEEDS if s not in invoked],
        "valid_clusters":len(valid),"stop_reason":stop,"outcome_analysis_performed":False})
    RESERVATION.write_text(json.dumps(reservation,indent=2)+"\n")
    return {"status":reservation["status"],"invoked":len(invoked),"valid":len(valid),"stop_reason":stop}


def analyze() -> dict:
    reservation=json.loads(RESERVATION.read_text())
    records=[json.loads(s) for s in PROGRESS.read_text().splitlines() if s]
    if reservation.get("status")!="COMPLETE_UNANALYZED" or len(records)!=len(SEEDS) or any(r.get("status")!="INTEGRITY_PASS" for r in records):
        raise RuntimeError("integrity closure incomplete; outcome analysis forbidden")
    import scipy.stats as stats
    def ci(v,one=False):
        n=len(v);m=sum(v)/n;sd=float(stats.tstd(v));se=sd/math.sqrt(n);q=float(stats.t.ppf(.95 if one else .975,n-1))
        return {"n":n,"mean":m,"sd":sd,"lower":m-q*se,"upper":m+q*se,"confidence":.95,"one_sided":one}
    clusters=[]; raw={}; per={a:[] for a in ARMS}; all_lat={a:[] for a in ARMS}
    for row in records:
        seed=row["seed"]; sums={}
        for arm in ARMS:
            d=DATA/str(seed)/arm; ar=row["arms"][arm]
            panel=json.loads((d/"panel.json").read_text());game=panel["games_detail"][0]
            turns=[json.loads(s) for s in (d/"turns.jsonl").read_text().splitlines() if s]
            search=[x for x in turns if x.get("agent_id")=="search"]
            all_lat[arm].extend(float(x.get("decision_elapsed_ms",0)) for x in search)
            process=json.loads((d/"process_record.json").read_text())
            helpers=[json.loads(s) for s in (d/"helper_trace.jsonl").read_text().splitlines() if s]
            record={"spread":game["spread_search"],"thinking_wall_ms":sum(game.get("full_decision_wall_ms_by_decision",[])),
                    "full_game_wall_seconds":game["wall_seconds"],"search_decisions":game["search_decisions"],
                    "depth2_trials_full":game["depth2_trials_full"],"depth2_trials_fallback_depth1":game["depth2_trials_fallback_depth1"],
                    "depth2_cap_hits":game["depth2_cap_hits"],
                    "observed_root_visits":ar["observed_root_visits"],
                    "helper_cpu_seconds":sum(x.get("user_cpu_seconds",0)+x.get("kernel_cpu_seconds",0) for x in helpers),
                    "helper_wall_seconds":sum(x.get("wall_seconds",0) for x in helpers),
                    "panel_cpu_seconds":process.get("panel_process_cpu_seconds",0)}
            per[arm].append(record);sums[arm]=record
            for n in ("panel.json","turns.jsonl","helper_trace.jsonl","process_record.json","command.json","stdout.log","stderr.log"):
                raw[str((d/n).relative_to(OUT))]=sha(d/n)
        clusters.append({"seed":seed,"paired_spread_delta":sums[TREATMENT]["spread"]-sums[CONTROL]["spread"],
                         "thinking_time_ratio":sums[TREATMENT]["thinking_wall_ms"]/max(1,sums[CONTROL]["thinking_wall_ms"])})
    paired=ci([x["paired_spread_delta"] for x in clusters]); logs=[math.log(x["thinking_time_ratio"]) for x in clusters]
    time_ci=ci(logs); time_upper=math.exp(ci(logs,True)["upper"])
    absolute={a:ci([x["spread"] for x in per[a]]) for a in ARMS}
    score={a:(sum(x["spread"]>0 for x in per[a])+.5*sum(x["spread"]==0 for x in per[a]))/len(SEEDS) for a in ARMS}
    time_ratio=math.exp(sum(logs)/len(logs))
    cap_hits={a:sum(x["depth2_cap_hits"] for x in per[a]) for a in ARMS}
    screen_advance=(time_upper<=1.05 and paired["mean"]>=0 and paired["lower"]>-25
                   and absolute[TREATMENT]["mean"]>-30 and score[TREATMENT]>=.30
                   and cap_hits[TREATMENT] <= cap_hits[CONTROL])
    def percentile(values,q):
        values=sorted(values)
        return values[round((len(values)-1)*q)] if values else None
    timing={a:{"decision_count":len(all_lat[a]),"decision_elapsed_ms":{"p50":percentile(all_lat[a],.50),
        "p90":percentile(all_lat[a],.90),"p95":percentile(all_lat[a],.95),
        "p99":percentile(all_lat[a],.99),"max":max(all_lat[a]) if all_lat[a] else None},
        "mean_thinking_wall_ms_per_game":sum(x["thinking_wall_ms"] for x in per[a])/len(SEEDS),
        "mean_full_game_wall_seconds":sum(x["full_game_wall_seconds"] for x in per[a])/len(SEEDS),
        "mean_panel_cpu_seconds_per_game":sum(x["panel_cpu_seconds"] for x in per[a])/len(SEEDS),
        "mean_helper_wall_seconds_per_game":sum(x["helper_wall_seconds"] for x in per[a])/len(SEEDS),
        "mean_helper_cpu_seconds_per_game":sum(x["helper_cpu_seconds"] for x in per[a])/len(SEEDS)} for a in ARMS}
    result={"experiment_id":"M-956","clusters":clusters,"paired_spread_delta":paired,"absolute_spread":absolute,
            "score_rate":score,"thinking_time_ratio_geomean":time_ratio,"thinking_time_log_ratio_95_ci":time_ci,
            "timing":timing,"thinking_time_ratio_one_sided95_upper":time_upper,
            "depth2_cap_hits":cap_hits,
            "summaries":{a:{k:sum(x[k] for x in per[a])/len(SEEDS) for k in per[a][0] if isinstance(per[a][0][k],(int,float))} for a in ARMS},
            "screen_advance_to_independent_stage":screen_advance,
            "screen_gate":{"thinking_time_ratio_one_sided95_upper_max":1.05,"spread_delta_point_min":0,
                           "absolute_treatment_spread_mean_min_exclusive":-30,"treatment_score_rate_min":.30,
                           "spread_delta_95_ci_lower_min_exclusive":-25,
                           "treatment_depth2_cap_hits_max":cap_hits[CONTROL]},
            "promotion_authorized":False,"raw_sha256":raw}
    (OUT/"analysis.json").write_text(json.dumps(result,indent=2)+"\n")
    (OUT/"results.md").write_text(
        "# M956 diagonal-symmetry root-support screen\n\n"
        "Forty fresh paired game seeds; exploratory only. Both arms used NWL23 and Macondo v0.13.9 SIMMING_BOT. "
        "Each candidate received eight depth-two trials under a 6,000 ms cap; both arms used one native search worker.\n\n"
        f"Paired spread delta (transpose-orbit support minus frozen independent-world support): **{paired['mean']:.2f} points/game**, 95% CI "
        f"[{paired['lower']:.2f}, {paired['upper']:.2f}].\n\n"
        f"Geometric thinking-wall ratio: **{time_ratio:.3f}**, two-sided 95% log-ratio interval "
        f"[{math.exp(time_ci['lower']):.3f}, {math.exp(time_ci['upper']):.3f}], one-sided 95% upper {time_upper:.3f}.\n\n"
        f"Exploratory advance gate: **{screen_advance}** (one-sided 95% thinking-time ratio upper ≤1.05; paired spread point delta ≥0 and 95% lower bound >−25; treatment absolute mean >−30 and score rate ≥.30; treatment cap hits no greater than control). "
        "Passing permits designing a separate fresh seat-swapped confirmation; it is not promotion evidence.\n\n"
        "Raw per-game and per-decision metrics, work totals, and hashes are in `analysis.json`. No champion/default change is authorized.\n")
    reservation.update({"status":"COMPLETE_ANALYZED","outcome_analysis_performed":True,
        "closed_at_utc":datetime.now(timezone.utc).isoformat(),"analysis_disposition":"exploratory only; promotion prohibited"})
    RESERVATION.write_text(json.dumps(reservation,indent=2)+"\n")
    return {"paired_spread_delta":paired,"time_ratio_geomean":time_ratio,
            "time_ratio_one_sided95_upper":time_upper,"advance":screen_advance}


def main() -> int:
    p=argparse.ArgumentParser();g=p.add_mutually_exclusive_group(required=True)
    g.add_argument("--freeze",action="store_true");g.add_argument("--preflight",action="store_true")
    g.add_argument("--execute",action="store_true");g.add_argument("--analyze",action="store_true")
    a=p.parse_args()
    if a.freeze:freeze();print(FREEZE)
    elif a.preflight:
        if PREFLIGHT.exists():raise RuntimeError("refusing to overwrite preflight")
        v=preflight();PREFLIGHT.write_text(json.dumps(v,indent=2)+"\n");print(json.dumps(v))
    elif a.execute:print(json.dumps(execute()))
    else:print(json.dumps(analyze()))
    return 0

if __name__=="__main__":raise SystemExit(main())
