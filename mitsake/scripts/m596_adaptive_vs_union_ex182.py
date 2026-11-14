from __future__ import annotations
import hashlib, json, math, statistics
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
EXP=ROOT/"ai-vault-scrabble"/"AI_Vault"/"experiments"
SEEDS=set(range(20270253,20270273))
TCRIT_DF19=2.093024054
def main():
    frozen=json.loads((EXP/"M-596_implementation_freeze.json").read_text(encoding="utf-8")); bad=[]
    for item in frozen["files"]:
        data=(ROOT/item["path"]).read_bytes()
        if hashlib.sha256(data).hexdigest()!=item["sha256"] or len(data)!=item["bytes"]: bad.append(item["path"])
    panels={}; checks={}
    for arm,pool in (("control","equity_score_union"),("treatment","equity4_score8_budget96")):
        d=json.loads((EXP/f"M-596_{arm}_panel.json").read_text(encoding="utf-8")); gs=d["games_detail"]
        log=(EXP/f"M-596_{arm}_panel.log").read_text(encoding="utf-8",errors="replace").lower()
        errors={w:log.count(w) for w in ("error","failed","failure","timeout","panic","traceback")}
        seeds=[int(g["seed"]) for g in gs]
        ck={"games":d.get("games")==20 and d.get("scheduled_games")==20,"seeds":len(gs)==20 and set(seeds)==SEEDS,"terminal":all(not g["truncated"] and g["end_reason"]=="playout" for g in gs),"no_truncated":d.get("truncated_games")==0,"pool":d.get("search_candidate_pool")==pool,"official_cap":d.get("search_rollout_depth_ms_cap")==1200,"no_total_deadline":d.get("search_total_decision_deadline_ms") is None,"no_reserve":d.get("search_decision_deadline_reserve_ms")==0,"no_cooperative_override":d.get("search_cooperative_movegen_deadline") is False,"court":d.get("search_rollout_depth")==2 and d.get("candidates")==12 and d.get("trials")==8 and d.get("search_reply_eval")=="max_score" and d.get("search_rollout_utility")=="legacy" and d.get("search_exact_endgame_tile_threshold")==6,"opponent":d.get("opponent_version")=="v0.13.9+NWL23.kwg+cgp-bot","clean_log":not any(errors.values())}
        checks[arm]={"checks":ck,"error_log_matches":errors,"pass":all(ck.values())}; panels[arm]=d
    wall=sum(float(d["total_wall_seconds"]) for d in panels.values())
    valid=not bad and wall<=14400 and all(v["pass"] for v in checks.values())
    audit={"experiment_id":"M-596","frozen_hash_failures":bad,"arms":checks,"combined_panel_wall_seconds":wall,"combined_wall_cap_seconds":14400,"integrity_passed":bool(valid)}
    (EXP/"M-596_integrity_audit.json").write_text(json.dumps(audit,indent=2)+"\n",encoding="utf-8")
    if not valid: raise SystemExit("M596 integrity gate failed; outcomes not analyzed")
    maps={a:{int(g["seed"]):g for g in p["games_detail"]} for a,p in panels.items()}
    ds=[float(maps["treatment"][s]["spread_search"])-float(maps["control"][s]["spread_search"]) for s in sorted(SEEDS)]
    mean=statistics.mean(ds); sd=statistics.stdev(ds); half=TCRIT_DF19*sd/math.sqrt(len(ds)); ci=[mean-half,mean+half]
    supported=mean>=8 and ci[0]>0; against=ci[1]<0
    out={"experiment_id":"M-596","integrity_passed":True,"primary":{"paired_mean_treatment_minus_control":mean,"paired_t_95_ci_df19":ci,"positive_pairs":sum(x>0 for x in ds),"negative_pairs":sum(x<0 for x in ds),"ties":sum(x==0 for x in ds),"per_seed":{str(s):v for s,v in zip(sorted(SEEDS),ds)},"mean_at_least_8_and_ci_lower_gt_zero":supported,"ci_upper_below_zero":against,"classification":"supports adoption review" if supported else ("evidence against candidate" if against else "inconclusive")},"treatment":{"mean_spread":panels["treatment"]["mean_spread"],"spread_ci95":panels["treatment"]["spread_ci95"],"wins":panels["treatment"]["wins"],"draws":panels["treatment"]["draws"],"losses":panels["treatment"]["losses"]},"control":{"mean_spread":panels["control"]["mean_spread"],"spread_ci95":panels["control"]["spread_ci95"],"wins":panels["control"]["wins"],"draws":panels["control"]["draws"],"losses":panels["control"]["losses"]},"combined_panel_wall_seconds":wall,"champion_change_authorized":False}
    (EXP/"M-596_results.json").write_text(json.dumps(out,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"integrity":"PASS","paired_mean":mean,"paired_ci95":ci,"classification":out["primary"]["classification"]},indent=2))
if __name__=="__main__": main()
