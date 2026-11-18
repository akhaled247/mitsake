"""Integrity-first root-cluster analysis of M726 independent validation values."""
from __future__ import annotations
import hashlib,json,random
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[2];EXP=ROOT/"ai-vault-scrabble"/"AI_Vault"/"experiments"
FREEZE=EXP/"M-726_implementation_freeze.json";RESERVE=EXP/"M-726_seed_reservation.json"
COHORT=EXP/"M-726_target_cohort.json";RESULTS=EXP/"M-726_target_results.json"
ROWS=EXP/"M-726_target_rows.jsonl";OUT=EXP/"M-726_target_analysis.json"
BOOTSTRAPS,BOOT_SEED=10000,7260901
def sha(b):return hashlib.sha256(b).hexdigest()
def canon(v):return sha(json.dumps(v,sort_keys=True,separators=(",",":")).encode())
def checked(path,status,field):
 d=json.loads(path.read_text(encoding="utf-8"));b=dict(d);claim=b.pop(field,None)
 if d.get("status")!=status or claim!=canon(b):raise RuntimeError(f"M726 checksum/status invalid: {path.name}")
 return d
def ci(values):
 rng=random.Random(BOOT_SEED);n=len(values)
 samples=[sum(values[rng.randrange(n)] for _ in range(n))/n for _ in range(BOOTSTRAPS)]
 lo,hi=np.quantile(np.asarray(samples),[.025,.975],method="linear")
 return [float(lo),float(hi)]
