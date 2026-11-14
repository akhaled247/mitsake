"""Held-out adaptive GADDAG posterior cost and action-stability screen (M-333)."""
from __future__ import annotations
import argparse, json, random, statistics, sys, time
from collections import defaultdict
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path: sys.path.insert(0,str(ROOT))
from scrabble_engine import agents
from scrabble_engine.agents import SearchAgent
from scrabble_engine.lexicon import default_lexicon_path,get_cached_lexicon
from scripts.m312_posterior_phase_audit import _prior_move,_view
from scripts.m310_candidate_audit import _with_zero_streaks
from scripts.m315_ex279_timing_gate import _seed

THRESHOLD=45.0
BATCH=16
MAX_BUDGET=128
START_BUDGET=64

def _posterior_tv(a,b):
    da,db=dict(a.particles),dict(b.particles)
    return .5*sum(abs(da.get(k,0.0)-db.get(k,0.0)) for k in da.keys()|db.keys())

def _posterior_max_abs_weight_error(a,b):
    da,db=dict(a.particles),dict(b.particles)
    return max((abs(da.get(k,0.0)-db.get(k,0.0)) for k in da.keys()|db.keys()),default=0.0)

def _eligible(trace_path):
    games=defaultdict(list)
    for line in trace_path.open(encoding='utf-8'):
        row=json.loads(line); games[(int(row['seed']),int(row['game_index']))].append(row)
    selected=[]
    for (seed,game),raw in sorted(games.items()):
        rows=_with_zero_streaks(sorted(raw,key=lambda x:int(x['turn_index'])))
        retained=0
        for i,row in enumerate(rows):
            if (row.get('agent_id')=='macondo-simming' and row.get('move_kind')=='play'
                and i>0 and rows[i-1].get('agent_id')=='search'
                and i+1<len(rows) and rows[i+1].get('agent_id')=='search'
                and int(row['turn_index'])>=8
                and 20<=int(row['bag_count_before'])<=60):
                selected.append((seed,game,row,rows[i-1],rows[i+1]))
                retained+=1
                if retained==2: break
    return selected

