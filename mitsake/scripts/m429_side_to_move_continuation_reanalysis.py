import json, os, time
from pathlib import Path
from scripts.m423_exact_endgame_early_return import to_view, TRACE
from scripts.m424_exact_minimax_consistency import from_key
from scrabble_engine.endgame import game_from_public_view
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.native_bridge import native_solve_exact
ROOT=Path(__file__).resolve().parents[2]
STATES={(20267171,10),(20267202,13),(20267238,12)}
def rows():
    out=[]
    for batch in [f'training-{i:02d}' for i in range(1,13)]+[f'validation-{i:02d}' for i in range(1,4)]:
        p=TRACE/f'M-417_{batch}.jsonl'
        for line in p.open(encoding='utf-8'):
            r=json.loads(line)
            if (r.get('seed'),r.get('turn_index')) in STATES: out.append(r)
    assert {(r['seed'],r['turn_index']) for r in out}==STATES
    return out
def main():
    os.environ['SCRABBLE_ENGINE']='rust'; lex=get_cached_lexicon(default_lexicon_path())
    frozen=json.loads((ROOT/'ai-vault-scrabble/AI_Vault/experiments/M-423_deadline_aware_exact_endgame_results.json').read_text(encoding='utf-8'))
    bykey={(e['seed'],e['turn_index']):e for e in frozen['states']}; result=[]
    for row in rows():
        key=(row['seed'],row['turn_index']); entry=bykey[key]; view=to_view(row,lex); samples=[]
        for old in entry['samples']:
            move=from_key(old['move']); game=game_from_public_view(view); game.apply(move)
            if game.over: utility=game.scores[view.player]-game.scores[1-view.player]; nodes=0; elapsed=0.0; child_actor=game.turn
            else:
                child_actor=game.turn; started=time.perf_counter(); solved=native_solve_exact(game,root_player=child_actor,max_rack_tiles=6); elapsed=time.perf_counter()-started; nodes=solved.nodes
                utility=solved.score_diff if child_actor==view.player else -solved.score_diff
            samples.append({'repeat':old['repeat'],'move':old['move'],'root_oracle_value':entry['oracle_score_diff'],'previous_invalid_utility':old['fallback_exact_utility'],'previous_invalid_regret':old['utility_regret_vs_oracle'],'child_actor':child_actor,'corrected_utility':utility,'corrected_regret':entry['oracle_score_diff']-utility,'child_nodes':nodes,'child_seconds':elapsed})
        result.append({'seed':key[0],'turn_index':key[1],'oracle_score_diff':entry['oracle_score_diff'],'samples':samples})
    out={'experiment_id':'M-429','status':'complete','test_split_opened':False,'states':result,'all_corrected_regrets_nonnegative':all(s['corrected_regret']>=0 for e in result for s in e['samples'])}
    target=ROOT/'ai-vault-scrabble/AI_Vault/experiments/M-429_side_to_move_continuation_reanalysis_results.json'; target.write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8'); print(json.dumps(out,indent=2))
if __name__=='__main__': main()
