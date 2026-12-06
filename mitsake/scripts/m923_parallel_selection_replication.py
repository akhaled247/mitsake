"""Frozen integrity-first M923 100-cluster serial-vs-parallel replication."""
from __future__ import annotations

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
OUT = EXP / "M-923"
DATA = OUT / "data"
FREEZE = OUT / "source_freeze.json"
PREFLIGHT = OUT / "preflight.json"
PROGRESS = OUT / "progress.jsonl"
PREREG = EXP / "M-923_parallel_selection_replication_preregistration.md"
RESERVATION = EXP / "M-923_seed_reservation.json"
SEEDS = list(range(20297791, 20297891))
CONTROL = "serial_depth2"
TREATMENT = "parallel_depth2"
ARMS = (CONTROL, TREATMENT)
PANEL = PACKAGE / "scripts/ex043_macondo_panel.py"
MACONDO = REPO / ".tools/macondo-v0.13.9"
HELPER = REPO / ".tools/macondo-cgp-bot-linux"
KLV2 = MACONDO / "data/lexica/gaddag/NWL23.klv2"
LEXICON = PACKAGE / "lexicons/nwl23.txt"
WORD_COUNT = 196_601
MAX_ARM_SECONDS = 36000
MAX_TOTAL_SECONDS = 57600

SOURCE_FILES = (
    "mitsake/scrabble_engine/agents.py", "mitsake/scrabble_engine/macondo_match.py",
    "mitsake/scrabble_engine/macondo_client.py", "mitsake/scrabble_engine/macondo_opponents.py",
    "mitsake/scrabble_engine/native_bridge.py", "mitsake/scrabble_engine/search_stats.py",
    "mitsake/scrabble_native/src/lib.rs", "mitsake/scrabble_native/src/search.rs",
    "mitsake/scripts/ex043_macondo_panel.py", "mitsake/scripts/m923_parallel_selection_replication.py",
    "mitsake/tests/test_agents.py", "mitsake/tests/test_depth2_rollout.py",
    "mitsake/tests/test_decision_trace.py", "mitsake/tests/test_macondo_cgp_bot.py",
    "mitsake/pyproject.toml", "mitsake/scrabble_native/Cargo.toml",
    "mitsake/scrabble_native/Cargo.lock",
    "ai-vault-scrabble/AI_Vault/experiments/M-923_parallel_selection_replication_preregistration.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-923_seed_reservation.json",
    "ai-vault-scrabble/AI_Vault/experiments/M-923_master_seed.txt",
    "ai-vault-scrabble/AI_Vault/experiments/M-916/disposition.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-919/disposition.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-919_seed_reservation.json",
    "ai-vault-scrabble/AI_Vault/experiments/M-918_parallel_selection_preregistration.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-918/analysis.json",
    "ai-vault-scrabble/AI_Vault/experiments/M-918/results.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-916/parallel_selector_reproduction_after_fix.json",
    "ai-vault-scrabble/AI_Vault/experiments/M-920_seed_reservation.json",
    "ai-vault-scrabble/AI_Vault/experiments/M-920_parallel_selection_confirmation_preregistration.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-920/analysis.json",
    "ai-vault-scrabble/AI_Vault/experiments/M-920/results.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-922_seed_reservation.json",
    "ai-vault-scrabble/AI_Vault/experiments/M-922_rack_posterior_predictive_diagnostic_preregistration.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-922/analysis.json",
    "ai-vault-scrabble/AI_Vault/experiments/M-922/results.md",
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
    paths += [LEXICON, KLV2, MACONDO / "data/lexica/gaddag/NWL23.kwg", HELPER, MACONDO / "macondo",
              REPO / ".tools/go-1.26.1/bin/go"]
    missing = [str(p) for p in paths if not p.is_file()]
    if missing:
        raise RuntimeError(f"missing frozen input(s): {missing}")
    from scrabble_engine.benchmark_seeds import validate_panel_seeds
    err = validate_panel_seeds(SEEDS[0], len(SEEDS))
    if err:
        raise RuntimeError(err)
    # Reject any seed ever reserved by another cohort, and verify the ledger's
    # prior text contains no overlap before this experiment's section.
    for reservation_path in EXP.glob("M-*seed_reservation.json"):
        if reservation_path == RESERVATION:
            continue
        try:
            reserved = json.loads(reservation_path.read_text(encoding="utf-8-sig")).get("cluster_seeds", [])
        except (OSError, json.JSONDecodeError):
            continue
        if set(SEEDS).intersection(reserved):
            raise RuntimeError(f"M923 seed collision with {reservation_path.name}")
    ledger = (REPO / "docs/plan/benchmark-seeds.md").read_bytes().decode("utf-8", errors="replace")
    before = ledger.split("## M923", 1)[0]
    if any(str(seed) in before for seed in SEEDS):
        raise RuntimeError("M923 seed collision in prior benchmark ledger")
    master_seed = (EXP / "M-923_master_seed.txt").read_text().strip()
    if len(master_seed) != 64 or any(ch not in "0123456789abcdefABCDEF" for ch in master_seed):
        raise RuntimeError("MACONDO_BOT_MASTER_SEED must be exactly 64 hexadecimal characters")
    import scrabble_native
    native_extension = Path(scrabble_native.__file__).resolve()
    return {
        "experiment_id": "M-923", "git_head": subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=REPO, text=True).strip(),
        "files_sha256": {str(p.relative_to(REPO)): sha(p) for p in paths},
        "native_extension": {"path": str(native_extension), "sha256": sha(native_extension)},
        "runtime": {"python": sys.version, "platform": platform.platform(),
                    "machine": platform.machine(), "logical_cpus": psutil.cpu_count(),
                    "physical_cpus": psutil.cpu_count(logical=False),
                    "memory_bytes": psutil.virtual_memory().total},
        "lexicon_words": WORD_COUNT,
        "arms": {CONTROL: {"parallel_rollouts": False}, TREATMENT: {"parallel_rollouts": True}},
        "threads": {CONTROL: 1, TREATMENT: 4, "macondo": 4},
        "seeds": SEEDS,
        "preregistration_sha256": sha(PREREG),
        "master_seed_sha256": hashlib.sha256(
            (EXP / "M-923_master_seed.txt").read_bytes()).hexdigest(),
        "limits_seconds": {"arm": MAX_ARM_SECONDS, "total": MAX_TOTAL_SECONDS},
    }


