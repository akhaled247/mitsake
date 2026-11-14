"""Audit cross-mask-aware, rack-assigned anchor bounds against exhaustive moves."""
from __future__ import annotations
import argparse, json, statistics, sys, time
from functools import lru_cache
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path: sys.path.insert(0,str(ROOT))
import scrabble_native
from scrabble_engine.board import PREMIUMS
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.move_gen_context import _anchors
from scrabble_engine.native_bridge import _ensure_trie, pack_board_cells, pack_cross_masks
from scripts.m312_posterior_phase_audit import _view
from scripts.m333_adaptive_posterior import _eligible

N=15
VALUE={'A':1,'B':3,'C':3,'D':2,'E':1,'F':4,'G':2,'H':4,'I':1,'J':8,'K':5,'L':1,'M':3,'N':1,'O':1,'P':3,'Q':10,'R':1,'S':1,'T':1,'U':1,'V':4,'W':4,'X':8,'Y':4,'Z':10}
LM={'':1,'DL':2,'TL':3}; WM={'':1,'DW':2,'TW':3}

def line_coord(fixed,index,horizontal): return (fixed,index) if horizontal else (index,fixed)

def tile_value(tile): return 0 if tile.is_blank else VALUE[tile.letter]

def interval_bound(board,fixed,horizontal,start,end,rack_tiles,cross_masks):
    cells=[line_coord(fixed,i,horizontal) for i in range(start,end+1)]
    empties=[(r,c) for r,c in cells if board.grid[r][c] is None]
    if not empties or len(empties)>len(rack_tiles): return None
    word_mult=1; main_occupied=0; cross_constant=0; premium_data=[]; allowed=[]
    for r,c in cells:
        tile=board.grid[r][c]
        if tile is not None:
            main_occupied+=tile_value(tile); continue
        prem=PREMIUMS[r][c]
        letter_mult=LM.get(prem,1); square_word=WM.get(prem,1)
        word_mult*=square_word
        # Optimistic perpendicular word, if any adjacent existing run exists.
        dr,dc=(1,0) if horizontal else (0,1)
        adjacent=0; has_neighbor=False
        for sign in (-1,1):
            rr,cc=r+sign*dr,c+sign*dc
            while 0<=rr<N and 0<=cc<N and board.grid[rr][cc] is not None:
                has_neighbor=True; adjacent+=tile_value(board.grid[rr][cc])
                rr+=sign*dr; cc+=sign*dc
        if has_neighbor: cross_constant+=adjacent*square_word
        premium_data.append((letter_mult,letter_mult*square_word if has_neighbor else 0))
        idx=(r*N+c)*2+(0 if horizontal else 1)
        allowed.append(cross_masks[idx])
    if any(mask==0 for mask in allowed): return None
    coefficients=[lm*word_mult+cross for lm,cross in premium_data]
    @lru_cache(maxsize=None)
    def assign(cell,used):
        if cell==len(empties): return 0
        best=-1
        mask=allowed[cell]; coeff=coefficients[cell]
        for ti,(letter_idx,value,is_blank) in enumerate(rack_tiles):
            if used & (1<<ti): continue
            if not is_blank and not (mask & (1<<letter_idx)): continue
            tail=assign(cell+1,used|(1<<ti))
            if tail>=0: best=max(best,value*coeff+tail)
        return best
    tile_score=assign(0,0)
    if tile_score<0: return None
    return main_occupied*word_mult+cross_constant+tile_score+(50 if len(empties)==7 else 0)

def anchor_orientation_bound(board,anchor,horizontal,rack_tiles,cross_masks):
    r,c=anchor; fixed,anchor_idx=(r,c) if horizontal else (c,r); best=0
    for start in range(anchor_idx+1):
        for end in range(anchor_idx,N):
            if start>0 and board.grid[line_coord(fixed,start-1,horizontal)[0]][line_coord(fixed,start-1,horizontal)[1]] is not None: continue
            if end<N-1 and board.grid[line_coord(fixed,end+1,horizontal)[0]][line_coord(fixed,end+1,horizontal)[1]] is not None: continue
            value=interval_bound(board,fixed,horizontal,start,end,rack_tiles,cross_masks)
            if value is not None: best=max(best,value)
    return best

