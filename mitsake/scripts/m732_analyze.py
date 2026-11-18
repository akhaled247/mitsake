"""One-shot preregistered M732 paired spread analysis. Run once after complete collection."""
from __future__ import annotations
import hashlib, json
from pathlib import Path
import numpy as np

ROOT=Path(__file__).resolve().parents[2]
EXP=ROOT/"ai-vault-scrabble"/"AI_Vault"/"experiments"
MANIFEST=EXP/"M-732_collection_manifest.json"
OUT=EXP/"M-732_strength_analysis.json"
BASES={"macondo-hasty":20296878,"macondo-simming":20296908}
CONTROL="max-score"
TREATMENTS=("shared-t4","hasty-t2","simming-t6")
ARMS=(CONTROL,*TREATMENTS)
REPLY_EVAL={"max-score":"max_score","shared-t4":"equity_softmax_stream",
            "hasty-t2":"equity_softmax_hasty_stream","simming-t6":"equity_softmax_simming_stream"}
BOOT_REPS=20000
BOOT_SEED=72820261117
THRESHOLD=8.0


def sha(path:Path)->str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def bootstrap(profile_deltas:dict[str,list[float]], seed:int)->list[float]:
    rng=np.random.Generator(np.random.PCG64(seed))
    profiles=sorted(profile_deltas)
    arrays={p:np.asarray(profile_deltas[p],dtype=float) for p in profiles}
    draws=np.empty(BOOT_REPS)
    for i in range(BOOT_REPS):
        draws[i]=np.mean([np.mean(rng.choice(arrays[p],size=len(arrays[p]),replace=True)) for p in profiles])
    return [float(x) for x in np.quantile(draws,[0.025,0.975])]


def read_panel(row:dict, profile:str, arm:str)->tuple[dict,list[dict]]:
    panel=Path(row["panel_path"]); worker=Path(row["worker_state_path"])
    if row.get("status")!="COMPLETE" or row.get("worker_status")!="COMPLETE":
        raise AssertionError((profile,arm,"arm incomplete",row.get("status"),row.get("worker_status")))
    for field,path in (("panel_sha256",panel),("panel_log_sha256",Path(row["panel_log_path"])),
                       ("supervisor_log_sha256",Path(row["supervisor_log_path"])),
                       ("worker_state_sha256",worker)):
        if not path.is_file() or row.get(field)!=sha(path):
            raise AssertionError((profile,arm,"artifact digest",field))
    doc=json.loads(panel.read_text(encoding="utf-8"))
    if (doc.get("opponent_bot")!=profile or doc.get("opponent_version")!="v0.13.9+NWL23.kwg+cgp-bot"
        or str(doc.get("lexicon_label",doc.get("lexicon",""))).lower()!="nwl23"
        or doc.get("truncated_games",0)!=0):
        raise AssertionError((profile,arm,"pinned runtime or truncation mismatch"))
    games=doc.get("games_detail")
    expected=list(range(BASES[profile],BASES[profile]+30))
    if not isinstance(games,list) or len(games)!=30 or [int(g["seed"]) for g in games]!=expected:
        raise AssertionError((profile,arm,"seed/game coverage"))
    for index,game in enumerate(games):
        if game.get("truncated") or not game.get("end_reason") or game.get("end_reason")=="turn_limit":
            raise AssertionError((profile,arm,"incomplete game",game.get("seed")))
        if "spread_search" not in game or game.get("index")!=index or "agent_a_starts" not in game:
            raise AssertionError((profile,arm,"missing score/seat"))
        if (game.get("score_a") is None or game.get("score_b") is None
            or float(game["spread_search"])!=float(game["score_a"])-float(game["score_b"])):
            raise AssertionError((profile,arm,"score/spread mismatch",game.get("seed")))
        if game["agent_a_starts"]!=(index%2==0):
            raise AssertionError((profile,arm,"unexpected alternating seat schedule",index))
    return doc,games


def summarize_resources(doc:dict, games:list[dict])->dict:
    decisions=sum(int(g.get("search_decisions",0)) for g in games)
    cap_hits=sum(int(g.get("depth2_cap_hits",0)) for g in games)
    full_trials=sum(int(g.get("depth2_trials_full",0)) for g in games)
    fallback_trials=sum(int(g.get("depth2_trials_fallback_depth1",0)) for g in games)
    latencies=[float(ms) for g in games for ms in g.get("full_decision_wall_ms_by_decision",[])]
    if decisions<=0 or len(latencies)!=decisions:
        raise AssertionError("per-decision search timing coverage is incomplete")
    return {
        "games":len(games),"search_decisions":decisions,"depth2_cap_hits":cap_hits,
        "depth2_cap_hit_fraction":cap_hits/decisions,"depth2_trials_full":full_trials,
        "depth2_trials_fallback_depth1":fallback_trials,
        "search_rollout_elapsed_ms":sum(float(g.get("search_rollout_elapsed_ms",0.0)) for g in games),
        "decision_wall_ms_median":float(np.quantile(latencies,0.50)),
        "decision_wall_ms_p95":float(np.quantile(latencies,0.95)),
        "decision_wall_ms_max":max(latencies),
        "decisions_over_6000ms":sum(ms>6000.0 for ms in latencies),
        "panel_total_wall_seconds":float(doc.get("total_wall_seconds",0.0)),
    }


