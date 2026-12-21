"""M1154: root choice using immediate post-play bingo availability."""
from __future__ import annotations
import argparse, hashlib, json, random, statistics, sys, time
from collections import Counter
from pathlib import Path
EXP=Path(__file__).resolve().parent; ROOT=EXP.parents[2]
sys.path.insert(0,str(ROOT/'mitsake')); sys.path.insert(0,str(EXP))
from scrabble_engine.agents import _board_after,_rank_search_candidates,_subtract_keys,_tile_key,_tiles_after_play
from scrabble_engine.evaluate import leave_value,remaining_letters
from scrabble_engine.klv2_reader import configured_klv2_path,lexicon_uses_klv2
from scrabble_engine.lexicon import default_lexicon_path,get_cached_lexicon
from scrabble_engine.moves import generate_plays,generate_plays_best
from scrabble_engine.native_bridge import native_board_has_legal_bingos
from scrabble_engine.tiles import Tile
from M1127_static_exchange_opportunity_diagnostic import parse_view
from M1144_depth2_eight_trial_screen import action_key
FIX=EXP/'M1154_frozen_fixtures.json'; OUT=EXP/'M1154_immediate_bingo_root_results.json'; PROG=EXP/'M1154_progress.jsonl'
DISCOVERY=16; HELDOUT=32

def root_id(move): return hashlib.sha256(repr(move.placement_key()).encode()).hexdigest()[:16]
def seed_for(key): return int.from_bytes(hashlib.sha256(key.encode()).digest()[:8],'big')
def as_tiles(xs): return [Tile('?',True) if x=='?' else Tile(x,False) for x in xs]
def world(view,key):
    q=list(view.unseen.elements()); random.Random(seed_for(key)).shuffle(q)
    return q[:view.opponent_rack_size],q[view.opponent_rack_size:]
def trial(view,move,opp_tokens,bag_order):
    started=time.perf_counter(); opponent=as_tiles(opp_tokens); bag=Counter(bag_order)
    post_root=_board_after(view.board,move); rack=_tiles_after_play(list(view.rack),move.placements)
    need=min(max(0,7-len(rack)),sum(bag.values())); draw=bag_order[:need]
    if draw: _subtract_keys(bag,draw); rack.extend(as_tiles(draw))
    if len(rack)!=7: raise RuntimeError('root refill did not restore seven tiles')
    reply=generate_plays_best(post_root,opponent,view.lexicon).best; reply_score=reply.score if reply else 0
    after=post_root
    if reply is not None: after=_board_after(after,reply); opponent=_tiles_after_play(opponent,reply.placements)
    counter=generate_plays_best(after,rack,view.lexicon).best
    if counter is None: counter_score=0; leave=leave_value([_tile_key(t) for t in rack],lexicon_name=view.lexicon.name)
    else: counter_score=counter.score; leave=leave_value(remaining_letters(rack,counter.placements),lexicon_name=view.lexicon.name)
    utility=move.score-reply_score+counter_score+leave
    if after.tile_count()+len(rack)+len(opponent)+sum(bag.values())!=100: raise RuntimeError('post-reply inventory failed')
    return {'utility':utility,'board':post_root,'rack':rack,'utility_seconds':time.perf_counter()-started}
def hierarchical_ci(rows,key,seed):
    rng=random.Random(seed); vals=[]; n=len(rows)
    for _ in range(10000):
        sample=[]
        for _ in rows:
            r=rng.choice(rows); xs=r[key]; sample.extend(rng.choice(xs) for _ in xs)
        vals.append(sum(sample)/len(sample))
    vals.sort(); return [vals[int(.025*len(vals))],vals[int(.975*len(vals))-1]]
