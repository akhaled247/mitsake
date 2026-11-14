from __future__ import annotations
import hashlib, json
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[2]
EXP=ROOT/"ai-vault-scrabble"/"AI_Vault"/"experiments"
SEEDS=set(range(20270188,20270208))
REPS=20_000
BOOTSTRAP_SEED=592
def load(arm):
 d=json.loads((EXP/f"M-592_{arm}_panel.json").read_text(encoding="utf-8"))
 if d["games"]!=20 or d["scheduled_games"]!=20 or d["truncated_games"]!=0:
  raise ValueError((arm,"panel integrity summary"))
 rows={int(x["seed"]):x for x in d["games_detail"]}
 if set(rows)!=SEEDS: raise ValueError((arm,"seed mismatch",sorted(rows)))
 if any(x["truncated"] or x["end_reason"]!="playout" for x in rows.values()): raise ValueError((arm,"nonterminal/truncated"))
 return d,rows
def main():
 control, c=load("control"); treatment,t=load("treatment")
 deltas=np.asarray([float(t[s]["spread_search"])-float(c[s]["spread_search"]) for s in sorted(SEEDS)])
 rng=np.random.default_rng(BOOTSTRAP_SEED)
 idx=rng.integers(0,len(deltas),size=(REPS,len(deltas)))
 boot=deltas[idx].mean(axis=1)
 summary={"experiment_id":"M-592","paired_n":len(deltas),"mean_paired_delta":float(deltas.mean()),"median_paired_delta":float(np.median(deltas)),"paired_delta_ci95_percentile":[float(np.quantile(boot,.025)),float(np.quantile(boot,.975))],"positive_pairs":int((deltas>0).sum()),"negative_pairs":int((deltas<0).sum()),"tie_pairs":int((deltas==0).sum()),"primary_gate_pass":bool(deltas.mean()>0 and np.quantile(boot,.025)>0),"bootstrap_replicates":REPS,"bootstrap_seed":BOOTSTRAP_SEED,"per_seed_delta":{str(s):float(t[s]["spread_search"])-float(c[s]["spread_search"]) for s in sorted(SEEDS)},"arms":{}}
 for name,d,rows in (("control",control,c),("treatment",treatment,t)):
  games=list(rows.values())
  summary["arms"][name]={"wins":int(d["wins"]),"draws":int(d["draws"]),"losses":int(d["losses"]),"score_rate":float(d["score_rate"]),"mean_spread":float(d["mean_spread"]),"spread_ci95":d["spread_ci95"],"search_decisions":sum(int(g["search_decisions"]) for g in games),"full_depth2_trials":sum(int(g["depth2_trials_full"]) for g in games),"fallback_depth1_trials":sum(int(g["depth2_trials_fallback_depth1"]) for g in games),"panel_wall_seconds":float(d["total_wall_seconds"]),"decision_weighted_search_ms":sum(float(g["search_rollout_elapsed_ms"]) for g in games)/sum(int(g["search_decisions"]) for g in games)}
 (EXP/"M-592_paired_confirmation_results.json").write_text(json.dumps(summary,indent=2)+"\n",encoding="utf-8")
if __name__=="__main__": main()
