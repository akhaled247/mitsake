from __future__ import annotations
import hashlib, json, random, sys, time
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/'mitsake'),str(ROOT/'mitsake'/'scripts')]
import m1381_empirical_wdl_objective as m81
import m1387_level5_reply_terminal_screen as prior
import scrabble_engine.agents as agents
from scrabble_engine.agents import SearchAgent
from scrabble_engine.m692_public_data import deserialize_view
from scrabble_engine.native_bridge import native_rank_search_candidates, native_topk_static_equity
from scrabble_engine.moves import generate_plays, notation, tie_key
from scrabble_engine.evaluate import equity
EXP=ROOT/'ai-vault-scrabble'/'AI_Vault'/'experiments'
PREREG=EXP/'M1388_native_level5_reply_preregistration.md'
FREEZE=EXP/'M1388_source_freeze.json'
LOCK=EXP/'M1388_actions_locked.json'
PROGRESS=EXP/'M1388_terminal_progress.jsonl'
RESULT=EXP/'M1388_terminal_results.json'
ENGINE_START=138810001; WORLD_START=138820000; BOOT_SEED=138830001
CAP_MS=1800.0

def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def verify_freeze():
    data=json.loads(FREEZE.read_text(encoding='utf-8-sig'))
    for rel,want in data['files'].items():
        got=sha(ROOT/rel)
        if got!=want: raise RuntimeError(f'frozen source changed: {rel}')

def exact_top3(after,rack,lex):
    plays=generate_plays(after,rack,lex)
    return sorted(plays,key=lambda x:(equity(after,rack,x,lexicon_name=lex.name),x.score,tie_key(x)),reverse=True)[:3]

def choose(root,seed,reply,*,audit=False):
    view=deserialize_view(root['public_view'],m81.LEXICON)
    support=list(native_rank_search_candidates(view,candidates=6,candidate_pool='equity'))
    def make(): return SearchAgent(seed=seed,candidates=6,trials=4,exact_endgame=True,exact_endgame_tile_threshold=6,
      reply_eval=reply,rollout_depth=1,rollout_depth_ms_cap=CAP_MS,reject_score_sacrifice_override=True,candidate_pool='equity')
    checked=[]; real=agents._level5_top_replies
    if audit and reply=='level5_mix':
      audit_agent=make()
      def checking(after,rack,lex,stats):
        got,count=real(after,rack,lex,stats); ref=exact_top3(after,rack,lex)
        checked.append([tie_key(x) for x in got]==[tie_key(x) for x in ref])
        return got,count
      agents._level5_top_replies=checking
      try: audit_move=audit_agent.choose(view)
      finally: agents._level5_top_replies=real
      if len(checked)!=24 or not all(checked):
        raise RuntimeError(f'exact top-three parity failed: {sum(checked)}/{len(checked)}')
    agent=make()
    started=time.perf_counter_ns()
    move=agent.choose(view)
    ms=(time.perf_counter_ns()-started)/1e6
    if audit and reply=='level5_mix' and m81.move_id(audit_move)!=m81.move_id(move):
      raise RuntimeError('audited and timed action replay differed')
    if not any(move==candidate for candidate in support[:6]): raise RuntimeError('action outside legal equity top-six')
    stats=agent.last_stats
    if int(getattr(stats,'simulations',0))!=24: raise RuntimeError('incomplete 24-trial action')
    return {'move':move,'action':m81.move_id(move),'legal_in_top6':True,'decision_ms':ms,
      'completed_trials':24,'parity_queries':len(checked),'parity_exact':all(checked) if checked else None}

def points(d): return 1.0 if d>0 else .5 if d==0 else 0.0

