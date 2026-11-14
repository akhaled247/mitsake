import json, os
from pathlib import Path
from scripts.m423_exact_endgame_early_return import to_view, TRACE
from scripts.m424_exact_minimax_consistency import from_key, SEED, TURN
from scrabble_engine.endgame import game_from_public_view
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import generate_plays
from scrabble_engine.native_bridge import native_list_plays, native_game_apply, pack_board_cells
ROOT=Path(__file__).resolve().parents[2]
def load():
    for f in TRACE.glob('M-417_*.jsonl'):
        for line in f.open(encoding='utf-8'):
            row=json.loads(line)
            if (row.get('seed'),row.get('turn_index'))==(SEED,TURN): return row
    raise ValueError('state missing')
def key(m): return m.kind,tuple(sorted((p.row,p.col,p.letter,p.is_blank) for p in m.placements)),m.score
def norm_racks(racks): return [sorted(t.token() for t in rack) for rack in racks]
def main():
    os.environ['SCRABBLE_ENGINE']='rust'; lex=get_cached_lexicon(default_lexicon_path()); view=to_view(load(),lex); game=game_from_public_view(view)
    cohort=json.loads((ROOT/'ai-vault-scrabble/AI_Vault/experiments/M-423_deadline_aware_exact_endgame_results.json').read_text(encoding='utf-8'))
    fallback=from_key(cohort['states'][0]['samples'][0]['move'])
    rust_plays=native_list_plays(view.board,view.rack,lex); py_plays=generate_plays(view.board,view.rack,lex)
    keys={key(m) for m in rust_plays}; pykeys={key(m) for m in py_plays}
    rows=[]
    for label,m in [('M423_fallback',fallback)]:
        pychild=game_from_public_view(view); pychild.apply(m); gd=game.to_dict(); snap={'endgame_mode':game.endgame_mode,'turn':game.turn,'scores':game.scores,'consecutive_zeros':game.consecutive_zeros,'over':game.over,'end_reason':game.end_reason,'rack0':gd['racks'][0],'rack1':gd['racks'][1],'bag':gd['bag'],'board':pack_board_cells(game.board),'rng_state':gd['rng_state']}; rustchild=native_game_apply(snap,m,lexicon=lex)
        pyd=pychild.to_dict()
        rows.append({'label':label,'key':key(m),'in_rust_full_root_list':key(m) in keys,'in_python_root_list':key(m) in pykeys,'native_apply':'ok','python_apply':'ok','py_turn':pychild.turn,'rust_turn':rustchild['turn'],'py_scores':pychild.scores,'rust_scores':rustchild['scores'],'py_racks':norm_racks(pychild.racks),'rust_racks':[sorted(rustchild['rack0']),sorted(rustchild['rack1'])],'py_over':pychild.over,'rust_over':rustchild['over'],'py_end_reason':pychild.end_reason,'rust_end_reason':rustchild.get('end_reason')})
    out={'experiment_id':'M-426','state':[SEED,TURN],'native_legal_action_count':len(rust_plays),'python_legal_action_count':len(py_plays),'native_only_count':len(keys-pykeys),'python_only_count':len(pykeys-keys),'actions':rows,'shared_table_per_action_value':'not instrumented; this diagnostic only localizes action/state transitions'}
    out['transition_equal']=all(r['py_turn']==r['rust_turn'] and r['py_scores']==r['rust_scores'] and r['py_racks']==r['rust_racks'] and r['py_over']==r['rust_over'] and r['py_end_reason']==r['rust_end_reason'] for r in rows)
    path=ROOT/'ai-vault-scrabble/AI_Vault/experiments/M-426_native_root_action_audit_results.json'; path.write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8'); print(json.dumps(out,indent=2))
if __name__=='__main__': main()
