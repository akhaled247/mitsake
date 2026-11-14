import json, os, time
from pathlib import Path
from scripts.m423_exact_endgame_early_return import to_view, TRACE
from scripts.m424_exact_minimax_consistency import from_key, SEED, TURN
from scrabble_engine.endgame import game_from_public_view
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.native_bridge import _ensure_trie, _normalize_rng_state, pack_board_cells, native_solve_exact
ROOT=Path(__file__).resolve().parents[2]
def load():
    for f in TRACE.glob('M-417_*.jsonl'):
        for line in f.open(encoding='utf-8'):
            row=json.loads(line)
            if (row.get('seed'),row.get('turn_index'))==(SEED,TURN): return row
    raise ValueError('state missing')
def main():
    os.environ['SCRABBLE_ENGINE']='rust'; lex=get_cached_lexicon(default_lexicon_path()); view=to_view(load(),lex); game=game_from_public_view(view)
    saved=json.loads((ROOT/'ai-vault-scrabble/AI_Vault/experiments/M-423_deadline_aware_exact_endgame_results.json').read_text(encoding='utf-8')); move=from_key(saved['states'][0]['samples'][0]['move'])
    placements=[(p.row,p.col,ord(p.letter)-ord('A'),p.is_blank) for p in move.placements]
    _ensure_trie(lex); import scrabble_native
    args=(game.endgame_mode,game.turn,(game.scores[0],game.scores[1]),game.consecutive_zeros,game.over,[t.token() for t in game.racks[0]],[t.token() for t in game.racks[1]],[t.token() for t in game.bag],pack_board_cells(game.board),_normalize_rng_state(game.to_dict()['rng_state']),placements,move.direction=='H')
    child=game_from_public_view(view); child.apply(move); side_result=native_solve_exact(child,root_player=child.turn,max_rack_tiles=6); side_value=side_result.score_diff if view.player==child.turn else -side_result.score_diff
    out={'experiment_id':'M-428','state':[SEED,TURN],'target_move':['play',[[p.row,p.col,p.letter,p.is_blank] for p in move.placements],move.score],'shared_root_value':-57,'previous_child_value_invalid':-24,'correct_side_to_move_child_value':side_value,'correct_side_solver_root':child.turn,'correct_side_solver_value':side_result.score_diff,'fresh_table_windows':{}}
    for name,alpha,beta in [('full',-1000000000,1000000000),('inherited_alpha',-38,1000000000)]:
        t=time.perf_counter(); value,nodes,probes,hits,ttcuts,maxcuts,mincuts=scrabble_native.solve_exact_endgame_child_window_probe(*args,alpha,beta,None,view.player,6); elapsed=time.perf_counter()-t
        out['fresh_table_windows'][name]={'alpha':alpha,'beta':beta,'value':value,'nodes':nodes,'tt_probes':probes,'tt_hits':hits,'tt_cutoffs':ttcuts,'maximizing_cutoffs':maxcuts,'minimizing_cutoffs':mincuts,'elapsed_seconds':elapsed}
    out['interpretation']='ROOT_AND_CHILD_CONSISTENT' if side_value<=-38 else 'REQUIRES_FURTHER_AUDIT'
    target=ROOT/'ai-vault-scrabble/AI_Vault/experiments/M-428_fresh_table_narrow_window_results.json'; target.write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8'); print(json.dumps(out,indent=2))
if __name__=='__main__': main()
