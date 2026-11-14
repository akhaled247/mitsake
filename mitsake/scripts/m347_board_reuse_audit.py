"""Measure repeated own-response boards across sampled racks without caching."""
from __future__ import annotations
import argparse, json, statistics, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from scrabble_engine.agents import SearchAgent
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scripts.m312_posterior_phase_audit import _view
from scripts.m333_adaptive_posterior import _eligible

def action_key(move):
    return (move.kind, tuple(sorted((p.row,p.col,p.letter,p.is_blank) for p in move.placements)), move.score, move.main_word, tuple(move.words))

def call(agent, view, seed):
    agent.rng.seed(seed)
    started = time.perf_counter()
    move = agent.choose(view)
    wall = (time.perf_counter()-started)*1000
    st = agent.last_stats
    return {'wall_ms':wall, 'call_ms':st.root_gen_seconds*1000, 'action':action_key(move),
            'cap_hit':bool(st.depth2_cap_hit), 'trials_full':int(st.depth2_trials_full),
            'response_calls':int(getattr(st,'diagnostic_response_calls',0)),
            'response_duplicates':int(getattr(st,'diagnostic_response_duplicates',0)),
            'response_board_duplicates':int(getattr(st,'diagnostic_response_board_duplicates',0)),
            'response_ms':float(getattr(st,'diagnostic_our_response_ms',0.0)),
            'duplicate_ms':float(getattr(st,'diagnostic_response_duplicate_ms',0.0))}

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--turn-jsonl',type=Path,required=True)
    ap.add_argument('--output-json',type=Path,required=True)
    ap.add_argument('--lexicon',default=str(default_lexicon_path()))
    args=ap.parse_args(); lex=get_cached_lexicon(args.lexicon)
    selected=[]; seen=set()
    for seed,game,reply,previous,current in _eligible(args.turn_jsonl):
        if game not in seen:
            seen.add(game); selected.append((seed,game,current))
        if len(selected)==20: break
    rows=[]; errors=[]; started=time.perf_counter()
    for i,(seed,game,state) in enumerate(selected):
        ident=f'{seed}:{game}:{state["turn_index"]}'; view=_view(state,lex); s=seed+909090
        off=SearchAgent(seed=s,candidates=12,trials=8,rollout_depth=2,rollout_depth_ms_cap=60000,candidate_pool='equity_score_union')
        on=SearchAgent(seed=s,candidates=12,trials=8,rollout_depth=2,rollout_depth_ms_cap=60000,candidate_pool='equity_score_union')
        off.diagnostic_depth2_stage_timing=True; on.diagnostic_depth2_stage_timing=True
        off.diagnostic_response_cache_probe=False; on.diagnostic_response_cache_probe=True
        try:
            warm=((off,'off'),(on,'on')) if i%2==0 else ((on,'on'),(off,'off'))
            for agent,_ in warm: call(agent,view,s)
            pairs=[]
            for rep in range(2):
                order=((off,'off'),(on,'on')) if (i+rep)%2==0 else ((on,'on'),(off,'off'))
                observed={name:call(agent,view,s) for agent,name in order}
                a,b=observed['off'],observed['on']
                pairs.append({'off':a,'on':b,'action_match':a['action']==b['action'],
                              'work_match':a['trials_full']==b['trials_full'],
                              'overhead_fraction':(b['call_ms']-a['call_ms'])/a['call_ms'] if a['call_ms'] else None})
            on_runs=[p['on'] for p in pairs]
            calls=statistics.median(x['response_calls'] for x in on_runs)
            dups=statistics.median(x['response_duplicates'] for x in on_runs)
            board_dups=statistics.median(x['response_board_duplicates'] for x in on_runs)
            dup_ms=statistics.median(x['duplicate_ms'] for x in on_runs)
            response_ms=statistics.median(x['response_ms'] for x in on_runs)
            frac=dups/calls if calls else 0.0
            board_frac=board_dups/calls if calls else 0.0
            time_frac=dup_ms/response_ms if response_ms else 0.0
            rows.append({'key':ident,'pairs':pairs,'actions_match':all(p['action_match'] for p in pairs),
                         'work_matches':all(p['work_match'] for p in pairs),
                         'cap_free':all(not p[x]['cap_hit'] for p in pairs for x in ('off','on')),
                         'median_off_ms':statistics.median(p['off']['call_ms'] for p in pairs),
                         'median_on_ms':statistics.median(p['on']['call_ms'] for p in pairs),
                         'median_overhead_fraction':statistics.median(p['overhead_fraction'] for p in pairs),
                         'median_response_calls':calls,'median_response_duplicates':dups,
                         'duplicate_fraction':frac,'median_response_board_duplicates':board_dups,
                         'board_duplicate_fraction':board_frac,'median_duplicate_ms':dup_ms,
                         'duplicate_time_fraction_of_response':time_frac})
            args.output_json.parent.mkdir(parents=True,exist_ok=True)
            args.output_json.write_text(json.dumps({'schema_version':1,'experiment_id':'M-347','status':'partial','selected_positions':len(selected),'completed_positions':len(rows),'states':rows,'errors':errors},indent=2)+'\n',encoding='utf-8')
            print(f'position {i+1}/{len(selected)} {ident} board_dup={board_frac:.1%} exact_dup={frac:.1%} overhead={rows[-1]["median_overhead_fraction"]*100:.2f}%',flush=True)
        except Exception as exc:
            errors.append({'key':ident,'error':f'{type(exc).__name__}: {exc}'})
    complete=len(rows)==20 and not errors
    overheads=[r['median_overhead_fraction'] for r in rows]
    quality=bool(complete and all(r['actions_match'] and r['work_matches'] and r['cap_free'] for r in rows) and statistics.median(overheads)<=.10)
    result={'schema_version':1,'experiment_id':'M-347','purpose':'board-only response repetition audit; no actual caching or strength claim',
            'selected_positions':len(selected),'completed_positions':len(rows),'errors':errors,
            'overall_wall_seconds':time.perf_counter()-started,
            'paired_median_overhead_fraction':statistics.median(overheads) if overheads else None,
            'all_actions_match':complete and all(r['actions_match'] for r in rows),
            'all_work_counts_match':complete and all(r['work_matches'] for r in rows),
            'all_calls_cap_free':complete and all(r['cap_free'] for r in rows),
            'quality_gate_passed':quality,'median_duplicate_fraction':statistics.median(r['duplicate_fraction'] for r in rows) if rows else None,
            'median_exact_state_duplicate_fraction':statistics.median(r['duplicate_fraction'] for r in rows) if rows else None,
            'median_board_duplicate_fraction':statistics.median(r['board_duplicate_fraction'] for r in rows) if rows else None,
            'median_duplicate_time_fraction':statistics.median(r['duplicate_time_fraction_of_response'] for r in rows) if rows else None,
            'max_board_duplicate_fraction':max((r['board_duplicate_fraction'] for r in rows),default=None),
            'states_board_duplicate_ge_5pct':sum(r['board_duplicate_fraction']>=.05 for r in rows),
            'states_board_duplicate_ge_10pct':sum(r['board_duplicate_fraction']>=.10 for r in rows),
            'states_with_zero_exact_state_duplicates':sum(r['duplicate_fraction']==0 for r in rows),
            'states':rows}
    args.output_json.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k!='states'},indent=2))
    return 0 if quality else 1

if __name__=='__main__': raise SystemExit(main())
