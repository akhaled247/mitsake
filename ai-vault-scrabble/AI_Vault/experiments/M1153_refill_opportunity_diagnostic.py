"""M1153: split chosen-play rack opportunity from realized refill luck."""
from __future__ import annotations
import hashlib, json, random, sys, time
from collections import Counter, defaultdict
from pathlib import Path
EXP=Path(__file__).resolve().parent
ROOT=EXP.parents[2]
sys.path.insert(0,str(ROOT/'mitsake'))
sys.path.insert(0,str(EXP))
from scrabble_engine.agents import _board_after, _tiles_after_play
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import generate_plays
from M1127_static_exchange_opportunity_diagnostic import parse_view
from M1144_depth2_eight_trial_screen import action_key
OUT=EXP/'M1153_refill_opportunity_results.json'
PROGRESS=EXP/'M1153_refill_opportunity_progress.jsonl'
FIX=EXP/'M1153_frozen_cohort.json'
SAMPLES=12
ACTORS=('Mitsake','Quackle Toronto')
def phase(b): return 'early' if b>=45 else 'middle'
def actor_result(actor, spread):
    win=spread>0
    return ('win' if win else 'loss') if actor=='Mitsake' else ('loss' if win else 'win')
def eligible_records(lex):
    rows=[]
    for cluster in range(1,41):
        summary=json.loads((EXP/f'M1126_depth2_cluster{cluster:02d}.summary.json').read_text(encoding='utf-8'))
        for game_i,game in enumerate(summary['games']):
            spread=float(game['game_summary']['mitsake_spread'])
            events=[json.loads(x) for x in (EXP/game['trace']).read_text(encoding='utf-8').splitlines()]
            starts={}
            for i,e in enumerate(events):
                if e.get('event')=='decision_start': starts[(e.get('engine'),i)]=e
            for i,e in enumerate(events):
                if e.get('event')!='decision_complete' or e.get('engine') not in ACTORS: continue
                actor=e['engine']; p=events[i-1] if i else None
                if not p or p.get('event')!='decision_start' or p.get('engine')!=actor: continue
                raw=p['view']; bag=int(raw['bag_count'])
                if bag<20 or e.get('action',{}).get('kind')!='play' or not e.get('valid',False): continue
                nxt=next((z for z in events[i+1:] if z.get('event')=='decision_start' and z.get('engine')==actor),None)
                if nxt is None: continue
                view=parse_view(raw,lex)
                if len(view.rack)!=7 or sum(view.unseen.values())!=view.opponent_rack_size+view.bag_count: raise RuntimeError('public inventory preflight failed')
                plays=generate_plays(view.board,view.rack,lex)
                ak=action_key(e['action']); move=next((m for m in plays if m.placement_key()==ak),None)
                if move is None: raise RuntimeError(f'illegal recorded action c{cluster} g{game_i}')
                nxt_rack=Counter(nxt['view']['rack'])
                leave=Counter(t.letter for t in _tiles_after_play(list(view.rack),move.placements))
                drawn=nxt_rack-leave
                if leave-nxt_rack or sum((nxt_rack-leave).values()) != 7-sum(leave.values()):
                    raise RuntimeError('recorded next rack not a valid refill')
                post=_board_after(view.board,move)
                payload={'cluster':cluster,'game':game_i,'actor':actor,'phase':phase(bag),'outcome':actor_result(actor,spread),'bag':bag,
                         'view':raw,'action':e['action'],'next_rack':nxt['view']['rack'],'action_tiles':len(move.placements),
                         'post_board':[r for r in raw['board']], 'post_board_hash':hashlib.sha256(repr(post.fingerprint()).encode()).hexdigest()}
                rows.append(payload)
    return rows
def has_bingo(board,rack,lex):
    return len(rack)==7 and any(len(m.placements)==7 for m in generate_plays(board,rack,lex))
def world_rate(row,lex):
    view=parse_view(row['view'],lex); plays=generate_plays(view.board,view.rack,lex)
    move=next(m for m in plays if m.placement_key()==action_key(row['action']))
    board=_board_after(view.board,move); leave=_tiles_after_play(list(view.rack),move.placements)
    pool=list(view.unseen.elements()); rng=random.Random(1153*1000003+row['cluster']*1009+row['game']*31+len(row['actor']))
    yes=0
    for _ in range(SAMPLES):
        q=pool.copy(); rng.shuffle(q)
        opp=q[:view.opponent_rack_size]; bag=q[view.opponent_rack_size:]
        if Counter(opp+bag)!=view.unseen: raise RuntimeError('world inventory mismatch')
        need=min(7-len(leave),len(bag)); rack=leave+[type(view.rack[0])('?' if t=='?' else t, t=='?') for t in bag[:need]]
        if len(rack)!=7: raise RuntimeError('refill did not produce seven tiles')
        if has_bingo(board,rack,lex): yes+=1
    actual=[type(view.rack[0])('?' if t=='?' else t,t=='?') for t in row['next_rack']]
    realized=has_bingo(board,actual,lex)
    return yes/SAMPLES,int(realized)