def freeze() -> None:
    reservation = json.loads(RESERVATION.read_text())
    if reservation.get("status") != "RESERVED_NOT_INVOKED" or FREEZE.exists():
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
    from scrabble_engine.lexicon import get_cached_lexicon
    lex = get_cached_lexicon(str(LEXICON))
    if len(lex) != WORD_COUNT:
        raise RuntimeError(f"unexpected NWL23 word count: {len(lex)}")
    screen = json.loads((EXP / "M-918" / "analysis.json").read_text())
    if screen.get("screen_advance_to_20_game_confirmation") is not True:
        raise RuntimeError("M918 preregistered advance gate did not pass")
    m920 = json.loads((EXP / "M-920" / "analysis.json").read_text())
    m920_res = json.loads((EXP / "M-920_seed_reservation.json").read_text())
    if (m920.get("confirmation_pass") is not False or m920.get("promotion_authorized") is not False
            or len(m920.get("clusters", [])) != 20
            or m920_res.get("status") != "COMPLETE_ANALYZED"):
        raise RuntimeError("M920 must be complete, analyzed, and non-promoted before independent replication")
    m922 = json.loads((EXP / "M-922" / "analysis.json").read_text())
    m922_res = json.loads((EXP / "M-922_seed_reservation.json").read_text())
    if (m922.get("promotion_authorized") is not False or m922_res.get("status") != "COMPLETE_ANALYZED"):
        raise RuntimeError("M922 diagnostic must be closed before this fresh experiment")
    pilot = json.loads((EXP / "M-916" / "parallel_selector_reproduction_after_fix.json").read_text())
    visits = pilot.get("candidate_visits", [])
    means = pilot.get("candidate_mean_values", [])
    if not visits or len(visits) != pilot.get("candidate_count") or any(v != 8 for v in visits):
        raise RuntimeError("post-fix parallel selector reproduction has incomplete root visits")
    if len(means) != len(visits) or any(not isinstance(x, (int, float)) for x in means):
        raise RuntimeError("post-fix parallel selector reproduction has missing root means")
    if sum(visits) != pilot.get("full_trials") or pilot.get("fallback_trials") != 0:
        raise RuntimeError("post-fix selector reproduction does not reconcile trial totals")
    from scrabble_engine.benchmark_seeds import validate_panel_seeds
    if validate_panel_seeds(SEEDS[0], len(SEEDS)):
        raise RuntimeError("reserved seeds fail local seed guard")
    return {"experiment_id": "M-923", "preflight_pass": True,
            "games_invoked": 0, "lexicon": "NWL23", "word_count": len(lex),
                "seedless_pilot": "M916 public-state post-fix selector reproduction passed",
                "freeze_sha256": sha(FREEZE)}