def main():
    verify_freeze();m81.load_lexicon();m81.terminal.native_topk_static_equity=native_topk_static_equity
    smoke,roots,counts=prior.cohorts()
    if len(roots)!=8: raise RuntimeError('M1388 root cohort mismatch')
    smoke_actions={a:choose(smoke,ENGINE_START-1,a,audit=(a=='level5_mix')) for a in ('max_score','level5_mix')}
    if any(not x['legal_in_top6'] or x['decision_ms']>2050 for x in smoke_actions.values()):
      raise RuntimeError('activation smoke failed; terminal outcomes unopened')
    if smoke_actions['level5_mix']['parity_exact'] is not True: raise RuntimeError('smoke top-three parity failed')
    rows=[]
    for i,r in enumerate(roots):
      arms={a:choose(r,ENGINE_START+i,a,audit=(a=='level5_mix')) for a in ('max_score','level5_mix')}
      rows.append({'index':i,'source_cluster':int(r['source_cluster']),'source_turn':int(r['source_turn']),
       'public_root_sha256':m81.root_id(r),'stratum':r['stratum'],'policies':{a:{k:v for k,v in x.items() if k!='move'} for a,x in arms.items()},
       '_moves':{a:x['move'] for a,x in arms.items()}})
    timing={a:{'p50_ms':float(np.percentile([r['policies'][a]['decision_ms'] for r in rows],50)),
      'p95_ms':float(np.percentile([r['policies'][a]['decision_ms'] for r in rows],95)),
      'max_ms':float(max(r['policies'][a]['decision_ms'] for r in rows)),
      'mean_ms':float(np.mean([r['policies'][a]['decision_ms'] for r in rows])),
      'projected_game_total_ms':float(np.mean([r['policies'][a]['decision_ms'] for r in rows])*12.307)} for a in ('max_score','level5_mix')}
    gate=all(x['p95_ms']<=2000 and x['max_ms']<=2050 for x in timing.values())
    changes=sum(r['policies']['max_score']['action']!=r['policies']['level5_mix']['action'] for r in rows)
    payload={'experiment':'M1388','stage':'actions_locked' if gate and changes else 'clock_or_no_action_stop',
      'preregistration_sha256':sha(PREREG),'source_sha256':sha(prior.m81.SOURCE),'cohort_counts':counts,
      'smoke_cluster':int(smoke['source_cluster']),'engine_seed_range':[ENGINE_START,ENGINE_START+7],
      'world_seed_range':[WORLD_START,WORLD_START+31],'worlds_per_root':4,
      'smoke':{a:{**{k:v for k,v in x.items() if k!='move'},'action':m81.move_id(x['move'])} for a,x in smoke_actions.items()},
      'timing':timing,'action_changes':changes,'clock_gate_passed':gate,
      'parity_queries':sum(r['policies']['level5_mix']['parity_queries'] for r in rows),
      'parity_passes':sum(int(r['policies']['level5_mix']['parity_queries']) for r in rows if r['policies']['level5_mix']['parity_exact']),
      'roots':[{k:v for k,v in r.items() if k!='_moves'} for r in rows]}
    LOCK.write_text(json.dumps(payload,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    if not gate or not changes: print(json.dumps({k:v for k,v in payload.items() if k!='roots'},indent=2));return
    with PROGRESS.open('x',encoding='utf-8') as f:
      mps=[];sps=[];wdl={a:{'W':0,'D':0,'L':0} for a in ('max_score','level5_mix')}
      for i,(root,locked) in enumerate(zip(roots,rows)):
        view=deserialize_view(root['public_view'],m81.LEXICON);actor=int(view.player);dmp=[];dsp=[]
        for wi in range(4):
          world=WORLD_START+i*4+wi;out={}
          for arm in ('max_score','level5_mix'):
            game=m81.terminal.make_world(view,world);game.apply(locked['_moves'][arm])
            scores=m81.terminal.finish(game,random.Random(world ^ 0x4D31333838))
            diff=int(scores[actor]-scores[1-actor]);out[arm]={'mp':points(diff),'spread':diff};wdl[arm]['W' if diff>0 else 'D' if diff==0 else 'L']+=1
          dmp.append(out['level5_mix']['mp']-out['max_score']['mp']);dsp.append(out['level5_mix']['spread']-out['max_score']['spread'])
          f.write(json.dumps({'root_index':i,'world_index':wi,'world_seed':world,'source_cluster':int(root['source_cluster']),
           'public_root_sha256':locked['public_root_sha256'],'mp_delta':dmp[-1],'spread_delta':dsp[-1]})+'\n');f.flush()
        mps.append(float(np.mean(dmp)));sps.append(float(np.mean(dsp)))
    rng=np.random.default_rng(BOOT_SEED); x=np.asarray(mps);boot=rng.choice(x,size=(20000,len(x)),replace=True).mean(axis=1);ci=[float(v) for v in np.percentile(boot,[2.5,97.5])]
    result={'experiment':'M1388','stage':'terminal_complete','roots':8,'paired_worlds':32,
      'mp_delta_level5_minus_max_score':{'mean_per_root':float(np.mean(mps)),'cluster_bootstrap_ci95':ci,'positive_roots':sum(x>0 for x in mps),'negative_roots':sum(x<0 for x in mps)},
      'spread_delta_per_root':{'mean':float(np.mean(sps)),'cluster_bootstrap_ci95':[float(x) for x in np.percentile(rng.choice(np.asarray(sps),size=(20000,8),replace=True).mean(axis=1),[2.5,97.5])]},
      'policy_wdl':wdl,'action_changes':changes,'timing':timing,'bootstrap_seed':BOOT_SEED,
      'advance':bool(np.mean(mps)>=.02 and ci[0]>0),'preregistration_sha256':payload['preregistration_sha256'],'source_sha256':payload['source_sha256']}
    RESULT.write_text(json.dumps(result,indent=2,allow_nan=False)+'\n',encoding='utf-8');print(json.dumps(result,indent=2))
if __name__=='__main__':main()
