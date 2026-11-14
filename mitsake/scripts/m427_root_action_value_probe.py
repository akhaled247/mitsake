import json, os, time
from pathlib import Path
from scripts.m423_exact_endgame_early_return import to_view, TRACE
from scripts.m424_exact_minimax_consistency import from_key, SEED, TURN
from scrabble_engine.endgame import game_from_public_view
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.native_bridge import _ensure_trie, _normalize_rng_state, native_solve_exact, pack_board_cells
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
    _ensure_trie(lex); import scrabble_native
    ps=[(p.row,p.col,ord(p.letter)-ord('A'),p.is_blank) for p in move.placements]
    started=time.perf_counter()
    score,nodes,root_raw,is_pass,probe=scrabble_native.solve_exact_endgame_root_probe(game.endgame_mode,game.turn,(game.scores[0],game.scores[1]),game.consecutive_zeros,game.over,[t.token() for t in game.racks[0]],[t.token() for t in game.racks[1]],[t.token() for t in game.bag],pack_board_cells(game.board),_normalize_rng_state(game.to_dict()['rng_state']),ps,move.direction=='H',game.end_reason,view.player,6)
    elapsed=time.perf_counter()-started
    child=game_from_public_view(view); child.apply(move); child_result=native_solve_exact(child,root_player=view.player,max_rack_tiles=6)
    labels=['action_found','action_index','apply_succeeded','alpha_in','beta_in','alpha_after_probe','beta_after_probe','memo_value','memo_bound','returned_value','root_best_before','root_best_after']
    out={'experiment_id':'M-427','state':[SEED,TURN],'target_move':['play',[[p.row,p.col,p.letter,p.is_blank] for p in move.placements],move.score],'root_score':score,'root_nodes':nodes,'root_elapsed_seconds':elapsed,'root_best_move':root_raw,'root_is_pass':is_pass,'probe':dict(zip(labels,probe)),'fresh_child_value':child_result.score_diff,'fresh_child_nodes':child_result.nodes,'consistency':'INCONSISTENT' if child_result.score_diff>score else 'CONSISTENT'}
    target=ROOT/'ai-vault-scrabble/AI_Vault/experiments/M-427_root_action_value_probe_results.json'; target.write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8'); print(json.dumps(out,indent=2))
if __name__=='__main__': main()