def main()->int:
    if OUT.exists(): raise FileExistsError(OUT)
    manifest=json.loads(MANIFEST.read_text(encoding="utf-8"))
    if manifest.get("experiment")!="M732" or manifest.get("status")!="COMPLETE":
        raise RuntimeError("M732 collection must be complete before analysis")
    rows={(r["profile"],r["arm"]):r for r in manifest["arms"]}
    expected_rows={(p,a) for p in BASES for a in ARMS}
    if len(manifest["arms"])!=len(expected_rows) or set(rows)!=expected_rows:
        raise AssertionError("collection manifest arm schedule mismatch")
    profiles={};source_hashes={};game_maps_by_profile={}
    for profile in BASES:
        games_by_arm={}
        for arm in ARMS:
            row=rows[(profile,arm)]
            doc,games=read_panel(row,profile,arm)
            games_by_arm[arm]={int(g["seed"]):g for g in games}
            source_hashes[f"{profile}/{arm}"]={
                "panel_sha256":sha(Path(row["panel_path"])),
                "panel_log_sha256":sha(Path(row["panel_log_path"])),
                "supervisor_log_sha256":sha(Path(row["supervisor_log_path"])),
                "worker_state_sha256":sha(Path(row["worker_state_path"])),
            }
            expected_tau={"max-score":10.0,"shared-t4":4.0,"hasty-t2":10.0,"simming-t6":10.0}[arm]
            if (doc.get("search_reply_eval")!=REPLY_EVAL[arm]
                or doc.get("search_rollout_depth_ms_cap")!=6000
                or doc.get("search_rollout_depth")!=2
                or doc.get("search_candidate_pool")!="equity_score_union"
                or doc.get("search_rollout_utility")!="legacy"
                or doc.get("candidates")!=12 or doc.get("trials")!=8
                or doc.get("search_depth2_reply_tau")!=expected_tau):
                raise AssertionError((profile,arm,"search configuration mismatch"))
        seeds=sorted(games_by_arm[CONTROL])
        for arm in TREATMENTS:
            if sorted(games_by_arm[arm])!=seeds:
                raise AssertionError((profile,arm,"paired seeds mismatch"))
        for seed in seeds:
            seats={arm:games_by_arm[arm][seed]["agent_a_starts"] for arm in ARMS}
            if len(set(seats.values()))!=1:
                raise AssertionError((profile,seed,"seat schedule mismatch",seats))
        game_maps_by_profile[profile]=games_by_arm
        profiles[profile]={
            "seed_count":len(seeds),
            "control_mean_spread":float(np.mean([games_by_arm[CONTROL][s]["spread_search"] for s in seeds])),
            "treatments":{},
            "arm_resources":{},
        }
        for arm in ARMS:
            report,_=read_panel(rows[(profile,arm)],profile,arm)
            profiles[profile]["arm_resources"][arm]=summarize_resources(
                report,list(games_by_arm[arm].values()))
    comparisons={}
    global_runtime_gate=all(
        profiles[p]["arm_resources"][candidate]["decisions_over_6000ms"]==0
        for p in BASES for candidate in ARMS
    )
    for arm in TREATMENTS:
        deltas={}
        for profile in BASES:
            games_by_arm=game_maps_by_profile[profile]
            seeds=sorted(games_by_arm[CONTROL])
            d=[float(games_by_arm[arm][s]["spread_search"]-games_by_arm[CONTROL][s]["spread_search"]) for s in seeds]
            deltas[profile]=d
            profiles[profile]["treatments"][arm]={"mean_paired_spread":float(np.mean(d)),"paired_deltas":d}
        aggregate=float(np.mean([np.mean(deltas[p]) for p in sorted(deltas)]))
        ci=bootstrap(deltas,BOOT_SEED)
        profile_ci={p:bootstrap({p:deltas[p]},BOOT_SEED+(1 if p=="macondo-hasty" else 2)) for p in sorted(deltas)}
        runtime_gate=global_runtime_gate
        advancement=(runtime_gate and arm in {"hasty-t2","simming-t6"} and aggregate>=THRESHOLD
                     and ci[0]>0 and all(bounds[1]>=0 for bounds in profile_ci.values()))
        comparisons[arm]={"equal_profile_mean_paired_spread":aggregate,"bootstrap_ci95":ci,
                          "profile_ci95":profile_ci,"advancement_signal":advancement,
                          "runtime_gate_pass":runtime_gate,
                          "evidence_against":runtime_gate and arm in {"hasty-t2","simming-t6"} and ci[1]<=0,
                          "diagnostic_only":arm=="shared-t4","paired_deltas_by_profile":deltas}
        for profile in BASES:
            profiles[profile]["treatments"][arm]["bootstrap_ci95_profile_seeded"]=profile_ci[profile]
    result={"experiment":"M732","status":"ANALYZED","integrity":"PASS",
            "primary_metric":"treatment-minus-max-score final spread paired by seed; equal profile weighting",
            "bootstrap_replicates":BOOT_REPS,"bootstrap_seed":BOOT_SEED,
            "advancement_threshold_spread":THRESHOLD,"profiles":profiles,
            "comparisons":comparisons,"artifacts":source_hashes,
            "collection_manifest_sha256":sha(MANIFEST),
            "interpretation":"Exploratory strength evidence only; no champion or production-default promotion."}
    OUT.write_text(json.dumps(result,indent=2,sort_keys=True)+"\n",encoding="utf-8")
    print(json.dumps({"status":result["status"],"integrity":result["integrity"],
        "comparisons":{k:{q:v[q] for q in ("equal_profile_mean_paired_spread","bootstrap_ci95","advancement_signal","evidence_against")} for k,v in comparisons.items()},
        "artifact":str(OUT)},indent=2))
    return 0

if __name__=="__main__": raise SystemExit(main())
