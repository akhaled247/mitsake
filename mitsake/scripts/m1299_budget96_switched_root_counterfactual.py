from __future__ import annotations
import hashlib,json,random,statistics,subprocess,sys,time,os
from collections import defaultdict
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; REPO=ROOT.parent; EXP=REPO/'ai-vault-scrabble'/'AI_Vault'/'experiments'
sys.path.insert(0,str(ROOT))
from scrabble_engine.lexicon import default_lexicon_path,get_cached_lexicon
from scrabble_engine.klv2_reader import DEFAULT_KLV2
from scrabble_native import __file__ as native_path
from scripts import m1106_full_game_fixed_action_rollouts as rollout
from scripts import m1296_on_policy_counterfactual_pilot as helper
POLICIES=('max_score','depth1_search'); WORLDS=4

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def readjson(p): return json.loads(Path(p).read_text(encoding='utf-8'))
def canonical(x): return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False)
def move_key(m): return [[int(p['row']),int(p['col']),str(p['letter']),bool(p.get('is_blank',False))] for p in m['placements']]
def freeze(inputs):
 klv=Path(os.environ.get('MITSAKE_NWL23_KLV2_PATH',str(DEFAULT_KLV2))).expanduser().resolve()
 files=[Path(__file__).resolve(),Path(rollout.__file__).resolve(),Path(helper.__file__).resolve(),
        EXP/'M1295_panel_control_turns.jsonl',EXP/'M1295_panel_budget96_turns.jsonl',
        EXP/'M1295_panel_control_panel.json',EXP/'M1295_panel_budget96_panel.json',
        ROOT/'scripts'/'m1298_m1295_shared_state_diagnostic.py',EXP/'M1298_m1295_shared_state_diagnostic.json',
        EXP/'M1298_m1295_shared_state_switches.json',ROOT/'scrabble_engine'/'game.py',
        ROOT/'scrabble_engine'/'agents.py',ROOT/'scrabble_engine'/'evaluate.py',ROOT/'scrabble_engine'/'tiles.py',
        ROOT/'scrabble_engine'/'klv2_reader.py',ROOT/'lexicons'/'nwl23.txt',Path(native_path).resolve()]
 if klv.is_file(): files.append(klv)
 pip=subprocess.run([sys.executable,'-m','pip','freeze'],cwd=ROOT,check=True,capture_output=True,text=True).stdout
 d={'experiment':'M1299','stage':'frozen_before_counterfactual_rollouts','git_head':subprocess.run(['git','rev-parse','HEAD'],cwd=REPO,check=True,capture_output=True,text=True).stdout.strip(),
    'python':sys.version,'pip_freeze_sha256':hashlib.sha256(pip.encode()).hexdigest(),
    'input_sha256':{str(p.relative_to(REPO)).replace('\\','/'):sha(p) for p in files if p.is_relative_to(REPO)},
    'external_asset_sha256':{str(p.resolve()):sha(p) for p in files if not p.is_relative_to(REPO)},
    'selected_cluster_seeds':[x['seed'] for x in inputs],'worlds_per_view':WORLDS,'continuations':POLICIES}
 out=EXP/'M1299_source_freeze.json'
 with out.open('x',encoding='utf-8',newline='\n') as f: json.dump(d,f,indent=2);f.write('\n')
 return out

