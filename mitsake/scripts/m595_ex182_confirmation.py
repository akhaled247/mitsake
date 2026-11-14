from __future__ import annotations
import hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
EXP=ROOT/"ai-vault-scrabble"/"AI_Vault"/"experiments"
SEEDS=set(range(20270233,20270253))
def main():
 f=json.loads((EXP/"M-595_implementation_freeze.json").read_text(encoding="utf-8")); bad=[]
 for x in f["files"]:
  b=(ROOT/x["path"]).read_bytes()
  if hashlib.sha256(b).hexdigest()!=x["sha256"] or len(b)!=x["bytes"]: bad.append(x["path"])
 arms={}; panels={}
 for arm,pool in (("control","equity_score_union"),("treatment","equity4_score8_budget96")):
  d=json.loads((EXP/f"M-595_{arm}_panel.json").read_text(encoding="utf-8")); gs=d["games_detail"]; log=(EXP/f"M-595_{arm}_panel.log").read_text(encoding="utf-8",errors="replace").lower()
  errors={x:log.count(x) for x in ("error","failed","failure","timeout","panic","traceback")}
  checks={"games":d.get("games")==20 and d.get("scheduled_games")==20,"seeds":{int(g["seed"]) for g in gs}==SEEDS and len(gs)==20,"terminal":all(not g["truncated"] and g["end_reason"]=="playout" for g in gs),"no_truncated_games":d.get("truncated_games")==0,"candidate_pool":d.get("search_candidate_pool")==pool,"official_rollout_cap":d.get("search_rollout_depth_ms_cap")==1200,"no_total_decision_override":d.get("search_total_decision_deadline_ms") is None,"no_reserve_override":d.get("search_decision_deadline_reserve_ms")==0,"no_cooperative_movegen_override":d.get("search_cooperative_movegen_deadline") is False,"court_settings":d.get("search_rollout_depth")==2 and d.get("candidates")==12 and d.get("trials")==8 and d.get("search_reply_eval")=="max_score" and d.get("search_rollout_utility")=="legacy" and d.get("search_exact_endgame_tile_threshold")==6,"opponent":d.get("opponent_version")=="v0.13.9+NWL23.kwg+cgp-bot","clean_log":not any(errors.values())}
  arms[arm]={"checks":checks,"pass":all(checks.values()),"error_log_matches":errors,"seeds":[int(g["seed"]) for g in gs]};panels[arm]=d
 total=sum(float(d["total_wall_seconds"]) for d in panels.values())
 valid=not bad and total<=14400 and all(x["pass"] for x in arms.values())
 audit={"experiment_id":"M-595","frozen_hash_failures":bad,"arms":arms,"combined_panel_wall_seconds":total,"cap_seconds":14400,"integrity_passed":bool(valid),"outcome_analysis_permitted":bool(valid)}
 (EXP/"M-595_integrity_audit.json").write_text(json.dumps(audit,indent=2)+"\n",encoding="utf-8")
 if not valid: raise SystemExit("M595 integrity failure; no outcome summary produced")
 t=panels["treatment"];c=panels["control"]; tg={int(g["seed"]):g for g in t["games_detail"]};cg={int(g["seed"]):g for g in c["games_detail"]}
 paired={str(s):float(tg[s]["spread_search"])-float(cg[s]["spread_search"]) for s in sorted(SEEDS)}
 out={"experiment_id":"M-595","integrity_passed":True,"treatment":{"mean_spread":float(t["mean_spread"]),"spread_ci95":t["spread_ci95"],"wins":int(t["wins"]),"draws":int(t["draws"]),"losses":int(t["losses"]),"score_rate":float(t["score_rate"]),"games":int(t["games"]),"depth2_trials_full_total":sum(int(g["depth2_trials_full"]) for g in tg.values()),"depth2_trials_fallback_total":sum(int(g["depth2_trials_fallback_depth1"]) for g in tg.values()),"decisions":sum(int(g["search_decisions"]) for g in tg.values()),"decision_overruns":sum(int(g["decision_deadline_overrun_count"]) for g in tg.values()),"max_decision_wall_ms":max((max(g["full_decision_wall_ms_by_decision"],default=0) for g in tg.values()),default=0),"wall_seconds":float(t["total_wall_seconds"])},"control":{"mean_spread":float(c["mean_spread"]),"spread_ci95":c["spread_ci95"],"wins":int(c["wins"]),"draws":int(c["draws"]),"losses":int(c["losses"]),"score_rate":float(c["score_rate"]),"games":int(c["games"]),"depth2_trials_full_total":sum(int(g["depth2_trials_full"]) for g in cg.values()),"decisions":sum(int(g["search_decisions"]) for g in cg.values()),"decision_overruns":sum(int(g["decision_deadline_overrun_count"]) for g in cg.values()),"max_decision_wall_ms":max((max(g["full_decision_wall_ms_by_decision"],default=0) for g in cg.values()),default=0),"wall_seconds":float(c["total_wall_seconds"])},"paired_treatment_minus_control":{"mean":sum(paired.values())/len(paired),"positive_pairs":sum(v>0 for v in paired.values()),"negative_pairs":sum(v<0 for v in paired.values()),"per_seed":paired},"official_significant_win_gate":bool(float(t["mean_spread"])>=8 and float(t["spread_ci95"][0])>0),"official_gate_threshold":{"mean_spread_at_least":8,"spread_ci95_lower_greater_than":0},"promotion_claim":False}
 (EXP/"M-595_results.json").write_text(json.dumps(out,indent=2)+"\n",encoding="utf-8")
 print(json.dumps({"integrity":"PASS","treatment_mean":out["treatment"]["mean_spread"],"treatment_ci95":out["treatment"]["spread_ci95"],"official_gate_pass":out["official_significant_win_gate"],"paired_delta_mean":out["paired_treatment_minus_control"]["mean"]},indent=2))
if __name__=="__main__":main()
