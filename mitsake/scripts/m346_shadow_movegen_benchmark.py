"""Paired exhaustive versus diagnostic shadow-best move generation for M-346."""
from __future__ import annotations
import argparse,json,statistics,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path: sys.path.insert(0,str(ROOT))
import scrabble_native
from scrabble_engine.lexicon import default_lexicon_path,get_cached_lexicon
from scrabble_engine.moves import _rack_counts
from scrabble_engine.native_bridge import _ensure_trie,pack_board_cells,pack_cross_masks
from scripts.m312_posterior_phase_audit import _view
from scripts.m333_adaptive_posterior import _eligible

def call(view,shadow):
    board=pack_board_cells(view.board);rack=_rack_counts(view.rack);masks=pack_cross_masks(view.board,view.lexicon)
    started=time.perf_counter()
    move,nodes,total,visited,intervals,exact_assignments,anchor_bounds,bound_ms,search_ms=scrabble_native.best_play_movegen_audit(board,rack,masks,shadow)
    return {'wall_ms':(time.perf_counter()-started)*1000,'move':move,'nodes':int(nodes),
            'anchor_tasks_total':int(total),'anchor_tasks_visited':int(visited),
            'intervals_screened':int(intervals),'exact_interval_assignments':int(exact_assignments),
            'anchor_bounds':anchor_bounds,
            'bound_ms':float(bound_ms),'search_ms':float(search_ms)}

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--turn-jsonl',type=Path,required=True);ap.add_argument('--output-json',type=Path,required=True)
    ap.add_argument('--reference-bounds',type=Path)
    ap.add_argument('--lexicon',default=str(default_lexicon_path()));args=ap.parse_args()
    lex=get_cached_lexicon(args.lexicon);selected=[];seen=set()
    reference={}
    if args.reference_bounds:
        reference={row['key']:{(int(r),int(c),bool(h)):int(b) for r,c,h,b in row['orientation_bounds']}
                   for row in json.loads(args.reference_bounds.read_text(encoding='utf-8'))['states']}
    for seed,game,reply,previous,current in _eligible(args.turn_jsonl):
        if game not in seen:
            seen.add(game);selected.append((seed,game,current))
        if len(selected)==20:break
    states=[];errors=[];started=time.perf_counter()
    for i,(seed,game,state) in enumerate(selected):
        ident=f'{seed}:{game}:{state["turn_index"]}';view=_view(state,lex);_ensure_trie(view.lexicon)
        try:
            warm=((False,True) if i%2==0 else (True,False))
            for mode in warm:call(view,mode)
            pairs=[]
            for rep in range(2):
                order=(False,True) if (i+rep)%2==0 else (True,False)
                results={mode:call(view,mode) for mode in order}
                base,shadow=results[False],results[True]
                pairs.append({'baseline':base,'shadow':shadow,'action_match':base['move']==shadow['move'],
                              'node_reduction':(base['nodes']-shadow['nodes'])/base['nodes'] if base['nodes'] else 0.0,
                              'wall_reduction':(base['wall_ms']-shadow['wall_ms'])/base['wall_ms'] if base['wall_ms'] else 0.0})
            bound_match=None
            if ident in reference:
                observed={(int(r),int(c),bool(h)):int(b) for r,c,h,b in pairs[0]['shadow']['anchor_bounds']}
                bound_match=observed==reference[ident]
            states.append({'key':ident,'pairs':pairs,'action_match':all(p['action_match'] for p in pairs),
                           'anchor_bounds_match_oracle':bound_match,
                           'median_node_reduction':statistics.median(p['node_reduction'] for p in pairs),
                           'median_wall_reduction':statistics.median(p['wall_reduction'] for p in pairs),
                           'median_baseline_nodes':statistics.median(p['baseline']['nodes'] for p in pairs),
                           'median_shadow_nodes':statistics.median(p['shadow']['nodes'] for p in pairs),
                           'median_shadow_tasks_total':statistics.median(p['shadow']['anchor_tasks_total'] for p in pairs),
                           'median_shadow_tasks_visited':statistics.median(p['shadow']['anchor_tasks_visited'] for p in pairs),
                           'median_intervals_screened':statistics.median(p['shadow']['intervals_screened'] for p in pairs),
                           'median_exact_interval_assignments':statistics.median(p['shadow']['exact_interval_assignments'] for p in pairs),
                           'median_shadow_bound_ms':statistics.median(p['shadow']['bound_ms'] for p in pairs),
                           'median_baseline_ms':statistics.median(p['baseline']['wall_ms'] for p in pairs),
                           'median_shadow_ms':statistics.median(p['shadow']['wall_ms'] for p in pairs)})
        except Exception as exc: errors.append({'key':ident,'error':f'{type(exc).__name__}: {exc}'})
        args.output_json.parent.mkdir(parents=True,exist_ok=True)
        args.output_json.write_text(json.dumps({'schema_version':1,'experiment_id':'M-346-shadow-native','status':'partial','states':states,'errors':errors},indent=2)+'\n',encoding='utf-8')
        if states: print(f'position {i+1}/{len(selected)} {ident} parity={states[-1]["action_match"]} nodes={states[-1]["median_node_reduction"]:.1%} wall={states[-1]["median_wall_reduction"]:.1%}',flush=True)
    complete=len(states)==20 and not errors
    result={'schema_version':1,'experiment_id':'M-346-shadow-native','purpose':'diagnostic-only exact best-play parity and work/time comparison',
            'selected_positions':len(selected),'completed_positions':len(states),'errors':errors,'overall_wall_seconds':time.perf_counter()-started,
            'all_action_matches':complete and all(s['action_match'] for s in states),
            'all_anchor_bounds_match_oracle':(not reference) or (complete and all(s['anchor_bounds_match_oracle'] for s in states)),
            'median_node_reduction':statistics.median(s['median_node_reduction'] for s in states) if states else None,
            'median_wall_reduction':statistics.median(s['median_wall_reduction'] for s in states) if states else None,
            'states_node_gate_20pct':sum(s['median_node_reduction']>=.20 for s in states),
            'states_wall_positive':sum(s['median_wall_reduction']>0 for s in states),
            'quality_gate_passed':complete and all(s['action_match'] for s in states) and ((not reference) or all(s['anchor_bounds_match_oracle'] for s in states)),
            'node_compute_gate_passed':complete and statistics.median(s['median_node_reduction'] for s in states)>=.20,
            'wall_compute_gate_passed':complete and statistics.median(s['median_wall_reduction'] for s in states)>=.10,
            'states':states}
    args.output_json.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k!='states'},indent=2))
    return 0 if result['quality_gate_passed'] else 1

if __name__=='__main__':raise SystemExit(main())
