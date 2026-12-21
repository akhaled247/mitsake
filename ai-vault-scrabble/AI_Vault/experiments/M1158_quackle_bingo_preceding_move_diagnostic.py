"""M1158: determine whether Quackle bingos were newly enabled by Mitsake's last play."""
import json,random,statistics
from collections import defaultdict
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[3];EXP=Path(__file__).resolve().parent;sys.path.insert(0,str(ROOT/'mitsake'));sys.path.insert(0,str(EXP))
from scrabble_engine.lexicon import default_lexicon_path,get_cached_lexicon
from scrabble_engine.moves import generate_plays
from M1127_static_exchange_opportunity_diagnostic import parse_view
from M1144_depth2_eight_trial_screen import action_key
OUT=EXP/'M1158_quackle_bingo_preceding_move_results.json'
def boot(rows,key):
 groups=defaultdict(list)
 for r in rows:groups[r['cluster']].append(r)
 cs=sorted(groups);rng=random.Random(1158+sum(map(ord,key)));vals=[]
 for _ in range(10000):
  sample=[r for _ in cs for r in groups[rng.choice(cs)]]
  vals.append(sum(bool(x[key]) for x in sample)/max(1,len(sample)))
 vals.sort();return [vals[249],vals[9749]]
def main():
 lex=get_cached_lexicon(str(default_lexicon_path()));records=[];checked=0
 for cluster in range(1,41):
  summary=json.loads((EXP/f'M1126_depth2_cluster{cluster:02d}.summary.json').read_text(encoding='utf-8'))
  for gi,game in enumerate(summary['games']):
   spread=float(game['game_summary']['mitsake_spread']);outcome='win' if spread>0 else 'loss' if spread<0 else 'draw';events=[];pending=None
   for line in (EXP/game['trace']).read_text(encoding='utf-8').splitlines():
    e=json.loads(line)
    if e.get('event')=='decision_start':pending=e;continue
    if e.get('event')!='decision_complete' or pending is None:continue
    events.append((pending,e));pending=None
   for i,(start,done) in enumerate(events):
    if done.get('engine')!='Quackle Toronto' or len(done.get('action',{}).get('placements',[]))!=7:continue
    current=parse_view(start['view'],lex);actual=next((m for m in generate_plays(current.board,current.rack,lex) if m.placement_key()==action_key(done['action'])),None)
    if actual is None:raise RuntimeError(f'actual Quackle bingo illegal c{cluster}g{gi}i{i}')
    if i==0 or events[i-1][1].get('engine')!='Mitsake':
     before_legal=None;prior='no_preceding_mitsake'
    else:
     prev_start,prev_done=events[i-1];prior=prev_done.get('action',{}).get('notation')
     prior_view=parse_view(prev_start['view'],lex)
     options=generate_plays(prior_view.board,current.rack,lex)
     before=next((m for m in options if m.placement_key()==action_key(done['action'])),None)
     before_legal=before is not None
    records.append({'cluster':cluster,'game':gi,'outcome':outcome,'preexisting':before_legal,'newly_enabled':before_legal is False,
      'previous_mitsake_move':prior,'actual_bingo_score':int(done.get('score',actual.score)),
      'score_before_if_legal':None if before_legal is not True else before.score})
    checked+=1
 groups={}
 for out in ('loss','win','draw'):
  sub=[r for r in records if r['outcome']==out];eligible=[r for r in sub if r['preexisting'] is not None]
  if eligible:groups[out]={'bingo_count':len(sub),'following_mitsake_turn':len(eligible),'preexisting_count':sum(r['preexisting'] is True for r in eligible),
    'newly_enabled_count':sum(r['newly_enabled'] for r in eligible),'newly_enabled_fraction':sum(r['newly_enabled'] for r in eligible)/len(eligible),
    'newly_enabled_fraction_95_ci_cluster':boot(eligible,'newly_enabled') if len(eligible)>0 else None,
    'newly_enabled_actual_score_mean':statistics.mean(r['actual_bingo_score'] for r in eligible if r['newly_enabled']) if any(r['newly_enabled'] for r in eligible) else None}
 report={'experiment':'M1158','status':'RETROSPECTIVE_BINGO_ENABLEMENT_DIAGNOSTIC','checked_quackle_bingos':checked,'results_by_mitsake_game_outcome':groups,
 'results':records,'limitations':['offline Quackle racks are used only for retrospective legal-action checks','a bingo newly legal after a Mitsake move is not proof the move caused the eventual bingo; other placements may also have enabled it','outcome stratification and panel states are confounded']}
 OUT.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8');print(json.dumps({'checked':checked,'results_by_mitsake_game_outcome':groups},indent=2))
if __name__=='__main__':main()