def _run(view,previous_view,previous_move,seed,kind):
    original=agents.update_rack_posterior
    def configured(*args,**kwargs):
        if kind=='fixed64':
            kwargs.update(particle_budget=64,adaptive_ess_threshold=None,max_particle_budget=None)
        elif kind=='fixed128':
            kwargs.update(particle_budget=128,adaptive_ess_threshold=None,max_particle_budget=None)
        elif kind=='adaptive':
            kwargs.update(particle_budget=START_BUDGET,adaptive_ess_threshold=THRESHOLD,
                          adaptive_batch_size=BATCH,max_particle_budget=MAX_BUDGET)
        return original(*args,**kwargs)
    agents.update_rack_posterior=configured
    try:
        model='observed_play_softmax_adaptive_gaddag_posterior' if kind=='adaptive' else 'observed_play_softmax_gaddag_posterior'
        agent=SearchAgent(seed=seed,candidates=12,trials=64,opponent_rack_model=model,
            rollout_depth=2,rollout_depth_ms_cap=6000.0,total_decision_deadline_ms=6000.0,
            search_decision_deadline_reserve_ms=250.0,candidate_pool='equity_score_union')
        agent._belief_previous_view=previous_view
        agent._belief_previous_move=previous_move
        started=time.perf_counter(); move=agent.choose(view); elapsed=(time.perf_counter()-started)*1000.0
        return move,agent._current_rack_posterior,elapsed,agent.last_stats
    finally:
        agents.update_rack_posterior=original

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--turn-jsonl',type=Path,required=True)
    ap.add_argument('--output-json',type=Path,required=True)
    ap.add_argument('--lexicon',default=str(default_lexicon_path()))
    ap.add_argument('--max-states',type=int,default=None)
    args=ap.parse_args()
    lex=get_cached_lexicon(args.lexicon)
    import scrabble_native
    scrabble_native.init_gaddag_from_words(sorted(lex.words))
    selected=_eligible(args.turn_jsonl)
    if args.max_states is not None: selected=selected[:args.max_states]
    result_rows=[]; errors=[]
    for index,(game_seed,game,row,prev_row,curr_row) in enumerate(selected):
        key=f'{game_seed}:{game}:{row["turn_index"]}'
        try:
            previous_view=_view(prev_row,lex); current_view=_view(curr_row,lex)
            previous_move=_prior_move(prev_row,previous_view,lex)
            inference_seed=_seed(game_seed,game,int(row['turn_index']))
            order=('fixed64','adaptive','fixed128') if index%2==0 else ('fixed128','adaptive','fixed64')
            runs={}
            for kind in order:
                runs[kind]=_run(current_view,previous_view,previous_move,inference_seed,kind)
            m64,p64,t64,s64=runs['fixed64']; ma,pa,ta,sa=runs['adaptive']; m128,p128,t128,s128=runs['fixed128']
            result_rows.append({
                'key':key,'game_seed':game_seed,'game_index':game,'reply_turn_index':int(row['turn_index']),
                'order':order,'errors':None,
                'particles':{'fixed64':p64.particle_count,'adaptive':pa.particle_count,'fixed128':p128.particle_count},
                'ess':{'fixed64':p64.effective_sample_size,'adaptive':pa.effective_sample_size,'fixed128':p128.effective_sample_size},
                'adaptive_batches':pa.adaptive_batches,'adaptive_stop_reason':pa.adaptive_stop_reason,
                'fallbacks':{'fixed64':p64.fallback_reason,'adaptive':pa.fallback_reason,'fixed128':p128.fallback_reason},
                'inference_ms':{'fixed64':p64.sampling_seconds*1000,'adaptive':pa.sampling_seconds*1000,'fixed128':p128.sampling_seconds*1000},
                'decision_ms':{'fixed64':t64,'adaptive':ta,'fixed128':t128},
                'root_gen_ms':{'fixed64':s64.root_gen_seconds*1000,'adaptive':sa.root_gen_seconds*1000,'fixed128':s128.root_gen_seconds*1000},
                'root_action':{'fixed64':repr(m64),'adaptive':repr(ma),'fixed128':repr(m128)},
                'adaptive_agrees_64':ma==m64,'adaptive_agrees_128':ma==m128,
                'posterior_tv_adaptive_vs_128':_posterior_tv(pa,p128),
                'adaptive_vs_128_weight_max_abs_error':_posterior_max_abs_weight_error(pa,p128),
                'adaptive_cap_parity_required':pa.particle_count==128,
                'adaptive_cap_parity_passed':(pa.particle_count!=128 or _posterior_max_abs_weight_error(pa,p128)<=1e-12),
            })
            print(f'position {index+1}/{len(selected)} {key} particles={pa.particle_count} ESS={pa.effective_sample_size:.1f} root128={ma==m128}',flush=True)
        except Exception as exc:
            errors.append({'key':key,'error':f'{type(exc).__name__}: {exc}'})
    complete=len(result_rows)==len(selected) and not errors
    def mean(name,kind):
        vals=[r[name][kind] for r in result_rows]
        return statistics.mean(vals) if vals else None
    agreement=sum(r['adaptive_agrees_128'] for r in result_rows)
    result={
        'schema_version':1,'experiment_id':'M-333','purpose':'held-out ESS-triggered sequential posterior mechanism screen; no strength claim',
        'trace_path':str(args.turn_jsonl),'selected_positions':len(selected),'completed_positions':len(result_rows),'errors':errors,
        'threshold':THRESHOLD,'batch_size':BATCH,'start_budget':START_BUDGET,'max_budget':MAX_BUDGET,
        'complete':complete,'adaptive_root_agreements_vs_128':agreement,
        'adaptive_root_agreement_rate_vs_128':agreement/len(result_rows) if result_rows else None,
        'adaptive_root_agreements_vs_64':sum(r['adaptive_agrees_64'] for r in result_rows),
        'mean_particles':{k:mean('particles',k) for k in ('fixed64','adaptive','fixed128')},
        'mean_inference_ms':{k:mean('inference_ms',k) for k in ('fixed64','adaptive','fixed128')},
        'adaptive_update_savings_vs_128':1-mean('inference_ms','adaptive')/mean('inference_ms','fixed128') if result_rows else None,
        'adaptive_fallbacks':sum(r['fallbacks']['adaptive'] is not None for r in result_rows),
        'adaptive_cap_parity_failures':sum(not r['adaptive_cap_parity_passed'] for r in result_rows),
        'screen_passed':bool(complete and len(selected)==40 and agreement>=36
            and (1-mean('inference_ms','adaptive')/mean('inference_ms','fixed128'))>=.15
            and sum(r['fallbacks']['adaptive'] is not None for r in result_rows)==0
            and sum(not r['adaptive_cap_parity_passed'] for r in result_rows)==0),
        'positions':result_rows,
    }
    args.output_json.parent.mkdir(parents=True,exist_ok=True)
    args.output_json.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k!='positions'},indent=2))
    return 0 if result['screen_passed'] else 1
if __name__=='__main__': raise SystemExit(main())


