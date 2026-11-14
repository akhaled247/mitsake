"""Interleaved profiling-off/on overhead check for M-339."""
from __future__ import annotations
import argparse,json,statistics,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:sys.path.insert(0,str(ROOT))
from scrabble_engine.agents import SearchAgent
from scrabble_engine.lexicon import default_lexicon_path,get_cached_lexicon
from scripts.m312_posterior_phase_audit import _view
from scripts.m333_adaptive_posterior import _eligible

def key(move):return (move.kind,tuple(sorted((p.row,p.col,p.letter,p.is_blank) for p in move.placements)),move.score,move.main_word,tuple(move.words))
def call(agent,view,seed):
    agent.rng.seed(seed);t=time.perf_counter();move=agent.choose(view);wall=(time.perf_counter()-t)*1000;st=agent.last_stats
    return {'wall_ms':wall,'call_ms':st.root_gen_seconds*1000,'action':key(move),'cap_hit':bool(st.depth2_cap_hit),'trials_full':int(st.depth2_trials_full),'movegen_ms':getattr(st,'diagnostic_movegen_ms',0.0),'ranking_ms':getattr(st,'diagnostic_ranking_ms',0.0),'trial_body_ms':getattr(st,'diagnostic_trial_body_ms',0.0),'reply_ms':getattr(st,'diagnostic_reply_generation_ms',0.0),'setup_ms':getattr(st,'diagnostic_trial_setup_ms',0.0)}
def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--turn-jsonl',type=Path,required=True);ap.add_argument('--output-json',type=Path,required=True);ap.add_argument('--lexicon',default=str(default_lexicon_path()));args=ap.parse_args();lex=get_cached_lexicon(args.lexicon)
    selected=[];seen=set()
    for seed,game,reply,previous,current in _eligible(args.turn_jsonl):
        if game not in seen:seen.add(game);selected.append((seed,game,current))
    rows=[];errors=[];started=time.perf_counter()
    for i,(seed,game,state) in enumerate(selected):
        k=f'{seed}:{game}:{state["turn_index"]}';view=_view(state,lex);s=seed+909090
        off=SearchAgent(seed=s,candidates=12,trials=8,rollout_depth=2,rollout_depth_ms_cap=60000,candidate_pool='equity_score_union');off.diagnostic_depth2_stage_timing=False
        on=SearchAgent(seed=s,candidates=12,trials=8,rollout_depth=2,rollout_depth_ms_cap=60000,candidate_pool='equity_score_union');on.diagnostic_depth2_stage_timing=True
        try:
            warm_order=((off,'off'),(on,'on')) if i%2==0 else ((on,'on'),(off,'off'))
            for agent,_ in warm_order:call(agent,view,s)
            pairs=[]
            for rep in range(2):
                order=((off,'off'),(on,'on')) if (i+rep)%2==0 else ((on,'on'),(off,'off'))
                observed={name:call(agent,view,s) for agent,name in order}
                a,b=observed['off'],observed['on'];pairs.append({'off':a,'on':b,'action_match':a['action']==b['action'],'work_match':a['trials_full']==b['trials_full'],'overhead_fraction':(b['call_ms']-a['call_ms'])/a['call_ms'] if a['call_ms'] else None})
            rows.append({'key':k,'pairs':pairs,'actions_match':all(p['action_match'] for p in pairs),'work_matches':all(p['work_match'] for p in pairs),'cap_free':all(not p[x]['cap_hit'] for p in pairs for x in ('off','on')),'median_off_ms':statistics.median(p['off']['call_ms'] for p in pairs),'median_on_ms':statistics.median(p['on']['call_ms'] for p in pairs),'median_overhead_fraction':statistics.median(p['overhead_fraction'] for p in pairs)})
            args.output_json.parent.mkdir(parents=True,exist_ok=True);args.output_json.write_text(json.dumps({'schema_version':1,'experiment_id':'M-339','status':'partial','selected_positions':len(selected),'completed_positions':len(rows),'states':rows,'errors':errors},indent=2)+'\n',encoding='utf-8')
            print(f'position {i+1}/{len(selected)} {k} overhead={rows[-1]["median_overhead_fraction"]*100:.2f}% parity={rows[-1]["actions_match"]}',flush=True)
        except Exception as exc:errors.append({'key':k,'error':f'{type(exc).__name__}: {exc}'})
    overheads=[r['median_overhead_fraction'] for r in rows];complete=len(rows)==20 and not errors
    actions=complete and all(r['actions_match'] for r in rows);work=complete and all(r['work_matches'] for r in rows);caps=complete and all(r['cap_free'] for r in rows)
    result={'schema_version':1,'experiment_id':'M-339','purpose':'same-process interleaved diagnostic profiling overhead; no strength claim','selected_positions':len(selected),'completed_positions':len(rows),'errors':errors,'overall_wall_seconds':time.perf_counter()-started,'paired_median_overhead_fraction':statistics.median(overheads) if overheads else None,'all_actions_match':actions,'all_work_counts_match':work,'all_calls_cap_free':caps,'quality_gate_passed':bool(complete and actions and work and caps),'hypothesis_supported':bool(complete and actions and work and caps and statistics.median(overheads)<=.10),'hypothesis_falsified':bool(complete and (not actions or not work or not caps or statistics.median(overheads)>.10)),'states':rows}
    args.output_json.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8');print(json.dumps({k:v for k,v in result.items() if k!='states'},indent=2));return 0 if result['quality_gate_passed'] else 1
if __name__=='__main__':raise SystemExit(main())
