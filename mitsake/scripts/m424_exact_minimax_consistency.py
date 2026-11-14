import json, os
from pathlib import Path
from scripts.m423_exact_endgame_early_return import to_view, TRACE
from scrabble_engine.endgame import game_from_public_view
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import Move, pass_move
from scrabble_engine.rules import Placement
from scrabble_engine.moves import generate_plays
from scrabble_engine.native_bridge import native_solve_exact

ROOT=Path(__file__).resolve().parents[2]
SEED, TURN = 20267171, 10

def load_row():
    for path in TRACE.glob('M-417_*.jsonl'):
        for line in path.open(encoding='utf-8'):
            row=json.loads(line)
            if (row.get('seed'),row.get('turn_index'))==(SEED,TURN): return row
    raise ValueError('registered M417 training state not found')

def from_key(key):
    kind, placements, score=key
    if kind=='pass': return pass_move()
    ps=tuple(Placement(r,c,l,b) for r,c,l,b in placements)
    horizontal=len({p.row for p in ps})==1
    return Move(kind='play',placements=ps,score=score,direction='H' if horizontal else 'V',row=min(p.row for p in ps),col=min(p.col for p in ps))

def solve_child(game, root_player):
    if game.over: return game.scores[root_player]-game.scores[1-root_player], 0, True
    result=native_solve_exact(game,root_player=root_player,max_rack_tiles=6)
    return result.score_diff,result.nodes,False

def main():
    os.environ['SCRABBLE_ENGINE']='rust'
    row=load_row(); lex=get_cached_lexicon(default_lexicon_path()); view=to_view(row,lex)
    base=game_from_public_view(view); root_player=view.player
    public_moves=generate_plays(view.board,view.rack,view.lexicon)
    cohort=json.loads((ROOT/'ai-vault-scrabble/AI_Vault/experiments/M-423_deadline_aware_exact_endgame_results.json').read_text(encoding='utf-8'))
    key=cohort['states'][0]['samples'][0]['move']; fallback=from_key(key)
    root=native_solve_exact(base,root_player=root_player,max_rack_tiles=6)
    results=[]
    for label, move in [('uncapped_root_choice',root.move),('M423_fallback',fallback)]:
        child=game_from_public_view(view); child.apply(move)
        value,nodes,terminal=solve_child(child,root_player)
        results.append({'label':label,'move':[move.kind,[[p.row,p.col,p.letter,p.is_blank] for p in move.placements],move.score],'legal_in_python_root_moves':move.kind=='pass' or any(m.placement_key()==move.placement_key() for m in public_moves),'child_turn':child.turn,'child_terminal':terminal,'child_utility':value,'child_nodes':nodes})
    out={'experiment_id':'M-424','state':[SEED,TURN],'root_player':root_player,'state_turn':base.turn,'racks':[[t.token() for t in x] for x in base.racks],'scores':base.scores,'bag_count':len(base.bag),'root_reported_value':root.score_diff,'root_move':results[0]['move'],'root_nodes':root.nodes,'children':results,'consistency':'FAIL' if any(x['child_utility']>root.score_diff for x in results) else 'PASS'}
    target=ROOT/'ai-vault-scrabble/AI_Vault/experiments/M-424_exact_minimax_consistency_results.json'; target.write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8'); print(json.dumps(out,indent=2))

if __name__=='__main__': main()