def select_fixtures(lex):
    phase_pools={'early':[],'middle':[]}
    for c in range(1,41):
        p=EXP/f'M1126_depth2_cluster{c:02d}_game1.trace.jsonl'; pending=None; seen=set()
        for line in p.read_text(encoding='utf-8').splitlines():
            e=json.loads(line)
            if e.get('event')=='decision_start': pending=e; continue
            if e.get('event')!='decision_complete' or pending is None: continue
            if e.get('engine')=='Mitsake':
                raw=pending['view']; bag=int(raw['bag_count']); phase='early' if bag>=45 else 'middle' if 20<=bag<=44 else None
                action=e.get('action',{})
                if phase and phase not in seen and len(raw['rack'])==7 and action.get('kind')=='play':
                    view=parse_view(raw,lex)
                    if sum(view.unseen.values())!=view.opponent_rack_size+view.bag_count or view.board.tile_count()+7+view.opponent_rack_size+view.bag_count!=100:
                        raise RuntimeError(f'inventory failure cluster {c}')
                    plays=generate_plays(view.board,view.rack,lex); actual=next((m for m in plays if m.placement_key()==action_key(action)),None)
                    roots=_rank_search_candidates(plays,view,candidates=6,candidate_pool='equity')
                    if actual is not None and len(roots)==6:
                        payload=json.dumps({'view':raw,'action':action},sort_keys=True,separators=(',',':'))
                        phase_pools[phase].append({'cluster':c,'phase':phase,'view':raw,'action':action,
                           'view_action_sha256':hashlib.sha256(payload.encode()).hexdigest(),'root_ids':[root_id(m) for m in roots],
                           'actual_in_root_pool':any(root_id(actual)==root_id(m) for m in roots)})
                        seen.add(phase)
            pending=None
    used=set(); selected=[]
    for phase in ('early','middle'):
        n=0
        for r in phase_pools[phase]:
            if r['cluster'] in used: continue
            selected.append(r); used.add(r['cluster']); n+=1
            if n==6: break
        if n!=6: raise RuntimeError(f'incomplete {phase} cohort')
    return selected