def bootstrap(rows, metric, reps=10000):
    by=defaultdict(list)
    for r in rows: by[r['cluster']].append(r)
    clusters=sorted(by); rng=random.Random(1153+sum(map(ord,metric))); vals=[]
    for _ in range(reps):
        ss=[rng.choice(clusters) for _ in clusters]
        sample=[r[metric] for c in ss for r in by[c]]
        vals.append(sum(sample)/max(1,len(sample)))
    vals.sort(); return [vals[int(.025*reps)],vals[int(.975*reps)-1]]
def main():
    import argparse
    ap=argparse.ArgumentParser(); ap.add_argument('mode',choices=('preflight','execute')); a=ap.parse_args()
    lex=get_cached_lexicon(str(default_lexicon_path()))
    if a.mode=='preflight':
        if any(p.exists() for p in (FIX,OUT,PROGRESS)): raise RuntimeError('refusing overwrite')
        t=time.perf_counter(); rows=eligible_records(lex)
        if not rows: raise RuntimeError('empty cohort')
        FIX.write_text(json.dumps({'experiment':'M1153','status':'PREFLIGHT_PASS','eligible':len(rows),'cohort':rows},indent=2)+'\n',encoding='utf-8')
        print(json.dumps({'status':'PREFLIGHT_PASS','eligible':len(rows),'by_actor':dict(Counter(r['actor'] for r in rows)),
                          'by_phase':dict(Counter(r['phase'] for r in rows)),'runtime':time.perf_counter()-t}))
        return
    frozen=json.loads(FIX.read_text(encoding='utf-8'))['cohort']; progress=[]; results=[]; started=time.perf_counter()
    PROGRESS.write_text('',encoding='utf-8')
    for ix,row in enumerate(frozen,1):
        exp,real=world_rate(row,lex); out={k:v for k,v in row.items() if k not in ('view','action','next_rack')}
        out['expected_bingo_opportunity']=exp; out['realized_bingo_opportunity']=real; out['realized_minus_expected']=real-exp
        results.append(out)
        if ix%20==0:
            p={'completed':ix,'total':len(frozen),'elapsed_seconds':time.perf_counter()-started}; progress.append(p)
            PROGRESS.write_text('\n'.join(json.dumps(z) for z in progress)+'\n',encoding='utf-8')
            print(json.dumps(p),flush=True)
    grouped={}
    for actor in ACTORS:
      for ph in ('early','middle'):
       for outcome in ('win','loss'):
        sub=[r for r in results if r['actor']==actor and r['phase']==ph and r['outcome']==outcome]
        if sub: grouped[f'{actor}|{ph}|{outcome}']={'n':len(sub),'expected':sum(r['expected_bingo_opportunity'] for r in sub)/len(sub),
            'realized':sum(r['realized_bingo_opportunity'] for r in sub)/len(sub),'residual':sum(r['realized_minus_expected'] for r in sub)/len(sub)}
    earlymid=[r for r in results if r['phase'] in ('early','middle')]
    by_actor={a:[r for r in earlymid if r['actor']==a] for a in ACTORS}
    gap_m=[r['expected_bingo_opportunity'] for r in by_actor['Mitsake']]; gap_q=[r['expected_bingo_opportunity'] for r in by_actor['Quackle Toronto']]
    report={'experiment':'M1153','status':'COMPLETE_RETROSPECTIVE_REFILL_DIAGNOSTIC','sampled_worlds_per_decision':SAMPLES,'records':len(results),
      'runtime_seconds':time.perf_counter()-started,'strata':grouped,
      'early_mid_expected_rate':{a:sum(r['expected_bingo_opportunity'] for r in by_actor[a])/max(1,len(by_actor[a])) for a in ACTORS},
      'early_mid_realized_rate':{a:sum(r['realized_bingo_opportunity'] for r in by_actor[a])/max(1,len(by_actor[a])) for a in ACTORS},
      'expected_gap_mitsake_minus_quackle':(sum(gap_m)/max(1,len(gap_m)))-(sum(gap_q)/max(1,len(gap_q))),
      'limitations':['different boards/racks/actions and retrospective outcome strata confound actor comparison','public-unseen uniform opponent-rack assumption','immediate post-own-play board excludes opponent reply'],
      'results':results}
    pths=[Path(__file__),Path(default_lexicon_path()),ROOT/'mitsake/scrabble_engine/agents.py',ROOT/'mitsake/scrabble_engine/moves.py']
    report['sha256']={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in pths}
    OUT.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8'); print(json.dumps({k:v for k,v in report.items() if k!='results'},indent=2))
if __name__=='__main__': main()