def anchor_bound(board,anchor,rack_tiles,cross_masks):
    return max(anchor_orientation_bound(board,anchor,h,rack_tiles,cross_masks) for h in (True,False))

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--turn-jsonl',type=Path,required=True);ap.add_argument('--output-json',type=Path,required=True)
    ap.add_argument('--lexicon',default=str(default_lexicon_path()));args=ap.parse_args()
    lex=get_cached_lexicon(args.lexicon);selected=[];seen=set()
    for seed,game,reply,previous,current in _eligible(args.turn_jsonl):
        if game not in seen: seen.add(game);selected.append((seed,game,current))
        if len(selected)==20: break
    rows=[];started=time.perf_counter()
    for i,(seed,game,state) in enumerate(selected):
        view=_view(state,lex);_ensure_trie(view.lexicon);anchors=_anchors(view.board)
        rack_tiles=[(ord(tile.letter)-ord('A'),tile.value,tile.is_blank) for tile in view.rack]
        packed_masks=pack_cross_masks(view.board,view.lexicon)
        cross_masks=packed_masks
        bounds={(a,h):anchor_orientation_bound(view.board,a,h,rack_tiles,cross_masks) for a in anchors for h in (True,False)}
        from scrabble_engine.moves import _rack_counts
        rack=_rack_counts(view.rack)
        plays=scrabble_native.list_plays(pack_board_cells(view.board),rack,packed_masks)
        violations=[];scored_by_anchor={a:[] for a in anchors}
        for play in plays:
            score=int(play[0]);horizontal=(play[4]=='H');placements=play[5]
            covered={pos for pos in anchors if any((p[0],p[1])==pos for p in placements)}
            if not anchors and placements: covered={(7,7)}
            for a in covered:
                bound=bounds[(a,horizontal)]
                scored_by_anchor.setdefault(a,[]).append(score)
                if score>bound: violations.append({'score':score,'bound':bound,'anchor':a,'placements':placements})
        best_score=max((int(p[0]) for p in plays),default=0)
        anchor_bounds={a:max(bounds[(a,True)],bounds[(a,False)]) for a in anchors}
        prunable=sum(anchor_bounds[a]<best_score for a in anchors)
        rows.append({'key':f'{seed}:{game}:{state["turn_index"]}','anchor_count':len(anchors),'legal_move_count':len(plays),
                     'best_score':best_score,'bound_violation_count':len(violations),'violations':violations[:3],
                     'anchors_below_best':prunable,'prunable_anchor_fraction':prunable/len(anchors) if anchors else 0.0,
                     'anchors_with_legal_move':sum(bool(v) for v in scored_by_anchor.values()),
                     'minimum_slack_on_legal_anchors':min((anchor_bounds[a]-max(scores) for a,scores in scored_by_anchor.items() if scores),default=None),
                     'orientation_bounds':[[a[0],a[1],h,bounds[(a,h)]] for a in sorted(anchors) for h in (True,False)]})
        args.output_json.parent.mkdir(parents=True,exist_ok=True)
        partial={'schema_version':1,'experiment_id':'M-346-orientation','status':'partial','states':rows}
        args.output_json.write_text(json.dumps(partial,indent=2)+'\n',encoding='utf-8')
        print(f'position {i+1}/{len(selected)} moves={len(plays)} anchors={len(anchors)} violations={len(violations)} selective={rows[-1]["prunable_anchor_fraction"]:.1%}',flush=True)
    total_violations=sum(r['bound_violation_count'] for r in rows)
    result={'schema_version':1,'experiment_id':'M-346-orientation','purpose':'orientation-specific cross-mask and exact rack-assignment bound audit; no pruning or strength claim',
            'selected_positions':len(selected),'completed_positions':len(rows),'total_legal_moves':sum(r['legal_move_count'] for r in rows),
            'total_anchors':sum(r['anchor_count'] for r in rows),'total_bound_violations':total_violations,
            'median_prunable_anchor_fraction':statistics.median(r['prunable_anchor_fraction'] for r in rows) if rows else None,
            'states_selective_at_least_20pct':sum(r['prunable_anchor_fraction']>=.20 for r in rows),
            'correctness_gate_passed':len(rows)==20 and total_violations==0,
            'hypothesis_supported':len(rows)==20 and total_violations==0 and sum(r['prunable_anchor_fraction']>=.20 for r in rows)>=12,
            'overall_wall_seconds':time.perf_counter()-started,'states':rows}
    args.output_json.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k!='states'},indent=2))
    return 0 if result['correctness_gate_passed'] else 1

if __name__=='__main__': raise SystemExit(main())
