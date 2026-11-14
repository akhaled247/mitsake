import json, os, time
from pathlib import Path
from scripts.m423_exact_endgame_early_return import to_view, TRACE
from scrabble_engine.endgame import game_from_public_view, solve_exact
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import Move
from scrabble_engine.rules import Placement
from scrabble_engine.native_bridge import native_solve_exact
ROOT=Path(__file__).resolve().parents[2]
def row_for_state():
    for path in TRACE.glob('M-417_*.jsonl'):
        for line in path.open(encoding='utf-8'):
            row=json.loads(line)
            if (row.get('seed'),row.get('turn_index'))==(20267171,10): return row
    raise ValueError('registered state missing')
def move_from_key(key):
    kind, ps, score=key
    if kind=='pass':
        from scrabble_engine.moves import pass_move
        return pass_move()
    places=tuple(Placement(r,c,l,b) for r,c,l,b in ps); horiz=len({p.row for p in places})==1
    return Move(kind=kind,placements=places,score=score,direction='H' if horiz else 'V',row=min(p.row for p in places),col=min(p.col for p in places))
def utility(game, player): return game.scores[player]-game.scores[1-player]
def main():
    os.environ['SCRABBLE_ENGINE']='rust'; row=row_for_state(); view=to_view(row,get_cached_lexicon(default_lexicon_path())); base=game_from_public_view(view); player=view.player
    saved=json.loads((ROOT/'ai-vault-scrabble/AI_Vault/experiments/M-423_deadline_aware_exact_endgame_results.json').read_text(encoding='utf-8')); fallback=move_from_key(saved['states'][0]['samples'][0]['move'])
    out={'experiment_id':'M-425','state':[20267171,10],'turn':base.turn,'root_player':player,'racks':[[t.token() for t in x] for x in base.racks],'scores':base.scores,'results':{}}
    for engine in ['python','rust']:
        t=time.perf_counter(); r=solve_exact(game_from_public_view(view),root_player=player) if engine=='python' else native_solve_exact(game_from_public_view(view),root_player=player,max_rack_tiles=6)
        item={'root_value':r.score_diff,'nodes':r.nodes,'wall_seconds':time.perf_counter()-t,'move':[r.move.kind,[[p.row,p.col,p.letter,p.is_blank] for p in r.move.placements],r.move.score]}
        for label,m in [('root_choice',r.move),('M423_fallback',fallback)]:
            child=game_from_public_view(view); child.apply(m)
            if child.over: val=utility(child,player); nodes=0
            elif engine=='python': cr=solve_exact(child,root_player=player); val=cr.score_diff; nodes=cr.nodes
            else: cr=native_solve_exact(child,root_player=player,max_rack_tiles=6); val=cr.score_diff; nodes=cr.nodes
            item[label+'_child_value']=val; item[label+'_child_nodes']=nodes
        out['results'][engine]=item
    out['interpretation']='INCONSISTENT' if any(x['M423_fallback_child_value']>x['root_value'] for x in out['results'].values()) else 'NO_COUNTEREXAMPLE_REPRODUCED'
    target=ROOT/'ai-vault-scrabble/AI_Vault/experiments/M-425_independent_exact_solver_audit_results.json'; target.write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8'); print(json.dumps(out,indent=2))
if __name__=='__main__': main()
