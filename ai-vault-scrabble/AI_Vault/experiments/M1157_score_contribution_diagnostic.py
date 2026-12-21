"""M1157: actual score contribution decomposition in M1126 depth-2 games."""
import json,statistics,random
from collections import defaultdict
from pathlib import Path
EXP=Path(__file__).resolve().parent; OUT=EXP/'M1157_score_contribution_results.json'
def phase(b):return 'early' if b>=45 else 'middle' if b>=20 else 'late' if b>=7 else 'endgame'
def zero():return {'points':0,'bingos':0,'bingo_points':0,'ordinary_plays':0,'ordinary_points':0,'exchanges':0,'passes':0,'plays':0}
def boot(rows,key):
 r=random.Random(1157+sum(map(ord,key))); vals=[]
 for _ in range(10000):
  xs=[r.choice(rows)[key] for __ in rows];vals.append(sum(xs)/len(xs))
 vals.sort();return [vals[249],vals[9749]]
def main():
 clusters=[]; allgames=[]
 for c in range(1,41):
  pair=json.loads((EXP/f'M1126_depth2_cluster{c:02d}.summary.json').read_text(encoding='utf-8')); cr={'cluster':c,'games':[]}
  for gi,g in enumerate(pair['games']):
   per={a:{p:zero() for p in ('early','middle','late','endgame')} for a in ('Mitsake','Quackle Toronto')};pending=None
   for line in (EXP/g['trace']).read_text(encoding='utf-8').splitlines():
    e=json.loads(line)
    if e.get('event')=='decision_start':pending=e;continue
    if e.get('event')!='decision_complete' or pending is None:continue
    actor=e.get('engine');action=e.get('action',{})
    if actor in per:
     s=per[actor][phase(int(pending['view']['bag_count']))]
     if action.get('kind')=='play':
      s['plays']+=1;s['points']+=int(e.get('score',0));
      if len(action.get('placements',[]))==7:s['bingos']+=1;s['bingo_points']+=int(e.get('score',0))
      else:s['ordinary_plays']+=1;s['ordinary_points']+=int(e.get('score',0))
     elif action.get('kind')=='exchange':s['exchanges']+=1
     elif action.get('kind')=='pass':s['passes']+=1
    pending=None
   game={'game':gi,'spread':float(g['game_summary']['mitsake_spread']),'actors':per}
   cr['games'].append(game);allgames.append(game)
  clusters.append(cr)
 metric_rows=[]
 for cl in clusters:
  x={}
  for kind in ('points','bingo_points','ordinary_points'):
   for ph in ('early','middle','late','endgame'):
    diffs=[]
    for g in cl['games']:
     diffs.append(g['actors']['Mitsake'][ph][kind]-g['actors']['Quackle Toronto'][ph][kind])
    x[f'{kind}_{ph}']=sum(diffs)/len(diffs)
  x['final_spread']=sum(g['spread'] for g in cl['games'])/len(cl['games']);metric_rows.append(x)
 summary={}
 for actor in ('Mitsake','Quackle Toronto'):
  summary[actor]={}
  for ph in ('early','middle','late','endgame'):
   sums=zero()
   for g in allgames:
    for k,v in g['actors'][actor][ph].items():sums[k]+=v
   summary[actor][ph]=sums
 diffs={}
 for key in metric_rows[0]:
  diffs[key]={'mean':statistics.mean(x[key] for x in metric_rows),'cluster_bootstrap_95_ci':boot(metric_rows,key)}
 report={'experiment':'M1157','status':'RETROSPECTIVE_SCORE_DECOMPOSITION','games':len(allgames),'clusters':len(clusters),'actors':summary,
  'mean_cluster_differences_mitsake_minus_quackle':diffs,
  'limitations':['retrospective descriptive analysis','does not attribute causality to moves','game score may include terminal rack adjustments not present in move-point totals']}
 OUT.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8');print(json.dumps({'games':len(allgames),'clusters':len(clusters),'actors':summary,'differences':diffs},indent=2))
if __name__=='__main__':main()
