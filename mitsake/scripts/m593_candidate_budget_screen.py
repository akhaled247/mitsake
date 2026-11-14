from __future__ import annotations
import json, math
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
EXP=ROOT/"ai-vault-scrabble"/"AI_Vault"/"experiments"
ARMS=("control","fixed","adaptive")
SEEDS=set(range(20270208,20270213))
def main():
 panels={}; armchecks={}; all_pass=True
 for arm in ARMS:
  d=json.loads((EXP/f"M-593_{arm}_panel.json").read_text(encoding="utf-8")); games=d["games_detail"]
  seeds=[int(g["seed"]) for g in games]
  log=(EXP/f"M-593_{arm}_panel.log").read_text(encoding="utf-8",errors="replace").lower()
  errors={x:log.count(x) for x in ("error","failed","failure","timeout","panic","traceback")}
  diag=d.get("search_diagnostics",{})
  checks={"five_games":d.get("games")==5 and d.get("scheduled_games")==5,"exact_seeds":set(seeds)==SEEDS and len(seeds)==5,"terminal":all(not g["truncated"] and g["end_reason"]=="playout" for g in games),"no_truncation":d.get("truncated_games")==0,"no_overruns":diag.get("decision_deadline_overrun_count",0)==0,"pool":{"control":"equity_score_union","fixed":"equity4_score8","adaptive":"equity4_score8_budget96"}[arm]==d.get("search_candidate_pool"),"fixed_clock":d.get("search_total_decision_deadline_ms")==1200 and d.get("search_rollout_depth_ms_cap")==1200 and d.get("search_decision_deadline_reserve_ms")==400 and d.get("search_cooperative_movegen_deadline") is True,"opponent":d.get("opponent_version")=="v0.13.9+NWL23.kwg+cgp-bot","clean_log":not any(errors.values()),"telemetry":bool(diag)}
  armchecks[arm]={"checks":checks,"pass":all(checks.values()),"log_error_matches":errors,"games":len(games),"seeds":seeds}
  all_pass &= armchecks[arm]["pass"]
 audit={"experiment_id":"M-593","arms":armchecks,"all_arms_pass":bool(all_pass),"outcome_analysis_permitted":bool(all_pass)}
 (EXP/"M-593_integrity_audit.json").write_text(json.dumps(audit,indent=2)+"\n",encoding="utf-8")
 if not all_pass: raise SystemExit("M593 integrity gate failed; no outcome analysis performed")
 for arm in ARMS:
  d=json.loads((EXP/f"M-593_{arm}_panel.json").read_text(encoding="utf-8")); gs=d["games_detail"]; diag=d["search_diagnostics"]
  records=[r for g in gs for r in g.get("depth2_decision_budget_records",[])]
  panels[arm]={"games":int(d["games"]),"wins":int(d["wins"]),"draws":int(d["draws"]),"losses":int(d["losses"]),"score_rate":float(d["score_rate"]),"mean_spread":float(d["mean_spread"]),"spread_ci95":d["spread_ci95"],"decisions":int(diag["games_with_search_diagnostics"] and sum(int(g["search_decisions"]) for g in gs)),"full_trials":int(diag.get("depth2_trials_full_total",0)),"fallback_trials":int(diag.get("depth2_trials_fallback_depth1_total",0)),"movegen_interruptions":int(diag.get("movegen_deadline_interruptions_total",0)),"cap_hit_fraction":float(diag.get("depth2_cap_hit_fraction",0.0)),"mean_search_ms_per_decision":float(diag.get("mean_search_ms_per_decision",0.0)),"panel_wall_seconds":float(d["total_wall_seconds"]),"budget_records":len(records),"mean_root_count":(sum(int(x["root_count"]) for x in records)/len(records) if records else None),"root_count_distribution":{str(n):sum(int(x["root_count"])==n for x in records) for n in sorted({int(x["root_count"]) for x in records})},"mean_requested_root_trials":(sum(int(x["requested_calls"]) for x in records)/len(records) if records else None)}
 fixed=panels["fixed"]; adaptive=panels["adaptive"]
 relative=(adaptive["full_trials"]/adaptive["decisions"])/(fixed["full_trials"]/fixed["decisions"]) - 1.0
 mechanism_pass=relative>=0.15 and (adaptive["full_trials"]/adaptive["decisions"])>(fixed["full_trials"]/fixed["decisions"]) and adaptive["budget_records"]>0 and fixed["budget_records"]>0
 result={"experiment_id":"M-593","integrity_passed":True,"arms":panels,"adaptive_vs_fixed_completed_full_trials_per_decision_relative_change":relative,"mechanism_gate_pass":bool(mechanism_pass),"strategic_strength_inference":False,"scope":"mechanism screen only; five games/arm; no significance or promotion claim"}
 (EXP/"M-593_results.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
 print(json.dumps({"integrity":"PASS","full_trials_per_decision":{a:round(v["full_trials"]/v["decisions"],2) for a,v in panels.items()},"adaptive_relative_change":round(relative,4),"mechanism_gate_pass":bool(mechanism_pass)},indent=2))
if __name__=="__main__": main()