def main():
    ap=argparse.ArgumentParser(); ap.add_argument('mode',choices=('preflight','execute')); args=ap.parse_args()
    lex=get_cached_lexicon(str(default_lexicon_path()))
    if not lexicon_uses_klv2(lex.name): raise RuntimeError('local NWL23 KLV2 unavailable')
    if args.mode=='preflight':
        if any(x.exists() for x in (FIX,OUT,PROG)): raise RuntimeError('refusing overwrite')
        rows=select_fixtures(lex)
        FIX.write_text(json.dumps({'experiment':'M1154','status':'PREFLIGHT_PASS_BEFORE_SAMPLING','worlds_per_view':48,'fixtures':rows},indent=2)+'\n',encoding='utf-8')
        print(json.dumps({'status':'PREFLIGHT_PASS','views':len(rows),'early':sum(x['phase']=='early' for x in rows),
                          'middle':sum(x['phase']=='middle' for x in rows),'clusters':[x['cluster'] for x in rows],
                          'actual_action_in_six_roots':sum(x['actual_in_root_pool'] for x in rows)},indent=2)); return
    frozen=json.loads(FIX.read_text(encoding='utf-8'))['fixtures']; views=[]
    for row in frozen:
        v=parse_view(row['view'],lex); plays=generate_plays(v.board,v.rack,lex); roots=_rank_search_candidates(plays,v,candidates=6,candidate_pool='equity')
        if [root_id(m) for m in roots]!=row['root_ids']: raise RuntimeError('frozen root identities changed')
        views.append((row,v,roots))
    PROG.write_text('',encoding='utf-8'); started=time.perf_counter(); results=[]
    for row,v,roots in views:
        worlds=[world(v,f'M1154|{row["view_action_sha256"]}|{i}') for i in range(DISCOVERY+HELDOUT)]
        for op,b in worlds:
            if Counter(op+b)!=v.unseen: raise RuntimeError('sampled world inventory mismatch')
        disc=[[] for _ in roots]; root_boards=[[] for _ in roots]; root_racks=[[] for _ in roots]; utility_work=0.0
        for op,b in worlds[:DISCOVERY]:
            for ri,m in enumerate(roots):
                x=trial(v,m,op,b); disc[ri].append(x['utility']); root_boards[ri].append(x['board']); root_racks[ri].append(x['rack']); utility_work+=x['utility_seconds']
        bingo_rates=[]; bingo_work=0.0
        for i in range(6):
            t=time.perf_counter(); hits=native_board_has_legal_bingos(root_boards[i][0],root_racks[i],lex); bingo_work+=time.perf_counter()-t
            if len(hits)!=DISCOVERY: raise RuntimeError('batch bingo length mismatch')
            bingo_rates.append(sum(hits)/DISCOVERY)
        means=[statistics.mean(x) for x in disc]; control=max(range(6),key=lambda i:(means[i],-i))
        eligible=[i for i in range(6) if means[i]>=means[control]-2.0]
        candidate=max(eligible,key=lambda i:(bingo_rates[i],i==control,means[i],-i))
        held_u=[]; held_b=[]; ctrl_b=[]; cand_b=[]; cb=[]; kb=[]; candidate_boards=[]; candidate_racks=[]; hutility=0.0
        for op,b in worlds[DISCOVERY:]:
            x=trial(v,roots[control],op,b); hutility+=x['utility_seconds']; cb.append(x['board']); kb.append(x['rack'])
            if candidate==control: y=x
            else: y=trial(v,roots[candidate],op,b); hutility+=y['utility_seconds']
            held_u.append(y['utility']-x['utility'])
            candidate_boards.append(y['board']); candidate_racks.append(y['rack'])
        t=time.perf_counter(); ctrl_hits=native_board_has_legal_bingos(cb[0],kb,lex); bingo_work+=time.perf_counter()-t
        if candidate==control: cand_hits=ctrl_hits
        else:
            t=time.perf_counter(); cand_hits=native_board_has_legal_bingos(candidate_boards[0],candidate_racks,lex); bingo_work+=time.perf_counter()-t
        if len(ctrl_hits)!=HELDOUT or len(cand_hits)!=HELDOUT: raise RuntimeError('held-out bingo length mismatch')
        held_b=[int(a)-int(b) for a,b in zip(cand_hits,ctrl_hits)]; ctrl_b=ctrl_hits; cand_b=cand_hits
        results.append({'phase':row['phase'],'cluster':row['cluster'],'view_hash':row['view_action_sha256'],
            'control_root':roots[control].placement_key(),'candidate_root':roots[candidate].placement_key(),'changed':candidate!=control,
            'control_discovery_utility':means[control],'candidate_discovery_utility':means[candidate],
            'control_discovery_bingo_rate':bingo_rates[control],'candidate_discovery_bingo_rate':bingo_rates[candidate],
            'heldout_utility_deltas':held_u,'heldout_bingo_deltas':held_b,'heldout_control_bingo':ctrl_b,'heldout_candidate_bingo':cand_b,
            'mean_utility_delta':statistics.mean(held_u),'mean_bingo_delta':statistics.mean(held_b),
            'selection_work_ratio':(utility_work+bingo_work)/max(1e-9,utility_work)})
        PROG.open('a',encoding='utf-8').write(json.dumps({'completed':len(results),'total':len(views),'cluster':row['cluster'],'elapsed_seconds':time.perf_counter()-started})+'\n')
    mu=statistics.mean(x['mean_utility_delta'] for x in results); mb=statistics.mean(x['mean_bingo_delta'] for x in results)
    phase={p:{'n':sum(x['phase']==p for x in results),'changed':sum(x['phase']==p and x['changed'] for x in results),
      'mean_utility_delta':statistics.mean(x['mean_utility_delta'] for x in results if x['phase']==p),
      'mean_bingo_delta':statistics.mean(x['mean_bingo_delta'] for x in results if x['phase']==p)} for p in ('early','middle')}
    ratio=sorted(x['selection_work_ratio'] for x in results)[min(11,int(.9*len(results)))]
    report={'experiment':'M1154','status':'COMPLETE_IMMEDIATE_POST_ROOT_BINGO_SCREEN','views':len(results),'changed':sum(x['changed'] for x in results),
      'mean_heldout_utility_delta':mu,'hierarchical_utility_95_ci':hierarchical_ci(results,'heldout_utility_deltas',1154),
      'mean_heldout_bingo_delta':mb,'hierarchical_bingo_95_ci':hierarchical_ci(results,'heldout_bingo_deltas',1155),
      'phase_summary':phase,'p90_selection_work_ratio':ratio,'runtime_seconds':time.perf_counter()-started,'results':results,
      'limitations':['development proxy, not game outcome','M1126 game1 views; same historical panel, fresh positions','uniform hidden opponent rack model','immediate post-root board excludes opponent reply'],
      'sha256':{str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in (Path(__file__),Path(default_lexicon_path()),Path(configured_klv2_path()),ROOT/'mitsake/scrabble_engine/agents.py',ROOT/'mitsake/scrabble_engine/moves.py',ROOT/'mitsake/scrabble_native/src/lib.rs')}}
    OUT.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8'); print(json.dumps({k:v for k,v in report.items() if k!='results'},indent=2))
if __name__=='__main__': main()
