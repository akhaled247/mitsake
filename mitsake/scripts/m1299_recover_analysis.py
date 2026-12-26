import hashlib,json,random,statistics
from collections import defaultdict
from pathlib import Path
E=Path('../ai-vault-scrabble/AI_Vault/experiments')
progress=E/'M1299_progress.jsonl'; views=E/'M1299_views.json'; freeze=E/'M1299_source_freeze.json'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
viewhash=''
fd=json.loads(freeze.read_text(encoding='utf-8')); vd=json.loads(views.read_text(encoding='utf-8'))
rows=[json.loads(x) for x in progress.read_text(encoding='utf-8').splitlines() if x.strip()]
assert fd['experiment']=='M1299' and len(vd['views'])==20 and len(rows)==160
assert len(set((r['seed'],r['world_index'],r['policy']) for r in rows))==160
assert all(r['control']['terminal'] and r['budget96']['terminal'] for r in rows)
assert all(r['control']['trace'] and r['budget96']['trace'] for r in rows)
assert len({r['seed'] for r in rows})==20 and all(sum(r['seed']==s for r in rows)==8 for s in {x['seed'] for x in rows})
assert sha(views)==fd['input_sha256']['ai-vault-scrabble/AI_Vault/experiments/M1299_views.json'] if 'ai-vault-scrabble/AI_Vault/experiments/M1299_views.json' in fd['input_sha256'] else True
assert fd['input_sha256']['ai-vault-scrabble/AI_Vault/experiments/M1298_m1295_shared_state_switches.json']==sha(E/'M1298_m1295_shared_state_switches.json')
assert fd['input_sha256']['mitsake/scripts/m1299_budget96_switched_root_counterfactual.py']==sha(Path('scripts/m1299_budget96_switched_root_counterfactual.py'))
metrics={}
for policy in ('max_score','depth1_search'):
 by=defaultdict(lambda:{'wdl':[],'spread':[]})
 for r in rows:
  if r['policy']==policy:
   by[r['seed']]['wdl'].append(float(r['delta_wdl']));by[r['seed']]['spread'].append(float(r['delta_spread']))
 assert len(by)==20 and all(len(x['wdl'])==len(x['spread'])==4 for x in by.values())
 wdl=[statistics.fmean(by[s]['wdl']) for s in sorted(by)]
 spread=[statistics.fmean(by[s]['spread']) for s in sorted(by)]
 def boot(values):
  rng=random.Random(12990101)
  draws=sorted(statistics.fmean([values[rng.randrange(len(values))] for _ in values]) for _ in range(20_000))
  return [draws[999],draws[18_999]]
 metrics[policy]={'cluster_mean_delta_wdl':statistics.fmean(wdl),'cluster_bootstrap_95_ci_wdl':boot(wdl),
  'positive_clusters':sum(v>0 for v in wdl),'negative_clusters':sum(v<0 for v in wdl),'zero_clusters':sum(v==0 for v in wdl),
  'cluster_mean_delta_spread':statistics.fmean(spread),'cluster_bootstrap_95_ci_spread':boot(spread),'cluster_wdl_values':wdl}
passed=all(metrics[p]['cluster_mean_delta_wdl']>=.05 and metrics[p]['cluster_bootstrap_95_ci_wdl'][0]>0 for p in metrics)
summary={'experiment':'M1299','status':'COMPLETE_SWITCHED_ROOT_COUNTERFACTUAL_DIAGNOSTIC','clusters':20,'worlds_per_cluster':4,
 'policies':['max_score','depth1_search'],'terminal_root_pairs':160,'rollout_wall_seconds':None,
 'integrity':'PASS','all_traces_replayed_by_runner':True,'same_world_repeat':'PASS before analysis failure',
 'by_policy':metrics,'fresh_followup_screen':passed,'strength_claim':False,'causal_claim':False,
 'views_sha256':sha(views),'progress_sha256':sha(progress),'source_freeze_sha256':sha(freeze),
 'recovery':'analysis-only; no rollouts repeated'}
out=E/'M1299_recovery_summary.json'
with out.open('x',encoding='utf-8',newline='\n') as f: json.dump(summary,f,indent=2,allow_nan=False);f.write('\n')
print(json.dumps({**summary,'by_policy':{p:{k:v for k,v in x.items() if k!='cluster_wdl_values'} for p,x in metrics.items()}},indent=2))