def command(seed: int, arm: str, folder: Path) -> tuple[list[str], dict[str, str]]:
    parallel = arm == TREATMENT
    arm_dir = folder / arm
    arm_dir.mkdir(parents=True, exist_ok=False)
    cmd = [sys.executable, str(PANEL), "--base-seed", str(seed), "--games", "1",
           "--macondo-dir", str(MACONDO), "--macondo-opponent", "macondo-simming",
           "--experiment-id", f"M-923-{arm}", "--search-candidates", "12",
           "--search-trials", "8", "--search-depth2-allocator", "uniform",
           "--search-rollout-depth", "2", "--search-rollout-depth-ms-cap", "6000",
           "--search-candidate-pool", "equity_score_union", "--search-depth2-objective", "spread",
           "--search-exact-endgame-tile-threshold", "6", "--search-warmup-native",
           "--search-decision-diagnostics", "--include-search-rack-in-turns",
           "--include-search-public-views-in-turns", "--json-out", str(arm_dir / "panel.json"),
           "--turn-jsonl-out", str(arm_dir / "turns.jsonl")]
    if parallel:
        cmd.append("--search-parallel-rollouts")
    env = os.environ.copy()
    env.update({"SCRABBLE_ENGINE": "rust", "MACONDO_CGP_BOT_EXE": str(HELPER),
                "MACONDO_CGP_BOT_TIMEOUT_SIM": "600", "MACONDO_BOT_SIM_THREADS": "4",
                "MACONDO_BOT_MASTER_SEED": (EXP / "M-923_master_seed.txt").read_text().strip(),
                "MITSAKE_NWL23_KLV2_PATH": str(KLV2), "GOMAXPROCS": "4",
                "MITSAKE_SEARCH_PARALLEL_WORKERS": "4",
                "EX043_OPPONENT_VERSION": "Macondo-v0.13.9-SIMMING_BOT-Linux-CGP-M923",
                "MITSAKE_MACONDO_HELPER_TRACE_JSONL": str(arm_dir / "helper_trace.jsonl")})
    for name in ("MACONDO_BOT_SEED", "MACONDO_BOT_DECISION_TIMEOUT_SEC",
                 "MITSAKE_MACONDO_HELPER_CPU_LIMIT_SEC"):
        env.pop(name, None)
    return cmd, env


