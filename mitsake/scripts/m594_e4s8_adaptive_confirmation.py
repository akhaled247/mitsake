from __future__ import annotations
import hashlib,json
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[2]
EXP=ROOT/"ai-vault-scrabble"/"AI_Vault"/"experiments"
SEEDS=set(range(20270213,20270233))
ARMS=("control","fixed","adaptive")
REPS=20_000
BOOTSTRAP_SEED=594
def main():
 frozen=json.loads((EXP/"M-594_implementation_freeze.json").read_text(encoding="utf-8"))
 hash_fail=[]
 for x in frozen["files"]:
  b=(ROOT/x["path"]).read_bytes()
  if hashlib.sha256(b).hexdigest()!=x["sha256"] or len(b)!=x["bytes"]: hash_fail.append(x["path"])
 panels={}; checks={}; details={}
 for arm in ARMS:
  d=json.loads((EXP/f"M-594_{arm}_panel.json").read_text(encoding="utf-8")); gs=d["games_detail"]; diag=d.get("search_diagnostics",{})
  seeds=[int(g["seed"]) for g in gs]
  log=(EXP/f"M-594_{arm}_panel.log").read_text(encoding="utf-8",errors="replace").lower()
  errors={x:log.count(x) for x in ("error","failed","failure","timeout","panic","traceback")}
  row={"games":d.get("games")==20 and d.get("scheduled_games")==20,"seeds":set(seeds)==SEEDS and len(seeds)==20,"terminal":all(not g["truncated"] and g["end_reason"]=="playout" for g in gs),"no_truncation":d.get("truncated_games")==0,"no_overruns":diag.get("decision_deadline_overrun_count",0)==0,"pool":d.get("search_candidate_pool")=={"control":"equity_score_union","fixed":"equity4_score8","adaptive":"equity4_score8_budget96"}[arm],"clock":d.get("search_rollout_depth_ms_cap")==1200 and d.get("search_total_decision_deadline_ms")==1200 and d.get("search_decision_deadline_reserve_ms")==400 and d.get("search_cooperative_movegen_deadline") is True,"opponent":d.get("opponent_version")=="v0.13.9+NWL23.kwg+cgp-bot","clean_log":not any(errors.values()),"telemetry":bool(diag)}
  checks[arm]={"checks":row,"pass":all(row.values()),"error_log_matches":errors,"seeds":seeds}
  panels[arm]=d
  details[arm]=gs
 allpass=not hash_fail and all(x["pass"] for x in checks.values()) and sum(float(panels[a]["total_wall_seconds"]) for a in ARMS)<=14400
 audit={"experiment_id":"M-594","frozen_hash_failures":hash_fail,"arms":checks,"total_panel_wall_seconds":sum(float(panels[a]["total_wall_seconds"]) for a in ARMS),"combined_cap_seconds":14400,"all_arms_pass":bool(allpass),"outcome_analysis_permitted":bool(allpass)}
 (EXP/"M-594_integrity_audit.json").write_text(json.dumps(audit,indent=2)+"\n",encoding="utf-8")
 if not allpass: raise SystemExit("M594 integrity failed; no outcome analysis performed")
 byarm={a:{int(g["seed"]):g for g in details[a]} for a in ARMS}
 def contrast(left,right):
  delta=np.asarray([float(byarm[left][s]["spread_search"])-float(byarm[right][s]["spread_search"]) for s in sorted(SEEDS)])
  rng=np.random.default_rng(BOOTSTRAP_SEED)
  idx=rng.integers(0,len(delta),size=(REPS,len(delta)))
  ci=np.quantile(delta[idx].mean(axis=1),[.025,.975])
  return {"mean":float(delta.mean()),"median":float(np.median(delta)),"ci95_percentile":[float(ci[0]),float(ci[1])],"positive_pairs":int((delta>0).sum()),"negative_pairs":int((delta<0).sum()),"per_seed":{str(s):float(byarm[left][s]["spread_search"])-float(byarm[right][s]["spread_search"]) for s in sorted(SEEDS)}}
 summaries={}
 for arm in ARMS:
  d=panels[arm]; diag=d["search_diagnostics"]
  summaries[arm]={"wins":int(d["wins"]),"draws":int(d["draws"]),"losses":int(d["losses"]),"score_rate":float(d["score_rate"]),"mean_spread":float(d["mean_spread"]),"spread_ci95":d["spread_ci95"],"full_trials":int(diag.get("depth2_trials_full_total",0)),"fallback_trials":int(diag.get("depth2_trials_fallback_depth1_total",0)),"cap_hits":int(diag.get("depth2_cap_hits_total",0)),"decisions":sum(int(g["search_decisions"]) for g in details[arm]),"mean_search_ms_per_decision":float(diag.get("mean_search_ms_per_decision",0)),"panel_wall_seconds":float(d["total_wall_seconds"]) }
 primary=contrast("adaptive","control"); secondary=contrast("adaptive","fixed")
 result={"experiment_id":"M-594","integrity_passed":True,"primary_adaptive_minus_control":primary,"primary_gate_pass":primary["mean"]>0 and primary["ci95_percentile"][0]>0,"secondary_adaptive_minus_fixed":secondary,"secondary_gate_pass":secondary["mean"]>0 and secondary["ci95_percentile"][0]>0,"arms":summaries,"bootstrap_replicates":REPS,"bootstrap_seed":BOOTSTRAP_SEED,"promotion_claim":False}
 (EXP/"M-594_results.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
 print(json.dumps({"integrity":"PASS","primary_mean":primary["mean"],"primary_ci95":primary["ci95_percentile"],"primary_gate_pass":result["primary_gate_pass"],"secondary_mean":secondary["mean"],"secondary_ci95":secondary["ci95_percentile"],"secondary_gate_pass":result["secondary_gate_pass"]},indent=2))
if __name__=="__main__":main()
