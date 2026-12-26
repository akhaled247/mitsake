from __future__ import annotations
import hashlib, json, random, sys, time
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/'mitsake'),str(ROOT/'mitsake'/'scripts')]
import m1381_empirical_wdl_objective as m81
import m1383_conditional_depth2 as m83
import m1386_replay_verified_reply_model as m86
from scrabble_engine.agents import SearchAgent
from scrabble_engine.m692_public_data import deserialize_view
from scrabble_engine.native_bridge import native_rank_search_candidates
from scrabble_engine.moves import notation
EXP=ROOT/'ai-vault-scrabble'/'AI_Vault'/'experiments'
PREREG=EXP/'M1387_level5_reply_terminal_screen_preregistration.md'
LOCK=EXP/'M1387_actions_locked.json'
PROGRESS=EXP/'M1387_terminal_progress.jsonl'
RESULT=EXP/'M1387_terminal_results.json'
ENGINE_START=138710001; WORLD_START=138720000; BOOT_SEED=138730001
CAP_MS=1800.0

def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(s): return hashlib.sha256(s.encode()).hexdigest()
def cohorts():
    strata, available=m81.load_eligible()
    smoke,pilot,confirm=m81.select_cohorts(strata,available)
    used={int(smoke['source_cluster'])}|{int(r['source_cluster']) for r in pilot+confirm}
    prior83={int(r['source_cluster']) for r in m83.cohorts()}
    raw,_=m86.collect(m86.VALID_SOURCE,'M1372')
    _,valid=m86.choose_clusters(raw,'M1372',m86.VALID_CLUSTERS)
    prior86=set(valid)
    used |= prior83 | prior86
    roots={}
    for label,rows in strata.items():
        for r in rows:
            seed=int(r['source_cluster'])
            if seed not in used:
                old=roots.get(seed)
                key=digest(f"M1387|root|{seed}|{r['source_turn']}")
                if old is None or key<old[0]: roots[seed]=(key,r)
    eligible=[roots[s][1] for s in sorted(roots,key=lambda x:digest(f'M1387|cluster|{x}'))]
    if len(eligible)<9: raise RuntimeError(f"M1387 cohort infeasible: {len(eligible)}/9")
    return eligible[0],eligible[1:9],{'eligible_disjoint':len(eligible),'m1381_clusters':len(used-prior83-prior86),'m1383_clusters':len(prior83),'m1386_clusters':len(prior86)}

def choose(root,seed,reply):
    view=deserialize_view(root['public_view'],m81.LEXICON)
    agent=SearchAgent(seed=seed,candidates=6,trials=4,exact_endgame=True,exact_endgame_tile_threshold=6,
      reply_eval=reply,rollout_depth=1,rollout_depth_ms_cap=CAP_MS,reject_score_sacrifice_override=True,
      candidate_pool='equity')
    support=list(native_rank_search_candidates(view,candidates=6,candidate_pool='equity'))
    start=time.perf_counter_ns(); move=agent.choose(view); elapsed=(time.perf_counter_ns()-start)/1e6
    if not any(move==m for m in support): raise RuntimeError('selected action outside equity top six')
    stats=agent.last_stats
    return {'move':move,'action':m81.move_id(move),'legal_in_top6':True,'decision_ms':elapsed,
      'completed_trials':int(getattr(stats,'simulations',0)),'native_ms':float(getattr(stats,'native_search_call_ms',0.0))}