def main():
 prefix='M1299'; names=['source_freeze.json','views.json','progress.jsonl','summary.json']
 paths={n:EXP/f'{prefix}_{n}' for n in names}
 if any(p.exists() for p in paths.values()): raise SystemExit('M1299 output collision')
 switches=readjson(EXP/'M1298_m1295_shared_state_switches.json')
 picked={}
 for x in sorted(switches,key=lambda x:(x['seed'],x['game_index'],x['turn_index'])): picked.setdefault(x['seed'],x)
 selected=sorted(picked.values(),key=lambda x:x['seed'])
 if len(selected)!=20: raise RuntimeError(f'expected 20 fixed seed clusters, got {len(selected)}')
 freeze_path=freeze(selected)
 arms={}
 for arm in ('control','budget96'):
  rows=[json.loads(x) for x in (EXP/f'M1295_panel_{arm}_turns.jsonl').read_text(encoding='utf-8').splitlines() if x.strip()]
  arms[arm]={(r['game_index'],r['turn_index']):r for r in rows}
 views=[]
 for sw in selected:
  key=(sw['game_index'],sw['turn_index']);a=arms['control'][key];b=arms['budget96'][key]
  if canonical(a['public_view_before'])!=canonical(b['public_view_before']): raise RuntimeError('selected root views are not identical')
  if a.get('move_before') is None or b.get('move_before') is None: raise RuntimeError('selected root actions absent')
  if a.get('search_full_decision_wall_ms') is None or b.get('search_full_decision_wall_ms') is None: raise RuntimeError('selected state is not a paired SearchAgent decision')
  views.append({'seed':sw['seed'],'game_index':sw['game_index'],'turn_index':sw['turn_index'],
                'view':a['public_view_before'],'control_key':move_key(a['move_before']),'budget96_key':move_key(b['move_before']),
                'control_notation':a['move_notation'],'budget96_notation':b['move_notation']})
 with paths['views.json'].open('x',encoding='utf-8',newline='\n') as f: json.dump({'experiment':'M1299','selection':'first M1298 switch by (game_index,turn_index), one per seed','views':views},f,indent=2);f.write('\n')
 lex=get_cached_lexicon(default_lexicon_path()); results=[]; started=time.perf_counter()
 with paths['progress.jsonl'].open('x',encoding='utf-8',newline='\n') as stream:
  for vi,row in enumerate(views):
   public={'source':'M1299','seed':row['seed'],'game_index':row['game_index'],'own_index':row['turn_index'],'result':'development','view':row['view']}
   view=rollout.public_view(public,lex); roots={'control':rollout.move_from_key(view,row['control_key']),'budget96':rollout.move_from_key(view,row['budget96_key'])}
   cluster={'seed':row['seed'],'game_index':row['game_index'],'turn_index':row['turn_index'],'worlds':{}}
   for wi in range(WORLDS):
    asign=int.from_bytes(hashlib.sha256(f'M1299:assignment:{row["seed"]}:{row["game_index"]}:{row["turn_index"]}:{wi}'.encode()).digest()[:8],'big')
    hidden,bag=rollout.physical_assignment(view.unseen,view.opponent_rack_size,asign)
    world=hashlib.sha256(f'M1299:world:{asign}'.encode()).hexdigest()[:20]
    for policy in POLICIES:
     pair={}
     for root_name in ('control','budget96'):
      result=rollout.play_full_game(rollout.root_game(view),hidden,bag,roots[root_name],policy,world)
      helper.replay_check(view,hidden,bag,policy,world,result)
      pair[root_name]={'wdl':helper.wdl_value(result['outcome']),'spread':int(result['spread_actor_minus_opponent']),
                       'outcome':result['outcome'],'terminal':result['terminal'],'trace':result['public_action_trace'],
                       'wall_ms':result['simulation_wall_ms']}
     pair['delta_wdl']=pair['budget96']['wdl']-pair['control']['wdl'];pair['delta_spread']=pair['budget96']['spread']-pair['control']['spread']
     cluster['worlds'].setdefault(str(wi),{})[policy]=pair
     rec={'view_index':vi,'seed':row['seed'],'game_index':row['game_index'],'turn_index':row['turn_index'],'world_index':wi,'world_id':world,'policy':policy,**pair}
     stream.write(json.dumps(rec,separators=(',',':'))+'\n');stream.flush()
   results.append(cluster)
  first=views[0]; row=first; public={'source':'M1299','seed':row['seed'],'game_index':row['game_index'],'own_index':row['turn_index'],'result':'development','view':row['view']}; view=rollout.public_view(public,lex)
  asign=int.from_bytes(hashlib.sha256(f'M1299:assignment:{row["seed"]}:{row["game_index"]}:{row["turn_index"]}:0'.encode()).digest()[:8],'big'); hidden,bag=rollout.physical_assignment(view.unseen,view.opponent_rack_size,asign); world=hashlib.sha256(f'M1299:world:{asign}'.encode()).hexdigest()[:20]
  check=rollout.play_full_game(rollout.root_game(view),hidden,bag,rollout.move_from_key(view,row['control_key']),POLICIES[0],world);helper.replay_check(view,hidden,bag,POLICIES[0],world,check)
  base=results[0]['worlds']['0'][POLICIES[0]]['control']
  if check['outcome']!=base['outcome'] or int(check['spread_actor_minus_opponent'])!=base['spread'] or check['public_action_trace']!=base['trace']: raise RuntimeError('same-world repeat mismatch')
 elapsed=time.perf_counter()-started
 metrics={}
 for policy in POLICIES:
  wd=[statistics.fmean([r['worlds'][str(w)][policy]['delta_wdl'] for w in range(WORLDS)]) for r in results]
  sp=[statistics.fmean([r['worlds'][str(w)][policy]['delta_spread'] for w in range(WORLDS)]) for r in results]
  rng=random.Random(12990101); draw=sorted(statistics.fmean([wd[rng.randrange(len(wd))] for _ in wd]) for _ in range(20000))
  rng=random.Random(12990101); ds=sorted(statistics.fmean([sp[rng.randrange(len(sp))] for _ in sp]) for _ in sp)
  metrics[policy]={'cluster_mean_delta_wdl':statistics.fmean(wd),'cluster_bootstrap_95_ci_wdl':[draw[999],draw[18999]],'positive_clusters':sum(v>0 for v in wd),'negative_clusters':sum(v<0 for v in wd),'zero_clusters':sum(v==0 for v in wd),'cluster_mean_delta_spread':statistics.fmean(sp),'cluster_bootstrap_95_ci_spread':[ds[999],ds[18999]],'cluster_wdl_values':wd}
 passed=all(metrics[p]['cluster_mean_delta_wdl']>=.05 and metrics[p]['cluster_bootstrap_95_ci_wdl'][0]>0 for p in POLICIES)
 summary={'experiment':'M1299','status':'COMPLETE_SWITCHED_ROOT_COUNTERFACTUAL_DIAGNOSTIC','clusters':len(views),'worlds_per_cluster':WORLDS,'policies':list(POLICIES),'terminal_root_pairs':len(views)*WORLDS*len(POLICIES),'rollout_wall_seconds':elapsed,'integrity':'PASS','all_traces_replayed':True,'same_world_repeat':'PASS','by_policy':metrics,'fresh_followup_screen':passed,'strength_claim':False,'causal_claim':False,'views_sha256':sha(paths['views.json']),'progress_sha256':sha(paths['progress.jsonl']),'source_freeze_sha256':sha(freeze_path)}
 with paths['summary.json'].open('x',encoding='utf-8',newline='\n') as f: json.dump(summary,f,indent=2,allow_nan=False);f.write('\n')
 print(json.dumps({**summary,'by_policy':{p:{k:v for k,v in z.items() if k!='cluster_wdl_values'} for p,z in metrics.items()}},indent=2),flush=True)
if __name__=='__main__': main()

