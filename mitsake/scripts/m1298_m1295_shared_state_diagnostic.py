import json, statistics, hashlib
from pathlib import Path
E=Path('../ai-vault-scrabble/AI_Vault/experiments')


def load_arm(name):
 p=json.loads((E/f'M1295_panel_{name}_panel.json').read_text(encoding='utf-8'))
 rows=[json.loads(x) for x in (E/f'M1295_panel_{name}_turns.jsonl').read_text(encoding='utf-8').splitlines() if x.strip()]
 assert p['games']==40 and len(p['games_detail'])==40
 assert p['agent_a']=='search' and p['agent_b'].startswith('macondo')
 by={}
 for r in rows: by.setdefault(r['game_index'],[]).append(r)
 assert len(by)==40
 return p,by


def canonical(x): return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False)
def action(r): return canonical(r.get('move_before',r.get('move_notation')))
def public_state(r):
 return canonical((r['player'],r.get('public_view_before'),r['scores_before'],r['bag_count_before'],r['rack_sizes_before'],r['board_before']))

control,cb=load_arm('control'); candidate,nb=load_arm('budget96')
rows=[]; shared_games=shared_turns=shared_search=changed=0; divergences={}; ctimes=[]; ntimes=[]; bybag={}
for gi in sorted(cb):
 cr,nr=cb[gi],nb[gi]
 cd,nd=control['games_detail'][gi],candidate['games_detail'][gi]
 assert cd['index']==nd['index']==gi and cd['seed']==nd['seed'] and cd['agent_a_starts']==nd['agent_a_starts']
 limit=min(len(cr),len(nr)); first_div=None; ng=0
 for ti in range(limit):
  a,b=cr[ti],nr[ti]
  assert a['turn_index']==b['turn_index']==ti
  if public_state(a)!=public_state(b):
   first_div={'turn_index':ti,'cause':'state diverged before this turn','control_move':a['move_notation'],'budget96_move':b['move_notation'],'bag_count':a['bag_count_before']}
   break
  shared_turns+=1; ng+=1
  sa=a.get('search_full_decision_wall_ms') is not None; sb=b.get('search_full_decision_wall_ms') is not None
  assert sa==sb
  if sa:
   shared_search+=1;ctimes.append(float(a.get('search_full_decision_wall_ms')));ntimes.append(float(b.get('search_full_decision_wall_ms')))
   key=str(a['bag_count_before']); bybag.setdefault(key,[0,0,0]); bybag[key][0]+=1
   diff=action(a)!=action(b)
   if diff:
    changed+=1;bybag[key][1]+=1
    first_div={'turn_index':ti,'cause':'SearchAgent action differs','control_move':a['move_notation'],'budget96_move':b['move_notation'],'bag_count':a['bag_count_before']}
    rows.append({'game_index':gi,'seed':a['seed'],'turn_index':ti,'bag_count':a['bag_count_before'],'control_move':a['move_notation'],'budget96_move':b['move_notation'],'control_score':a['move_before'].get('score'),'budget96_score':b['move_before'].get('score'),'control_words':a['move_before'].get('words',[]),'budget96_words':b['move_before'].get('words',[]),'control_tiles_played':len(a['move_before'].get('placements',[])),'budget96_tiles_played':len(b['move_before'].get('placements',[])),'control_elapsed_ms':a.get('search_full_decision_wall_ms'),'budget96_elapsed_ms':b.get('search_full_decision_wall_ms')})
   bybag[key][2]+=1
  if action(a)!=action(b):
   if first_div is None: first_div={'turn_index':ti,'cause':'non-search action differs','control_move':a['move_notation'],'budget96_move':b['move_notation'],'bag_count':a['bag_count_before']}
   break
 if ng: shared_games+=1
 if first_div is None and len(cr)!=len(nr): first_div={'turn_index':limit,'cause':'one log ended first'}
 divergences[first_div['cause'] if first_div else 'no divergence in shared prefix']=divergences.get(first_div['cause'] if first_div else 'no divergence in shared prefix',0)+1

semantic={'same_score_and_words':sum(x['control_score']==x['budget96_score'] and sorted(x['control_words'])==sorted(x['budget96_words']) for x in rows),'different_score':sum(x['control_score']!=x['budget96_score'] for x in rows),'different_words':sum(sorted(x['control_words'])!=sorted(x['budget96_words']) for x in rows),'different_tiles_played':sum(x['control_tiles_played']!=x['budget96_tiles_played'] for x in rows)}
summary={'experiment':'M1298','scope':'exploratory M1295 shared-public-state postmortem','control_turns_sha256':hashlib.sha256((E/'M1295_panel_control_turns.jsonl').read_bytes()).hexdigest(),'budget96_turns_sha256':hashlib.sha256((E/'M1295_panel_budget96_turns.jsonl').read_bytes()).hexdigest(),'paired_games':40,'games_with_shared_prefix':shared_games,'shared_public_turns':shared_turns,'shared_search_decisions':shared_search,'search_action_switches_on_shared_state':changed,'switch_semantics':semantic,'switch_rate':changed/shared_search if shared_search else None,'first_divergence_causes':divergences,'shared_control_decision_ms':{'median':statistics.median(ctimes),'p95':sorted(ctimes)[int(.95*(len(ctimes)-1))] if ctimes else None},'shared_budget96_decision_ms':{'median':statistics.median(ntimes),'p95':sorted(ntimes)[int(.95*(len(ntimes)-1))] if ntimes else None},'bag_count_cells':bybag,'strength_claim':False,'causal_claim':False}
(E/'M1298_m1295_shared_state_diagnostic.json').write_text(json.dumps(summary,indent=2)+'\n',encoding='utf-8')
(E/'M1298_m1295_shared_state_switches.json').write_text(json.dumps(rows,indent=2)+'\n',encoding='utf-8')
print(json.dumps(summary,indent=2));print('switch_examples',json.dumps(rows[:12],ensure_ascii=False))