def main():
    m81.load_freeze(require_model=False); m81.load_lexicon()
    smoke,roots,counts=cohorts()
    smoke_actions={a:choose(smoke,ENGINE_START-1,a) for a in ('max_score','level5_mix')}
    smoke_ok=all(x['legal_in_top6'] and x['decision_ms']<=2050 for x in smoke_actions.values())
    if not smoke_ok: raise RuntimeError('activation/clock smoke failed; no outcomes opened')
    rows=[]
    for i,r in enumerate(roots):
      arms={a:choose(r,ENGINE_START+i,a) for a in ('max_score','level5_mix')}
      rows.append({'index':i,'source_cluster':int(r['source_cluster']),'source_turn':int(r['source_turn']),
       'public_root_sha256':m81.root_id(r),'stratum':r['stratum'],
       'policies':{a:{k:v for k,v in x.items() if k!='move'} for a,x in arms.items()},
       '_moves':{a:x['move'] for a,x in arms.items()}})
    timing={a:{'p50_ms':float(np.percentile([r['policies'][a]['decision_ms'] for r in rows],50)),
      'p95_ms':float(np.percentile([r['policies'][a]['decision_ms'] for r in rows],95)),
      'max_ms':float(max(r['policies'][a]['decision_ms'] for r in rows)),
      'mean_ms':float(np.mean([r['policies'][a]['decision_ms'] for r in rows])),
      'projected_game_total_ms':float(np.mean([r['policies'][a]['decision_ms'] for r in rows])*12.307)} for a in ('max_score','level5_mix')}
    gate=all(x['p95_ms']<=2000 and x['max_ms']<=2050 for x in timing.values())
    payload={'experiment':'M1387','stage':'actions_locked' if gate else 'stopped_clock_gate',
      'preregistration_sha256':sha(PREREG),'source_sha256':sha(m81.SOURCE),'smoke_cluster':int(smoke['source_cluster']),
      'cohort_counts':counts,'engine_seed_range':[ENGINE_START,ENGINE_START+7],
      'world_seed_range':[WORLD_START,WORLD_START+31],'worlds_per_root':4,'smoke':{
        a:{k:v for k,v in x.items() if k!='move'} for a,x in smoke_actions.items()},
      'timing':timing,'action_changes':sum(r['policies']['max_score']['action']!=r['policies']['level5_mix']['action'] for r in rows),
      'clock_gate_passed':gate,'roots':[{k:v for k,v in r.items() if k!='_moves'} for r in rows]}
    LOCK.write_text(json.dumps(payload,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    if not gate: raise RuntimeError('M1387 action clock gate failed; terminal outcomes not opened')
    with PROGRESS.open('x',encoding='utf-8') as f:
      mp=[]; spread=[]; wdl={a:{'W':0,'D':0,'L':0} for a in ('max_score','level5_mix')}; per_root=[]
      for i,(r,locked) in enumerate(zip(roots,rows)):
        view=deserialize_view(r['public_view'],m81.LEXICON); actor=int(view.player); dmp=[]; dsp=[]
        for wi in range(4):
          world=WORLD_START+i*4+wi; outcomes={}
          for arm in ('max_score','level5_mix'):
            game=m81.terminal.make_world(view,world); game.apply(r['_moves'][arm])
            scores=m81.terminal.finish(game,random.Random(world ^ 0x4D31333837))
            diff=int(scores[actor]-scores[1-actor]); outcomes[arm]={'mp':1. if diff>0 else .5 if diff==0 else 0.,'spread':diff}
            wdl[arm]['W' if diff>0 else 'D' if diff==0 else 'L']+=1
          dmp.append(outcomes['level5_mix']['mp']-outcomes['max_score']['mp'])
          dsp.append(outcomes['level5_mix']['spread']-outcomes['max_score']['spread'])
          f.write(json.dumps({'root_index':i,'world_index':wi,'world_seed':world,
            'source_cluster':int(r['source_cluster']),'public_root_sha256':locked['public_root_sha256'],
            'mp_delta_level5_minus_max_score':dmp[-1],'spread_delta_level5_minus_max_score':dsp[-1]})+'\n'); f.flush()
        mp.append(float(np.mean(dmp))); spread.append(float(np.mean(dsp)))
      rng=np.random.default_rng(BOOT_SEED); x=np.asarray(mp)
      boot=rng.choice(x,size=(20000,len(x)),replace=True).mean(axis=1); ci=[float(v) for v in np.percentile(boot,[2.5,97.5])]
      mean=float(np.mean(mp)); result={'experiment':'M1387','stage':'terminal_complete','roots':len(roots),'paired_worlds':32,
       'mp_delta_level5_minus_max_score':{'mean_per_root':mean,'cluster_bootstrap_ci95':ci,'positive_roots':sum(v>0 for v in mp),'negative_roots':sum(v<0 for v in mp)},
       'spread_delta_per_root':{'mean':float(np.mean(spread)),'cluster_bootstrap_ci95':[float(v) for v in np.percentile(rng.choice(np.asarray(spread),size=(20000,len(spread)),replace=True).mean(axis=1),[2.5,97.5])]},
       'policy_wdl':wdl,'action_changes':payload['action_changes'],'timing':timing,
       'bootstrap_seed':BOOT_SEED,'advance':bool(mean>=.02 and ci[0]>0),
       'preregistration_sha256':payload['preregistration_sha256'],'source_sha256':payload['source_sha256']}
      RESULT.write_text(json.dumps(result,indent=2,allow_nan=False)+'\n',encoding='utf-8'); print(json.dumps(result,indent=2))
if __name__=='__main__': main()
