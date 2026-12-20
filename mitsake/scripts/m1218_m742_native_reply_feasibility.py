from __future__ import annotations
import copy, hashlib, json, subprocess, sys, time
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[2]; EXP=ROOT/'ai-vault-scrabble'/'AI_Vault'/'experiments'
PROGRESS=EXP/'M1218_m742_native_reply_movegen_progress.jsonl'; OUT=EXP/'M1218_m742_native_reply_movegen_results.json'; CAP=120.; SEED=12180001
def progress(stage,**kw):
 with PROGRESS.open('a',encoding='utf-8') as f:f.write(json.dumps({'stage':stage,**kw},sort_keys=True)+'\n')
def move_id(m):
 if m.kind!='play':return (m.kind,tuple(m.exchange),m.score)
 return ('play',tuple((p.row,p.col,p.letter,bool(p.is_blank)) for p in m.placements),m.score)
def worker():
 sys.path.insert(0,str(ROOT))
 from scrabble_engine.game import Game
 from scrabble_engine.lexicon import default_lexicon_path,get_cached_lexicon
 from scrabble_engine.moves import generate_plays,tie_key
 from scrabble_engine.m742_subgame import compile_game,_maximin,CompiledGame
 from scrabble_engine import m742_scrabble_adapter as adapter
 from scrabble_engine.native_bridge import native_list_plays
 t0=time.perf_counter();lex=get_cached_lexicon(str(default_lexicon_path()));game=Game.new(lex,seed=SEED)
 for _ in range(10):
  legal=generate_plays(game.board,game.racks[game.turn],lex)
  if not legal:raise RuntimeError('fixture has no legal play')
  game.apply(max(legal,key=lambda m:(m.score,tie_key(m))))
 roots=tuple(generate_plays(game.board,game.racks[game.turn],lex))
 if game.over or len(roots)<2:raise RuntimeError('fixture misses root eligibility')
 public={'fixture_seed':SEED,'source_plies':len(game.history),'board_tile_count':game.board.tile_count(),'bag_count':len(game.bag),'root_legal_action_count':len(roots),'fixture_public_sha256':adapter._public_digest(game),'lexicon_sha256':hashlib.sha256(default_lexicon_path().read_bytes()).hexdigest()}
 setup=time.perf_counter()-t0;progress('fixture_ready',setup_seconds=setup,**public)
 worlds=adapter._worlds_from_public(game);state=copy.deepcopy(worlds[0]);state.apply(roots[0]);v=state.public_view(state.turn)
 py=generate_plays(v.board,v.rack,v.lexicon);native=native_list_plays(v.board,v.rack,v.lexicon)
 if sorted(map(move_id,py))!=sorted(map(move_id,native)):raise AssertionError(f'Python/native mismatch {len(py)} vs {len(native)}')
 progress('parity_pass',legal_moves=len(py));original=adapter.generate_plays;adapter.generate_plays=native_list_plays
 try:
  started=time.perf_counter();tree,struct=adapter.build_sampled_scrabble_subgame(game,roots);tree_s=time.perf_counter()-started
 finally:adapter.generate_plays=original
 progress('tree_built',tree_seconds=tree_s,**struct);compiled=compile_game(tree)
 finite=all(np.isfinite(getattr(compiled,n)).all() for n in ('payoff','row_constraints','row_rhs','col_constraints','col_rhs'))
 if not finite:raise ArithmeticError('non-finite sequence-form arrays')
 value,_,_=_maximin(compiled);swapped=CompiledGame(payoff=-compiled.payoff.T,row_sequences=compiled.col_sequences,col_sequences=compiled.row_sequences,row_constraints=compiled.col_constraints,row_rhs=compiled.col_rhs,col_constraints=compiled.row_constraints,col_rhs=compiled.row_rhs,information_sets=compiled.information_sets,terminal_paths=compiled.terminal_paths)
 opp,_,_=_maximin(swapped);gap=abs(value+opp)
 if gap>1e-8:raise ArithmeticError(f'duality gap {gap}')
 result={'experiment_id':'M1218','status':'NATIVE_FEASIBILITY_PASS','fixture':public,'setup_seconds':setup,'parity_legal_move_count':len(py),'tree_build_seconds':tree_s,'information_set_count':compiled.information_sets,'terminal_path_count':compiled.terminal_paths,'matrix_shape':list(compiled.payoff.shape),'sequence_form_arrays_finite':finite,'duality_gap':gap,'parent_wall_cap_seconds':CAP,'strength_inference':'none'}
 OUT.write_text(json.dumps(result,indent=2,sort_keys=True)+'\n',encoding='utf-8');progress('complete',status=result['status']);print(json.dumps(result,indent=2))
def main():
 if '--worker' in sys.argv:worker();return
 if PROGRESS.exists() or OUT.exists():raise FileExistsError('refusing to overwrite M1218 artifacts')
 p=subprocess.Popen([sys.executable,'-m','scripts.m1218_m742_native_reply_feasibility','--worker'],cwd=ROOT);start=time.perf_counter()
 while p.poll() is None:
  if time.perf_counter()-start>CAP:p.kill();p.wait();raise TimeoutError(f'M1218 exceeded {CAP}s')
  time.sleep(.05)
 if p.returncode:raise RuntimeError(f'M1218 worker exit {p.returncode}')
if __name__=='__main__':main()
