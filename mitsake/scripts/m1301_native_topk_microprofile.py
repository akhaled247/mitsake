from __future__ import annotations
import hashlib,json,statistics,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];REPO=ROOT.parent;EXP=REPO/'ai-vault-scrabble'/'AI_Vault'/'experiments';sys.path.insert(0,str(ROOT))
import scrabble_native
from scrabble_engine.board import Board
from scrabble_engine.lexicon import default_lexicon_path,get_cached_lexicon
from scrabble_engine.moves import Placement
from scrabble_engine.native_bridge import _ensure_trie,_rack_counts,native_topk_static_equity,pack_board_cells,pack_cross_masks
from scrabble_engine.tiles import Tile

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
 out=EXP/'M1301_native_topk_microprofile.json'
 if out.exists():raise SystemExit('M1301 output collision')
 source=EXP/'M1185_cpu_selfplay_throughput_games.jsonl'
 samples=[]
 for line in source.read_text(encoding='utf-8').splitlines():
  obj=json.loads(line)
  if 'rows' in obj:samples.extend(obj['rows'])
 samples=samples[::max(1,len(samples)//128)][:128]
 lex=get_cached_lexicon(default_lexicon_path());_ensure_trie(lex)
 full=[];pack_board=[];pack_rack=[];pack_cross=[];raw_times=[];wrapper_raw=[];n=0
 for row in samples:
  board=Board(); flat=row['board']
  if len(flat)!=225:raise RuntimeError('bad M1185 board row')
  for i,ch in enumerate(flat):
   if ch!='.':board.grid[i//15][i%15]=Tile(ch.upper(),ch.islower());board._placed_count+=1
  rack=tuple(Tile(t.upper(),t.islower() or t=='?') for t in row['rack'])
  pb=pack_board_cells(board);rc=_rack_counts(rack)
  t=time.perf_counter_ns();pb2=pack_board_cells(board);pack_board.append(time.perf_counter_ns()-t)
  t=time.perf_counter_ns();rc2=_rack_counts(rack);pack_rack.append(time.perf_counter_ns()-t)
  t=time.perf_counter_ns();cm=pack_cross_masks(board,lex);pack_cross.append(time.perf_counter_ns()-t)
  t=time.perf_counter_ns();raw=scrabble_native.topk_plays_static_equity(pb,rc,cm,8);raw_ns=time.perf_counter_ns()-t;raw_times.append(raw_ns)
  t=time.perf_counter_ns();wrapped=native_topk_static_equity(board,rack,lex,k=8);full_ns=time.perf_counter_ns()-t;full.append(full_ns)
  if len(wrapped)!=len(raw):raise RuntimeError('wrapper/raw cardinality mismatch')
  for (value,score,word,r,c,direction,placements),(v,m) in zip(raw,wrapped):
   converted=tuple((int(p.row),int(p.col),ord(p.letter)-65,bool(p.is_blank)) for p in m.placements)
   if (int(score),str(word),int(r),int(c),str(direction),converted)!=(m.score,m.main_word,m.row,m.col,m.direction,tuple((int(x[0]),int(x[1]),int(x[2]),bool(x[3])) for x in placements)):
    raise RuntimeError('wrapper/raw move parity mismatch')
  n+=1
 payload={'experiment':'M1301','purpose':'native top-k hot-path attribution on frozen M1185 public states','positions':n,'repeat_count':1,
  'full_bridge_ms':{'median':statistics.median(full)/1e6,'mean':statistics.fmean(full)/1e6,'p95':sorted(full)[int(.95*(n-1))]/1e6},
  'raw_extension_ms':{'median':statistics.median(raw_times)/1e6,'mean':statistics.fmean(raw_times)/1e6,'p95':sorted(raw_times)[int(.95*(n-1))]/1e6},
  'python_input_packing_ms':{'board_median':statistics.median(pack_board)/1e6,'rack_median':statistics.median(pack_rack)/1e6,'cross_masks_median':statistics.median(pack_cross)/1e6},
  'median_estimated_wrapper_extra_ms':(statistics.median(full)-statistics.median(raw_times))/1e6,
  'median_raw_extension_share':statistics.median(raw)/statistics.median(full) if False else statistics.median(raw_times)/statistics.median(full),
  'wrapper_raw_move_parity':'PASS','calls':n,'source_sha256':sha(source),'runner_sha256':sha(Path(__file__)),'native_binary_sha256':sha(Path(scrabble_native.__file__)),'native_binary_path':str(Path(scrabble_native.__file__).resolve()),'lexicon_sha256':sha(default_lexicon_path())}
 with out.open('x',encoding='utf-8',newline='\n') as f:json.dump(payload,f,indent=2);f.write('\n')
 print(json.dumps(payload,indent=2))
if __name__=='__main__':main()

