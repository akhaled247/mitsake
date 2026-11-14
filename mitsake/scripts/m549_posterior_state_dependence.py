"""Descriptive, noninferential state-dependence summaries for M545/M548."""
from pathlib import Path
import json,math,statistics,re
ROOT=Path(__file__).resolve().parents[2]; EXP=ROOT/"ai-vault-scrabble"/"AI_Vault"/"experiments"; OUT=EXP/"M-549_posterior_state_dependence.json"
COHORTS=[("M-545",EXP/"M-545_fresh_history_inference.json",EXP/"M-545_fixtures"),("M-548",EXP/"M-548_independent_posterior_replication.json",EXP/"M-548_fixtures_retry1")]
def ranks(xs):
 order=sorted(range(len(xs)),key=lambda i:xs[i]); out=[0.0]*len(xs); i=0
 while i<len(order):
  j=i+1
  while j<len(order) and xs[order[j]]==xs[order[i]]:j+=1
  rank=(i+1+j)/2
  for k in order[i:j]:out[k]=rank
  i=j
 return out
def rho(x,y):
 a,b=ranks(x),ranks(y);ma=statistics.mean(a);mb=statistics.mean(b);num=sum((u-ma)*(v-mb) for u,v in zip(a,b));den=math.sqrt(sum((u-ma)**2 for u in a)*sum((v-mb)**2 for v in b));return num/den if den else None
def main():
 points=[]; cohorts={}
 for name,rawp,fd in COHORTS:
  raw=json.loads(rawp.read_text());manifest=json.loads((fd/"fixture_manifest.json").read_text()); truth=json.loads((fd/"true_leaves.json").read_text());meta={f"seed{m['seed']}_game{m['game_index']}":m for m in manifest}; rows=[]
  for r in raw["rows"]:
   stem=r["fixture"];m=meta[stem];t=r["telemetry"];inf=t["inference"];score=t["true_leave_score"];p={"cohort":name,"fixture":stem,"seed":m["seed"],"lift_bits":score["lift_bits"],"positive":score["lift_bits"]>1e-9,"sim_count":inf["sim_count"],"infer_seconds":inf["infer_elapsed_nanos"]/1e9,"posterior_racks":inf["posterior_racks"],"log10_posterior_racks":math.log10(inf["posterior_racks"]+1),"bag_count":m["bag_count"],"prior_search_tiles":m["prior_search_tiles"],"search_plays_before":m["search_plays_before"],"true_leave_length":len(truth[stem]),"context_expired":bool(t.get("context_error")),"process_wall_seconds":r["process_wall_seconds"]};rows.append(p);points.append(p)
  cohorts[name]={"n":len(rows),"positive":sum(z["positive"] for z in rows),"median_lift_bits":statistics.median(z["lift_bits"] for z in rows),"median_sims":statistics.median(z["sim_count"] for z in rows),"median_posterior_racks":statistics.median(z["posterior_racks"] for z in rows),"context_expired":sum(z["context_expired"] for z in rows)}
 desc={"sim_count":"sim_count","infer_seconds":"infer_seconds","log10_posterior_racks":"log10_posterior_racks","bag_count":"bag_count","prior_search_tiles":"prior_search_tiles","true_leave_length":"true_leave_length"}; correlations={k:rho([p["lift_bits"] for p in points],[p[v] for p in points]) for k,v in desc.items()}
 result={"experiment_id":"M-549","classification":"descriptive exploratory only; no significance tests or tuning","cohorts":cohorts,"n_total":len(points),"positive_total":sum(p["positive"] for p in points),"positive_fraction":sum(p["positive"] for p in points)/len(points),"spearman_rho_lift_vs_descriptors":correlations,"points":points};OUT.write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8");print(json.dumps({"cohorts":cohorts,"n":len(points),"rho":correlations},indent=2))
if __name__=="__main__":main()
