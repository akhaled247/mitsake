"""Frozen integrity-first M915 five-game-per-arm late-depth screen."""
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
OUT = EXP / "M-915"
DATA = OUT / "data"
FREEZE = OUT / "source_freeze.json"
PREFLIGHT = OUT / "preflight.json"
PROGRESS = OUT / "progress.jsonl"
PREREG = EXP / "M-915_six_ply_screen_preregistration.md"
RESERVATION = EXP / "M-915_seed_reservation.json"
SEEDS = list(range(20297696, 20297701))
CONTROL = "fixed_depth2"
TREATMENT = "adaptive_depth6"
ARMS = (CONTROL, TREATMENT)
PANEL = PACKAGE / "scripts/ex043_macondo_panel.py"
MACONDO = REPO / ".tools/macondo-v0.13.9"
HELPER = REPO / ".tools/macondo-cgp-bot-linux"
KLV2 = MACONDO / "data/lexica/gaddag/NWL23.klv2"
LEXICON = PACKAGE / "lexicons/nwl23.txt"
WORD_COUNT = 196_601
MAX_ARM_SECONDS = 3600
MAX_TOTAL_SECONDS = 7200

SOURCE_FILES = (
    "mitsake/scrabble_engine/agents.py", "mitsake/scrabble_engine/macondo_match.py",
    "mitsake/scrabble_engine/macondo_client.py", "mitsake/scrabble_engine/macondo_opponents.py",
    "mitsake/scrabble_engine/native_bridge.py", "mitsake/scrabble_engine/search_stats.py",
    "mitsake/scrabble_native/src/lib.rs", "mitsake/scrabble_native/src/search.rs",
    "mitsake/scripts/ex043_macondo_panel.py", "mitsake/scripts/m915_six_ply_screen.py",
    "mitsake/tests/test_agents.py", "mitsake/tests/test_depth2_rollout.py",
    "mitsake/tests/test_decision_trace.py", "mitsake/tests/test_macondo_cgp_bot.py",
    "ai-vault-scrabble/AI_Vault/experiments/M-915_six_ply_screen_preregistration.md",
    "ai-vault-scrabble/AI_Vault/experiments/M-915_seed_reservation.json",
    "ai-vault-scrabble/AI_Vault/experiments/M-915_master_seed.txt",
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
    return {
        "experiment_id": "M-915", "git_head": subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=REPO, text=True).strip(),
        "files_sha256": {str(p.relative_to(REPO)): sha(p) for p in paths},
        "runtime": {"python": sys.version, "platform": platform.platform(),
                    "machine": platform.machine(), "logical_cpus": psutil.cpu_count(),
                    "physical_cpus": psutil.cpu_count(logical=False),
                    "memory_bytes": psutil.virtual_memory().total},
        "lexicon_words": WORD_COUNT,
        "arms": {CONTROL: {"adaptive": False}, TREATMENT: {"adaptive": True}},
        "threads": {"mitsake": 4, "macondo": 4},
        "seeds": SEEDS,
        "preregistration_sha256": sha(PREREG),
        "master_seed_sha256": hashlib.sha256(
            (EXP / "M-915_master_seed.txt").read_bytes()).hexdigest(),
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
    pilot = json.loads((EXP / "M-914_six_ply_cloud_pilot.json").read_text())
    if not all(pilot.get(k) is True for k in (
        "all_legal", "all_treatment_depth6", "all_control_depth2", "all_root_lists_match")):
        raise RuntimeError("existing six-position seedless dispatch pilot failed")
    from scrabble_engine.benchmark_seeds import validate_panel_seeds
    if validate_panel_seeds(SEEDS[0], len(SEEDS)):
        raise RuntimeError("reserved seeds fail local seed guard")
    return {"experiment_id": "M-915", "preflight_pass": True,
            "games_invoked": 0, "lexicon": "NWL23", "word_count": len(lex),
            "seedless_pilot": "M914 six unseen-count fixtures passed", "freeze_sha256": sha(FREEZE)}


def command(seed: int, arm: str, folder: Path) -> tuple[list[str], dict[str, str]]:
    adaptive = arm == TREATMENT
    arm_dir = folder / arm
    arm_dir.mkdir(parents=True, exist_ok=False)
    cmd = [sys.executable, str(PANEL), "--base-seed", str(seed), "--games", "1",
           "--macondo-dir", str(MACONDO), "--macondo-opponent", "macondo-simming",
           "--experiment-id", f"M-915-{arm}", "--search-candidates", "12",
           "--search-trials", "8", "--search-depth2-allocator", "uniform",
           "--search-rollout-depth", "2", "--search-rollout-depth-ms-cap", "6000",
           "--search-parallel-rollouts", "--search-adaptive-late-game-depth-plies", "6",
           "--search-candidate-pool", "equity_score_union", "--search-depth2-objective", "spread",
           "--search-exact-endgame-tile-threshold", "6", "--search-warmup-native",
           "--search-decision-diagnostics", "--include-search-rack-in-turns",
           "--include-search-public-views-in-turns", "--json-out", str(arm_dir / "panel.json"),
           "--turn-jsonl-out", str(arm_dir / "turns.jsonl")]
    if adaptive:
        cmd.append("--search-adaptive-late-game-depth")
    env = os.environ.copy()
    env.update({"SCRABBLE_ENGINE": "rust", "MACONDO_CGP_BOT_EXE": str(HELPER),
                "MACONDO_CGP_BOT_TIMEOUT_SIM": "600", "MACONDO_BOT_SIM_THREADS": "4",
                "MACONDO_BOT_MASTER_SEED": (EXP / "M-915_master_seed.txt").read_text().strip(),
                "MITSAKE_NWL23_KLV2_PATH": str(KLV2), "GOMAXPROCS": "4",
                "MITSAKE_SEARCH_PARALLEL_WORKERS": "4",
                "EX043_OPPONENT_VERSION": "Macondo-v0.13.9-SIMMING_BOT-Linux-CGP-M915",
                "MITSAKE_MACONDO_HELPER_TRACE_JSONL": str(arm_dir / "helper_trace.jsonl")})
    for name in ("MACONDO_BOT_SEED", "MACONDO_BOT_DECISION_TIMEOUT_SEC",
                 "MITSAKE_MACONDO_HELPER_CPU_LIMIT_SEC"):
        env.pop(name, None)
    return cmd, env


def run_arm(seed: int, arm: str, folder: Path, started: float) -> dict:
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
    turns = [json.loads(s) for s in (arm_dir / "turns.jsonl").read_text().splitlines() if s] if (arm_dir / "turns.jsonl").exists() else []
    helper = [json.loads(s) for s in (arm_dir / "helper_trace.jsonl").read_text().splitlines() if s] if (arm_dir / "helper_trace.jsonl").exists() else []
    games = panel.get("games_detail", [])
    search_turns = [r for r in turns if r.get("agent_id") == "search"]
    macondo_turns = sum(r.get("agent_id") == "macondo-simming" for r in turns)
    good = (rc == 0 and not timed_out and panel.get("experiment_id") == f"M-915-{arm}"
        and panel.get("seed") == seed and panel.get("lexicon", "").lower() == "nwl23"
        and panel.get("opponent_bot") == "macondo-simming"
        and panel.get("opponent_version") == "Macondo-v0.13.9-SIMMING_BOT-Linux-CGP-M915"
        and panel.get("agent_a") == "search" and panel.get("agent_b") == "macondo-simming"
        and panel.get("games") == 1 and panel.get("scheduled_games") == 1
        and panel.get("truncated_games") == 0 and len(games) == 1
        and panel.get("candidates") == 12 and panel.get("trials") == 8
        and panel.get("search_rollout_depth") == 2
        and panel.get("search_rollout_depth_ms_cap") == 6000.0
        and panel.get("search_candidate_pool") == "equity_score_union"
        and panel.get("search_parallel_rollouts") is True
        and panel.get("search_adaptive_late_game_depth") is (arm == TREATMENT)
        and panel.get("search_adaptive_late_game_depth_plies") == 6
        and games[0].get("seed") == seed and not games[0].get("truncated")
        and games[0].get("end_reason") != "turn_limit" and len(search_turns) > 0
        and len(helper) == macondo_turns
        and all(t.get("returncode") == 0 and not t.get("timed_out")
                and not t.get("cpu_limit_fired") for t in helper))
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
        depth = 6 if arm == TREATMENT and 9 <= unseen <= 14 else 2
        if trace.get("tiles_unseen") != unseen or trace.get("rollout_depth_used") != depth:
            good = False; break
        if trace.get("selected_notation") != row.get("move_notation"):
            good = False; break
    first = next((r for r in search_turns if (r.get("search_decision_diagnostics") or {}).get("decision_index") == 0), None)
    state = None
    if first:
        state = {"public_view": first.get("public_view_before"),
                 "rack": first.get("acting_rack_before"),
                 "root_ids": [(c.get("root_id")) for c in first["search_decision_diagnostics"].get("candidates", [])]}
    return {"integrity_pass": bool(good), "panel": panel, "game": games[0] if games else {},
            "turns": len(turns), "search_turns": len(search_turns), "helper_calls": len(helper),
            "helper_cpu_seconds": sum(t.get("user_cpu_seconds", 0) + t.get("kernel_cpu_seconds", 0) for t in helper),
            "helper_wall_seconds": sum(t.get("wall_seconds", 0) for t in helper),
            "state": state, "elapsed_seconds": elapsed}


def execute() -> dict:
    check_freeze()
    if json.loads(PREFLIGHT.read_text()).get("preflight_pass") is not True:
        raise RuntimeError("M915 preflight missing/failed")
    reservation = json.loads(RESERVATION.read_text())
    if reservation.get("status") != "RESERVED_NOT_INVOKED" or reservation.get("cluster_seeds") != SEEDS:
        raise RuntimeError("seed reservation is not untouched")
    if DATA.exists() or PROGRESS.exists():
        raise RuntimeError("refusing to overwrite M915 artifacts")
    DATA.mkdir(parents=True)
    reservation.update({"status":"IN_PROGRESS", "invoked_seeds":[],
                        "started_at_utc":datetime.now(timezone.utc).isoformat()})
    RESERVATION.write_text(json.dumps(reservation, indent=2) + "\n")
    started = time.monotonic(); valid=[]; invoked=[]; stop="all five clusters passed"
    for i,seed in enumerate(SEEDS):
        cluster=DATA/str(seed); cluster.mkdir()
        invoked.append(seed); reservation["invoked_seeds"]=invoked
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
            paired=(a is not None and b is not None and a["public_view"]==b["public_view"]
                    and a["rack"]==b["rack"] and a["root_ids"]==b["root_ids"])
        safe_arms={arm:{k:rows[arm].get(k) for k in ("integrity_pass","turns","search_turns",
            "helper_calls","helper_cpu_seconds","helper_wall_seconds","state","elapsed_seconds")}
            for arm in rows}
        record={"experiment_id":"M-915","seed":seed,"arm_order":order,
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
    if reservation.get("status")!="COMPLETE_UNANALYZED" or len(records)!=5 or any(r.get("status")!="INTEGRITY_PASS" for r in records):
        raise RuntimeError("integrity closure incomplete; outcome analysis forbidden")
    import scipy.stats as stats
    def ci(v,one=False):
        n=len(v);m=sum(v)/n;sd=float(stats.tstd(v));se=sd/math.sqrt(n);q=float(stats.t.ppf(.95 if one else .975,n-1))
        return {"n":n,"mean":m,"sd":sd,"lower":m-q*se,"upper":m+q*se,"confidence":.95,"one_sided":one}
    clusters=[]; raw={}; per={a:[] for a in ARMS}; all_lat={a:[] for a in ARMS}
    dispatch={a:{"eligible":0,"depth6":0,"depth2":0} for a in ARMS}
    for row in records:
        seed=row["seed"]; sums={}
        for arm in ARMS:
            d=DATA/str(seed)/arm; ar=row["arms"][arm]
            panel=json.loads((d/"panel.json").read_text());game=panel["games_detail"][0]
            turns=[json.loads(s) for s in (d/"turns.jsonl").read_text().splitlines() if s]
            search=[x for x in turns if x.get("agent_id")=="search"]
            all_lat[arm].extend(float(x.get("decision_elapsed_ms",0)) for x in search)
            for x in search:
                t=x.get("search_decision_diagnostics") or {};v=x.get("public_view_before") or {}
                if t.get("schema")=="native-depth2-root-work-v1":
                    u=int(v.get("bag_count",-1))+int(v.get("opponent_rack_size",-1));dep=t.get("rollout_depth_used")
                    dispatch[arm]["depth"+str(dep)]+=1
                    if 9<=u<=14:dispatch[arm]["eligible"]+=1
            process=json.loads((d/"process_record.json").read_text())
            helpers=[json.loads(s) for s in (d/"helper_trace.jsonl").read_text().splitlines() if s]
            record={"spread":game["spread_search"],"thinking_wall_ms":sum(game.get("full_decision_wall_ms_by_decision",[])),
                    "full_game_wall_seconds":game["wall_seconds"],"search_decisions":game["search_decisions"],
                    "depth2_trials_full":game["depth2_trials_full"],"depth2_trials_fallback_depth1":game["depth2_trials_fallback_depth1"],
                    "depth2_cap_hits":game["depth2_cap_hits"],
                    "helper_cpu_seconds":sum(x.get("user_cpu_seconds",0)+x.get("kernel_cpu_seconds",0) for x in helpers),
                    "helper_wall_seconds":sum(x.get("wall_seconds",0) for x in helpers),
                    "panel_cpu_seconds":process.get("panel_process_cpu_seconds",0)}
            per[arm].append(record);sums[arm]=record
            for n in ("panel.json","turns.jsonl","helper_trace.jsonl","process_record.json","command.json","stdout.log","stderr.log"):
                raw[str((d/n).relative_to(OUT))]=sha(d/n)
        clusters.append({"seed":seed,"paired_spread_delta":sums[TREATMENT]["spread"]-sums[CONTROL]["spread"],
                         "thinking_time_ratio":sums[TREATMENT]["thinking_wall_ms"]/max(1,sums[CONTROL]["thinking_wall_ms"])})
    paired=ci([x["paired_spread_delta"] for x in clusters]); logs=[math.log(x["thinking_time_ratio"]) for x in clusters]
    time_upper=math.exp(ci(logs,True)["upper"])
    absolute={a:ci([x["spread"] for x in per[a]]) for a in ARMS}
    score={a:(sum(x["spread"]>0 for x in per[a])+.5*sum(x["spread"]==0 for x in per[a]))/5 for a in ARMS}
    crushed=(sum(x["spread"] for x in per[TREATMENT])/5<=-40 or score[TREATMENT]<=.15)
    def percentile(values,q):
        values=sorted(values)
        return values[round((len(values)-1)*q)] if values else None
    timing={a:{"decision_count":len(all_lat[a]),"decision_elapsed_ms":{"p50":percentile(all_lat[a],.50),
        "p90":percentile(all_lat[a],.90),"p95":percentile(all_lat[a],.95),
        "p99":percentile(all_lat[a],.99),"max":max(all_lat[a]) if all_lat[a] else None},
        "mean_thinking_wall_ms_per_game":sum(x["thinking_wall_ms"] for x in per[a])/5,
        "mean_full_game_wall_seconds":sum(x["full_game_wall_seconds"] for x in per[a])/5,
        "mean_panel_cpu_seconds_per_game":sum(x["panel_cpu_seconds"] for x in per[a])/5,
        "mean_helper_wall_seconds_per_game":sum(x["helper_wall_seconds"] for x in per[a])/5,
        "mean_helper_cpu_seconds_per_game":sum(x["helper_cpu_seconds"] for x in per[a])/5} for a in ARMS}
    result={"experiment_id":"M-915","clusters":clusters,"paired_spread_delta":paired,"absolute_spread":absolute,
            "score_rate":score,"thinking_time_ratio_geomean":math.exp(sum(logs)/len(logs)),"timing":timing,
            "thinking_time_ratio_one_sided95_upper":time_upper,"dispatch":dispatch,
            "summaries":{a:{k:sum(x[k] for x in per[a])/5 for k in per[a][0] if isinstance(per[a][0][k],(int,float))} for a in ARMS},
            "crushed_screen":crushed,"promotion_authorized":False,"raw_sha256":raw}
    (OUT/"analysis.json").write_text(json.dumps(result,indent=2)+"\n")
    (OUT/"results.md").write_text("# M915 exploratory screen results\n\n"+
        f"Paired spread delta: {paired['mean']:.2f} points (95% CI [{paired['lower']:.2f}, {paired['upper']:.2f}]).\n\n"+
        f"Treatment absolute mean: {absolute[TREATMENT]['mean']:.2f}; score rate {score[TREATMENT]:.2f}.\n\n"+
        f"Treatment/control thinking-time ratio: {result['thinking_time_ratio_geomean']:.3f}; one-sided 95% upper {time_upper:.3f}.\n\n"+
        f"Crushed stop: {crushed}. This five-game-per-arm screen is exploratory only; no promotion or superiority claim is authorized.\n")
    reservation.update({"status":"COMPLETE_ANALYZED","outcome_analysis_performed":True,
        "closed_at_utc":datetime.now(timezone.utc).isoformat(),"analysis_disposition":"exploratory only; promotion prohibited"})
    RESERVATION.write_text(json.dumps(reservation,indent=2)+"\n")
    return {"paired_spread_delta":paired,"time_ratio_upper":time_upper,"crushed_screen":crushed}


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