def main():
 if OUT.exists():raise FileExistsError("refusing to overwrite M726 analysis")
 freeze=checked(FREEZE,"FROZEN_PRE_COLLECTION","freeze_sha256")
 reservation=checked(RESERVE,"RESERVED_PRE_COLLECTION","reservation_sha256")
 cohort=checked(COHORT,"COHORT_FROZEN","cohort_sha256")
 results=checked(RESULTS,"COMPLETE","results_sha256")
 if (len(cohort.get("roots",[]))!=20 or len(results.get("roots",[]))!=20
  or results.get("total_calls")!=12800 or results.get("implementation_freeze_sha256")!=sha(FREEZE.read_bytes())
  or results.get("seed_reservation_sha256")!=sha(RESERVE.read_bytes())
  or results.get("cohort_sha256")!=cohort.get("cohort_sha256")
  or reservation.get("seed_frame")!=cohort.get("seed_frame")):
  raise RuntimeError("M726 artifact linkage or total sample count failed")
 rows=[json.loads(x) for x in ROWS.read_text(encoding="utf-8").splitlines() if x]
 if len(rows)!=20 or rows!=results["roots"]:raise RuntimeError("M726 JSONL/final results mismatch")
 sources={(int(r["source_seed"]),int(r["turn_index"])):r for r in cohort["roots"]}
 if len(sources)!=20:raise RuntimeError("M726 source root identities collide")
 deltas=[];seats={0:0,1:0};profiles={};controls=[];treatments=[];overlaps=[];runtimes=[];legal=[]
 worlds=set();evaluators=set();calls=0;best_union_agree=0
 for row in rows:
  rid=(int(row["source_seed"]),int(row["turn_index"]));source=sources.get(rid)
  if source is None or int(row["search_seat"])!=int(source["search_seat"]):raise RuntimeError("M726 result root/source mismatch")
  check=row["support_checks"]
  if (not check.get("passed") or not check.get("python_rust_legal_sets_equal")
      or not check.get("control_is_legal") or not check.get("treatment_is_legal")
      or check.get("treatment_count_expected") is not True):raise RuntimeError("M726 support integrity failed")
  ca,ta=row["control_actions"],row["treatment_actions"]
  if len(ca)!=row["support_checks"]["control_action_count"] or not 1<=len(ca)<=12 or len(ta)!=12:raise RuntimeError("M726 support widths invalid")
  cc,tc=row["control_counts"],row["treatment_counts"]
  if len(cc)!=len(ca) or len(tc)!=12 or sum(cc)!=192 or sum(tc)!=192 or max(cc)-min(cc)>1 or max(tc)-min(tc)>1:raise RuntimeError("M726 allocation invalid")
  cm,tm=row["control_discovery_means"],row["treatment_discovery_means"]
  if len(cm)!=len(ca) or len(tm)!=12 or any(not np.isfinite(float(x)) for x in cm+tm):raise RuntimeError("M726 discovery means invalid")
  ci0=max(range(len(cm)),key=lambda i:(cm[i],-i));ti0=max(range(len(tm)),key=lambda i:(tm[i],-i))
  if ci0!=row["control_choice"] or ti0!=row["treatment_choice"]:raise RuntimeError("M726 discovery winner does not recompute")
  cv,tv,pd=row["control_validation_values"],row["treatment_validation_values"],row["paired_validation_differences"]
  if len(cv)!=128 or len(tv)!=128 or len(pd)!=128 or any(not np.isfinite(float(x)) for x in cv+tv+pd):raise RuntimeError("M726 validation arrays invalid")
  expected=[float(t)-float(c) for c,t in zip(cv,tv)]
  if any(abs(a-b)>1e-9 for a,b in zip(pd,expected)):raise RuntimeError("M726 paired validation deltas fail recomputation")
  delta=float(np.mean(expected))
  if abs(delta-row["treatment_minus_control_validation_mean"])>1e-9:raise RuntimeError("M726 root delta summary mismatch")
  dw=row["discovery_world_ids"];vw=row["validation_world_ids"];de=row["discovery_evaluator_ids"];ve=row["validation_evaluator_ids"]
  need=max(max(cc),max(tc))
  if any(len(x)!=need or len(set(x))!=need for x in (dw,de)) or any(len(x)!=128 or len(set(x))!=128 for x in (vw,ve)) or set(dw)&set(vw) or set(de)&set(ve):raise RuntimeError("M726 within-root stream IDs invalid")
  if worlds.intersection(dw+vw) or evaluators.intersection(de+ve):raise RuntimeError("M726 stream IDs reused across roots")
  worlds.update(dw+vw);evaluators.update(de+ve)
  overlap=int(row["overlap_count"]);overlaps.append(overlap/len(ca))
  if len(ca)!=12:controls.append(len(ca))
  treatments.append(len(ta));runtimes.append(float(row["elapsed_seconds"]));legal.append(int(row["legal_count"]))
  seats[int(row["search_seat"])]+=1;profiles[str(row["opponent_profile"])]=profiles.get(str(row["opponent_profile"]),0)+1
  if ca[ci0]==ta[ti0]:best_union_agree+=1
  if row["calls"]!=640 or row["validation_calls"]!=256 or row["total_calls"]!=640:raise RuntimeError("M726 call count mismatch")
  calls+=int(row["calls"]);deltas.append(delta)
 mean=float(np.mean(deltas));interval=ci(deltas)
 if len(deltas)>=16 and mean>=1 and interval[0]>0:disposition="ADVANCE_DIAGNOSTIC"
 elif len(deltas)>=16 and interval[1]<0:disposition="EVIDENCE_AGAINST"
 else:disposition="INCONCLUSIVE"
 report={"experiment":"M726","status":"INTEGRITY_PASS","disposition":disposition,"roots":len(deltas),
  "total_native_calls":calls,"treatment_minus_control_validation_mean":mean,
  "root_bootstrap_ci95":interval,"root_delta_median":float(np.median(deltas)),
  "control_underfilled_root_count":sum(n<12 for n in [r["support_checks"]["control_action_count"] for r in rows]),
  "control_count_min_max":[min(r["support_checks"]["control_action_count"] for r in rows),max(r["support_checks"]["control_action_count"] for r in rows)],
  "treatment_count_min_max":[min(treatments),max(treatments)],"mean_control_treatment_overlap_fraction":float(np.mean(overlaps)),
  "same_discovery_winner_action_rate":best_union_agree/len(rows),"search_seats":seats,"source_profiles":profiles,
  "legal_count_min_max":[min(legal),max(legal)],"root_runtime_p95_seconds":float(np.quantile(runtimes,.95)),
  "bootstrap_replicates":BOOTSTRAPS,"bootstrap_seed":BOOT_SEED,
  "integrity":{"cohort/result/freeze links":True,"legal-set and candidate legality parity":True,
   "balanced equal 192-call discovery arms":True,"independent paired 128-world validation":True,
   "finite values and choices recomputed":True,"world/evaluator identities disjoint within/across roots":True}}
 report["analysis_sha256"]=canon(report);OUT.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
 print(json.dumps(report,indent=2))
if __name__=="__main__":main()
