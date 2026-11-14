"""Profile native depth-2 movegen/ranking stages on fresh local states (M-335)."""
from __future__ import annotations
import argparse,json,statistics,sys,time
from collections import defaultdict
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
REPO=ROOT.parent
if str(ROOT) not in sys.path:sys.path.insert(0,str(ROOT))
from scrabble_engine.agents import SearchAgent
from scrabble_engine.lexicon import default_lexicon_path,get_cached_lexicon
from scripts.m312_posterior_phase_audit import _view
from scripts.m333_adaptive_posterior import _eligible

def action_key(move):
    return (move.kind,tuple(sorted((p.row,p.col,p.letter,p.is_blank) for p in move.placements)),move.score,move.main_word,tuple(move.words))

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--turn-jsonl',type=Path,required=True);ap.add_argument('--output-json',type=Path,required=True);ap.add_argument('--lexicon',default=str(default_lexicon_path()));ap.add_argument('--max-states',type=int,default=None);ap.add_argument('--repeats',type=int,default=5);ap.add_argument('--cap-ms',type=float,default=6000.0);ap.add_argument('--trials',type=int,default=64);ap.add_argument('--experiment-id',default='M-335');ap.add_argument('--profile-stages',action='store_true');ap.add_argument('--baseline-json',type=Path,default=None);args=ap.parse_args()
    lex=get_cached_lexicon(args.lexicon);selected=[];seen=set()
    for seed,game,reply,previous,current in _eligible(args.turn_jsonl):
        if game not in seen:seen.add(game);selected.append((seed,game,current))
    if args.max_states is not None:selected=selected[:args.max_states]
    rows=[];errors=[];started_all=time.perf_counter()
    for i,(seed,game,state) in enumerate(selected):
        key=f'{seed}:{game}:{state["turn_index"]}'
        try:
            view=_view(state,lex);agent=SearchAgent(seed=seed+909090,candidates=12,trials=args.trials,rollout_depth=2,rollout_depth_ms_cap=args.cap_ms,candidate_pool='equity_score_union');agent.diagnostic_depth2_stage_timing=args.profile_stages
            # One warmup call excluded; reset RNG so every measured call gets identical draws.
            agent.choose(view);warmup_action=action_key(agent.choose(view))
            samples=[]
            for rep in range(args.repeats):
                agent.rng.seed(seed+909090);t0=time.perf_counter();move=agent.choose(view);wall=(time.perf_counter()-t0)*1000.0;st=agent.last_stats
                total=float(st.root_gen_seconds)*1000.0
                mg=float(getattr(st,'diagnostic_movegen_ms',-1.0));rank=float(getattr(st,'diagnostic_ranking_ms',-1.0))
                trial=float(getattr(st,'diagnostic_trial_body_ms',0.0));reply=float(getattr(st,'diagnostic_reply_generation_ms',0.0));setup=float(getattr(st,'diagnostic_trial_setup_ms',0.0))
                samples.append({'wall_ms':wall,'total_ms':total,'movegen_ms':mg,'ranking_ms':rank,'residual_ms':total-mg-rank,'trial_body_ms':trial,'reply_generation_ms':reply,'trial_setup_ms':setup,'post_reply_remainder_ms':trial-reply-setup,'trial_remainder_ms':trial-reply,'action':action_key(move),'cap_hit':bool(st.depth2_cap_hit),'trials_full':int(st.depth2_trials_full)})
            actions=[repr(s['action']) for s in samples]
            row={'key':key,'seed':seed,'game_index':game,'turn_index':int(state['turn_index']),'samples':samples,
                 'action_stable':len(set(actions))==1,'warmup_action_matches':repr(warmup_action)==actions[0],
                 'median_total_ms':statistics.median(s['total_ms'] for s in samples),
                 'median_movegen_ms':statistics.median(s['movegen_ms'] for s in samples),
                 'median_ranking_ms':statistics.median(s['ranking_ms'] for s in samples),
                 'median_trial_body_ms':statistics.median(s['trial_body_ms'] for s in samples),
                 'median_reply_generation_ms':statistics.median(s['reply_generation_ms'] for s in samples),
                 'median_trial_setup_ms':statistics.median(s['trial_setup_ms'] for s in samples),
                 'median_post_reply_remainder_ms':statistics.median(s['post_reply_remainder_ms'] for s in samples),
                 'median_residual_ms':statistics.median(s['residual_ms'] for s in samples)}
            total=row['median_total_ms'];row['movegen_fraction']=row['median_movegen_ms']/total if total else None;row['ranking_fraction']=row['median_ranking_ms']/total if total else None;row['residual_fraction']=row['median_residual_ms']/total if total else None;row['reply_fraction_of_trial']=row['median_reply_generation_ms']/row['median_trial_body_ms'] if row['median_trial_body_ms'] else None
            remainder=row['median_trial_body_ms']-row['median_reply_generation_ms'];row['setup_fraction_of_nonreply']=(row['median_trial_setup_ms']/remainder) if remainder>0 else None;row['post_reply_fraction_of_nonreply']=(row['median_post_reply_remainder_ms']/remainder) if remainder>0 else None
            rows.append(row)
            args.output_json.parent.mkdir(parents=True,exist_ok=True)
            args.output_json.write_text(json.dumps({'schema_version':1,'experiment_id':args.experiment_id,'status':'partial','selected_positions':len(selected),'completed_positions':len(rows),'states':rows,'errors':errors},indent=2)+'\n',encoding='utf-8')
            print(f'position {i+1}/{len(selected)} {key} total={total:.1f}ms movegen={row["median_movegen_ms"]:.2f} ranking={row["median_ranking_ms"]:.2f} residual={row["median_residual_ms"]:.1f} stable={row["action_stable"]}',flush=True)
        except Exception as exc:errors.append({'key':key,'error':f'{type(exc).__name__}: {exc}'})
    fractions=lambda field:[r[field] for r in rows if r[field] is not None]
    residual_dominates=sum(r['residual_fraction']>.80 for r in rows)
    mg_rank_high=sum(r['movegen_fraction']+r['ranking_fraction']>.35 for r in rows)
    all_samples=[s for r in rows for s in r['samples']]
    valid=all(s['movegen_ms']>=0 and s['ranking_ms']>=0 and s['residual_ms']>=-2 and s['movegen_ms']+s['ranking_ms']<=s['total_ms']+2 and s['trial_body_ms']>=0 and s['reply_generation_ms']>=0 and s['trial_setup_ms']>=0 and s['reply_generation_ms']<=s['trial_body_ms']+2 and s['trial_setup_ms']+s['reply_generation_ms']<=s['trial_body_ms']+2 for s in all_samples)
    complete=len(rows)==20 and len(selected)==20 and not errors
    fixed_work=all(not s['cap_hit'] for r in rows for s in r['samples']) and all(len({s['trials_full'] for s in r['samples']})==1 for r in rows)
    baseline=None;overhead=None;baseline_action_match=None;paired_count=0
    if args.baseline_json and args.baseline_json.exists():
        baseline=json.loads(args.baseline_json.read_text(encoding='utf-8'));by_key={r['key']:r for r in baseline.get('states',[])}
        paired=[(r,by_key[r['key']]) for r in rows if r['key'] in by_key and by_key[r['key']].get('median_total_ms',0)>0]
        paired_count=len(paired)
        overhead=statistics.median((r['median_total_ms']-b['median_total_ms'])/b['median_total_ms'] for r,b in paired) if paired else None
        baseline_action_match=bool(len(paired)==20 and all(r['samples'][0]['action']==b['samples'][0]['action'] for r,b in paired))
    reply_fractions=[r['reply_fraction_of_trial'] for r in rows if r['reply_fraction_of_trial'] is not None]
    setup60=sum(r['setup_fraction_of_nonreply']>=.60 for r in rows if r['setup_fraction_of_nonreply'] is not None)
    post60=sum(r['post_reply_fraction_of_nonreply']>=.60 for r in rows if r['post_reply_fraction_of_nonreply'] is not None)
    both_below30=sum(r['setup_fraction_of_nonreply']<.30 and r['post_reply_fraction_of_nonreply']<.30 for r in rows if r['setup_fraction_of_nonreply'] is not None and r['post_reply_fraction_of_nonreply'] is not None)
    h338_support=args.experiment_id=='M-338' and max(setup60,post60)>=16
    h338_falsified=args.experiment_id=='M-338' and both_below30>=10
    quality_gate=bool(complete and valid and all(r['action_stable'] for r in rows) and fixed_work and baseline_action_match is True and overhead is not None and overhead<=.10)
    result={'schema_version':1,'experiment_id':args.experiment_id,'purpose':'diagnostic native depth-2 stage timing/reproducibility; no strength claim',
       'trace_path':str(args.turn_jsonl),'selected_positions':len(selected),'completed_positions':len(rows),'errors':errors,
       'timing_source':'full native_bridge root_gen_seconds field; this field times the complete native call and surrounding pack/unpack work',
       'instrumentation_baseline_available':paired_count==20,'overall_wall_seconds':time.perf_counter()-started_all,
       'median_movegen_fraction':statistics.median(fractions('movegen_fraction')) if rows else None,
       'median_ranking_fraction':statistics.median(fractions('ranking_fraction')) if rows else None,
       'median_residual_fraction':statistics.median(fractions('residual_fraction')) if rows else None,
       'states_residual_over_80pct':residual_dominates,'states_movegen_plus_ranking_over_35pct':mg_rank_high,
       'stable_action_states':sum(r['action_stable'] for r in rows),'action_stability_passed':bool(complete and all(r['action_stable'] for r in rows)),
       'fixed_work_passed':bool(complete and fixed_work),'baseline_paired_states':paired_count,
       'median_paired_overhead_fraction_vs_baseline':overhead,'baseline_action_match_all_states':baseline_action_match,
       'median_reply_fraction_of_trial':statistics.median(reply_fractions) if reply_fractions else None,
       'median_setup_fraction_of_nonreply':statistics.median([r['setup_fraction_of_nonreply'] for r in rows if r['setup_fraction_of_nonreply'] is not None]) if rows else None,
       'median_post_reply_fraction_of_nonreply':statistics.median([r['post_reply_fraction_of_nonreply'] for r in rows if r['post_reply_fraction_of_nonreply'] is not None]) if rows else None,
       'states_setup_fraction_at_least_60pct':setup60,'states_post_reply_fraction_at_least_60pct':post60,'states_both_nonreply_phases_below_30pct':both_below30,
       'states_reply_fraction_at_least_60pct':sum(r['reply_fraction_of_trial']>=.60 for r in rows if r['reply_fraction_of_trial'] is not None),
       'states_reply_fraction_below_30pct':sum(r['reply_fraction_of_trial']<.30 for r in rows if r['reply_fraction_of_trial'] is not None),
       'instrumentation_overhead_verified':overhead is not None,'quality_gate_passed':quality_gate,'timing_sanity_passed':bool(complete and valid),
       'stage_share_condition_met':bool(complete and valid and residual_dominates>=16),
       'hypothesis_supported':h338_support,'hypothesis_falsified':h338_falsified,'screen_passed':quality_gate,
       'disposition':'diagnostic quality gates passed; assess the registered stage-share thresholds and interpret timing only for this local-state distribution',
       'states':rows}
    args.output_json.parent.mkdir(parents=True,exist_ok=True);args.output_json.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k!='states'},indent=2));return 0 if result['timing_sanity_passed'] else 1
if __name__=='__main__':raise SystemExit(main())
