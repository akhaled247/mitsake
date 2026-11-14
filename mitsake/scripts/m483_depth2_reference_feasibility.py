"""M483 one-state feasibility probe for a full-depth-2 fixed-world reference."""
from __future__ import annotations
import argparse, hashlib, json, math, random, sys, time
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
REPO=ROOT.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0,str(ROOT))
from scripts.m482_decision_leverage_pilot import _posterior, _rack_set, _states
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.native_bridge import native_diagnostic_depth2_trial_value, native_rank_search_candidates
from scrabble_engine.search_sampling import stable_candidate_id
EX=REPO/'ai-vault-scrabble/AI_Vault/experiments'
TRACE=EX/'M-482-panel/M-482_control.jsonl'
AUDIT=EX/'M-482-panel/M-482_control_M310_audit.json'
RAW=EX/'M-482_decision_leverage_attempt2_results.json'
LIMIT_SECONDS=300.0
WORLDS=32


def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()

def run(output: Path):
    if output.exists(): raise FileExistsError(f'refusing overwrite: {output}')
    started=time.perf_counter(); deadline=started+LIMIT_SECONDS
    raw=json.loads(RAW.read_text(encoding='utf-8'))
    frozen=next(r for r in raw['states'] if r['seed']==20268178 and r['game_index']==0 and r['state_index']==2)
    lexicon=get_cached_lexicon(default_lexicon_path())
    states=_states(TRACE,AUDIT,lexicon)
    state=next(s for s in states if s['seed']==20268178 and s['game_index']==0 and s['turn_index']==frozen['turn_index'])
    moves=native_rank_search_candidates(state['current_view'],candidates=12,candidate_pool='equity_score_union')[:12]
    ids=[stable_candidate_id(m) for m in moves]
    if ids != frozen['candidate_ids']: raise ValueError('M310/attempt-2 candidate identity mismatch')
    state['candidates']=moves
    posterior=_posterior(state)
    if not posterior['updated']: raise ValueError('frozen posterior update did not complete')
    racks={
      'posterior':_rack_set(state,posterior,'m483_ref_post',WORLDS,True),
      'uniform':_rack_set(state,posterior,'m483_ref_uniform',WORLDS,False),
    }
    rows=[]; calls=0
    for arm in ('posterior','uniform'):
      for wi,rack in enumerate(racks[arm]):
       for mi,move in enumerate(moves):
        if time.perf_counter()>=deadline: break
        # Same hypothetical root refill random stream for the same world/root across arms.
        refill_seed=int.from_bytes(hashlib.sha256(f'M483:{wi}:refill'.encode()).digest()[:8],'little')
        value=native_diagnostic_depth2_trial_value(state['current_view'],move,rack,seed=refill_seed,transition='legacy')
        calls+=1
        if not math.isfinite(value): raise ValueError('non-finite depth-2 utility')
        rows.append({'arm':arm,'world_index':wi,'candidate_index':mi,'candidate_id':ids[mi],'value':value})
       if time.perf_counter()>=deadline: break
      if time.perf_counter()>=deadline: break
    complete=calls==2*WORLDS*len(moves)
    by_arm={a:sum(r['arm']==a for r in rows) for a in ('posterior','uniform')}
    result={
      'experiment_id':'M-483','status':'FEASIBILITY_PASS' if complete else 'INFEASIBLE_OR_INCOMPLETE',
      'interpretation_limit':'Single archived development state; no strength or posterior-value claim.',
      'source_state':{'seed':20268178,'game_index':0,'state_index':2,'turn_index':frozen['turn_index']},
      'candidate_ids':ids,'candidate_count':len(ids),'worlds_per_arm':WORLDS,
      'calls_completed':calls,'calls_expected':2*WORLDS*len(moves),'calls_by_arm':by_arm,
      'elapsed_seconds':time.perf_counter()-started,'wall_cap_seconds':LIMIT_SECONDS,
      'posterior_wall_ms':posterior['wall_ms'],'finite_values':all(math.isfinite(r['value']) for r in rows),
      'trace_sha256':sha(TRACE),'audit_sha256':sha(AUDIT),'attempt2_sha256':sha(RAW),
      'values':rows,
    }
    output.parent.mkdir(parents=True,exist_ok=True)
    output.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k!='values'},indent=2))
    return result

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();run(a.output)