def run_arm(seed: int, arm: str, folder: Path, started: float, arm_elapsed: float) -> dict:
    arm_dir = folder / arm
    cmd, env = command(seed, arm, folder)
    (arm_dir / "command.json").write_text(json.dumps({"argv": cmd, "seed": seed,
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
            if arm_elapsed + time.monotonic() - arm_start > MAX_ARM_SECONDS or time.monotonic() - started > MAX_TOTAL_SECONDS:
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
    turns = [json.loads(s) for s in (arm_dir / "turns.jsonl").read_text().splitlines() if s] if (arm_dir / "turns.jsonl").exists() else []
    helper = [json.loads(s) for s in (arm_dir / "helper_trace.jsonl").read_text().splitlines() if s] if (arm_dir / "helper_trace.jsonl").exists() else []
    games = panel.get("games_detail", [])
    search_turns = [r for r in turns if r.get("agent_id") == "search"]
    macondo_turns = sum(r.get("agent_id") == "macondo-simming" for r in turns)
    good = (rc == 0 and not timed_out and panel.get("experiment_id") == f"M-923-{arm}"
        and panel.get("seed") == seed and panel.get("lexicon", "").lower() == "nwl23"
        and panel.get("opponent_bot") == "macondo-simming"
        and panel.get("opponent_version") == "Macondo-v0.13.9-SIMMING_BOT-Linux-CGP-M923"
        and panel.get("agent_a") == "search" and panel.get("agent_b") == "macondo"
        and panel.get("games") == 1 and panel.get("scheduled_games") == 1
        and panel.get("truncated_games") == 0 and len(games) == 1
        and panel.get("candidates") == 12 and panel.get("trials") == 8
        and panel.get("search_rollout_depth") == 2
        and panel.get("search_rollout_depth_ms_cap") == 6000.0
        and panel.get("search_candidate_pool") == "equity_score_union"
        and panel.get("search_parallel_rollouts") is (arm == TREATMENT)
        and panel.get("search_adaptive_late_game_depth") is False
        and games[0].get("seed") == seed and not games[0].get("truncated")
        and games[0].get("end_reason") != "turn_limit" and len(search_turns) > 0
        and len(helper) == macondo_turns
        and all(t.get("returncode") == 0 and not t.get("timed_out")
                and not t.get("cpu_limit_fired") for t in helper))
    observed_root_visits = 0
    native_depth2_decisions = 0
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
    state = None
    if first:
        state = {"public_view": first.get("public_view_before"),
                 "rack": first.get("acting_rack_before"),
                 "root_ids": [(c.get("root_id")) for c in first["search_decision_diagnostics"].get("candidates", [])]}
    return {"integrity_pass": bool(good), "panel": panel, "game": games[0] if games else {},
            "turns": len(turns), "search_turns": len(search_turns), "helper_calls": len(helper),
            "native_depth2_decisions": native_depth2_decisions,
            "observed_root_visits": observed_root_visits,
            "helper_cpu_seconds": sum(t.get("user_cpu_seconds", 0) + t.get("kernel_cpu_seconds", 0) for t in helper),
            "helper_wall_seconds": sum(t.get("wall_seconds", 0) for t in helper),
            "state": state, "elapsed_seconds": elapsed}


def execute() -> dict:
    check_freeze()
    if json.loads(PREFLIGHT.read_text()).get("preflight_pass") is not True:
        raise RuntimeError("M923 preflight missing/failed")
    reservation = json.loads(RESERVATION.read_text())
    if reservation.get("status") != "RESERVED_NOT_INVOKED" or reservation.get("cluster_seeds") != SEEDS:
        raise RuntimeError("seed reservation is not untouched")
    if DATA.exists() or PROGRESS.exists():
        raise RuntimeError("refusing to overwrite M923 artifacts")
    DATA.mkdir(parents=True)
    reservation.update({"status":"IN_PROGRESS", "invoked_seeds":[],
                        "started_at_utc":datetime.now(timezone.utc).isoformat()})
    RESERVATION.write_text(json.dumps(reservation, indent=2) + "\n")
    started = time.monotonic(); valid=[]; invoked=[]; stop="all one hundred clusters passed"; arm_elapsed={arm:0.0 for arm in ARMS}
    for i,seed in enumerate(SEEDS):
        cluster=DATA/str(seed); cluster.mkdir()
        invoked.append(seed); reservation["invoked_seeds"]=invoked
        RESERVATION.write_text(json.dumps(reservation,indent=2)+"\n")
        order=ARMS if i%2==0 else tuple(reversed(ARMS))
        rows={}
        for arm in order:
            rows[arm]=run_arm(seed,arm,cluster,started,arm_elapsed[arm])
            arm_elapsed[arm]+=rows[arm]["elapsed_seconds"]
            if not rows[arm]["integrity_pass"]:
                stop="first runtime or integrity failure";break
        paired=len(rows)==2 and all(r["integrity_pass"] for r in rows.values())
        if paired:
            a,b=rows[CONTROL]["state"],rows[TREATMENT]["state"]
            paired=(a is not None and b is not None and a["public_view"]==b["public_view"]
                    and a["rack"]==b["rack"] and a["root_ids"]==b["root_ids"])
        safe_arms={arm:{k:rows[arm].get(k) for k in ("integrity_pass","turns","search_turns",
            "native_depth2_decisions","observed_root_visits","helper_calls",
            "helper_cpu_seconds","helper_wall_seconds","state","elapsed_seconds")}
            for arm in rows}
        record={"experiment_id":"M-923","seed":seed,"arm_order":order,
                "status":"INTEGRITY_PASS" if paired else "INTEGRITY_STOP",
                "initial_state_and_root_parity":paired,"arms":safe_arms,"integrity_only":True}
        with PROGRESS.open("a") as f:f.write(json.dumps(record,sort_keys=True)+"\n");f.flush();os.fsync(f.fileno())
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
    strength_lower=ci([x["paired_spread_delta"] for x in clusters],one=True)
    confirmation_pass=(time_upper<.95 and strength_lower["lower"]>-15)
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
    result={"experiment_id":"M-923","clusters":clusters,"paired_spread_delta":paired,"absolute_spread":absolute,
            "score_rate":score,"thinking_time_ratio_geomean":time_ratio,"thinking_time_log_ratio_95_ci":time_ci,
            "timing":timing,"thinking_time_ratio_one_sided95_upper":time_upper,
            "summaries":{a:{k:sum(x[k] for x in per[a])/len(SEEDS) for k in per[a][0] if isinstance(per[a][0][k],(int,float))} for a in ARMS},
            "paired_spread_delta_one_sided95_lower":strength_lower,
            "confirmation_pass":confirmation_pass,
            "confirmation_gate":{"thinking_time_ratio_one_sided95_upper_max_exclusive":.95,
                                 "paired_spread_delta_one_sided95_lower_min_exclusive":-15},
            "integration_recommendation_only":confirmation_pass,
            "promotion_authorized":False,"raw_sha256":raw}
    (OUT/"analysis.json").write_text(json.dumps(result,indent=2)+"\n")
    (OUT/"results.md").write_text(
        "# M923 serial versus parallel depth-two confirmation\n\n"
        "One hundred fresh paired game seeds; independent replication. Both arms used NWL23 and Macondo v0.13.9 SIMMING_BOT. "
        "Each candidate received eight depth-two trials under a 6,000 ms cap; the parallel arm used four native workers.\n\n"
        f"Paired spread delta (parallel minus serial): **{paired['mean']:.2f} points/game**, 95% CI "
        f"[{paired['lower']:.2f}, {paired['upper']:.2f}].\n\n"
        f"Geometric thinking-wall ratio: **{time_ratio:.3f}**, two-sided 95% log-ratio interval "
        f"[{math.exp(time_ci['lower']):.3f}, {math.exp(time_ci['upper']):.3f}], one-sided 95% upper {time_upper:.3f}.\n\n"
        f"One-sided 95% paired-spread lower bound: **{strength_lower['lower']:.2f}** points/game.\n\n"
        f"Confirmation gate: **{confirmation_pass}** (time-ratio upper <0.95 and spread lower >−15).\n\n"
        "Raw per-game and per-decision metrics, work totals, and hashes are in `analysis.json`. This result cannot establish world-class strength or authorize champion promotion.\n")
    reservation.update({"status":"COMPLETE_ANALYZED","outcome_analysis_performed":True,
        "closed_at_utc":datetime.now(timezone.utc).isoformat(),
        "analysis_disposition":"confirmation analyzed; champion promotion prohibited",
        "confirmation_pass":confirmation_pass,"promotion_authorized":False})
    RESERVATION.write_text(json.dumps(reservation,indent=2)+"\n")
    return {"paired_spread_delta":paired,"time_ratio_geomean":time_ratio,
            "time_ratio_one_sided95_upper":time_upper,
            "paired_spread_one_sided95_lower":strength_lower["lower"],
            "confirmation_pass":confirmation_pass}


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
