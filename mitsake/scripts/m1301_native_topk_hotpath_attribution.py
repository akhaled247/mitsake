from __future__ import annotations
import hashlib,importlib,json,statistics,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];REPO=ROOT.parent;EXP=REPO/'ai-vault-scrabble'/'AI_Vault'/'experiments';sys.path.insert(0,str(ROOT))
import scrabble_native
from scrabble_engine.board import Board
from scrabble_engine.lexicon import default_lexicon_path,get_cached_lexicon
from scrabble_engine.native_bridge import _ensure_trie,_rack_counts,native_topk_static_equity,pack_board_cells,pack_cross_masks
from scrabble_engine.tiles import Tile

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def build(flat,rack):
 b=Board()
 for i,ch in enumerate(flat):
  if ch!='.':b.grid[i//15][i%15]=Tile(ch.upper(),ch.islower());b._placed_count+=1
 r=tuple(Tile(t.upper(),t.islower() or t=='?') for t in rack)
 return b,r
def stats(x):
 a=sorted(x);return {'mean_ms':statistics.fmean(x)/1e6,'median_ms':statistics.median(x)/1e6,'p95_ms':a[int(.95*(len(a)-1))]/1e6}
def main():
 out=EXP/'M1301_native_topk_hotpath_attribution.json'
 if out.exists():raise SystemExit('M1301 output collision')
 src=EXP/'M1185_cpu_selfplay_throughput_games.jsonl';rows=[]
 for line in src.read_text(encoding='utf-8').splitlines():
  obj=json.loads(line)
  if 'rows' in obj:rows.extend(obj['rows'])
 stride=max(1,len(rows)//128);rows=rows[::stride][:128]
 lex=get_cached_lexicon(default_lexicon_path());_ensure_trie(lex)
 ext=importlib.import_module('scrabble_native.scrabble_native')
 cold_full=[];cold_cross=[];raw_core=[];bridge_delta=[];parity=True
 for row in rows:
  board1,rack1=build(row['board'],row['rack']);t=time.perf_counter_ns();wrapped=native_topk_static_equity(board1,rack1,lex,k=8);cold_full.append(time.perf_counter_ns()-t)
  board2,rack2=build(row['board'],row['rack']);_ensure_trie(lex);t=time.perf_counter_ns();cross=pack_cross_masks(board2,lex);cold_cross.append(time.perf_counter_ns()-t)
  board3,rack3=build(row['board'],row['rack']);_ensure_trie(lex);pb=pack_board_cells(board3);rc=_rack_counts(rack3);cm=pack_cross_masks(board3,lex);t=time.perf_counter_ns();raw=ext.topk_plays_static_equity(pb,rc,cm,8);raw_core.append(time.perf_counter_ns()-t)
  if len(raw)!=len(wrapped):parity=False
  for item,wrapped_item in zip(raw,wrapped):
   v,score,word,r,c,direction,placements=item;wv,m=wrapped_item
   pkey=tuple((int(x[0]),int(x[1]),chr(65+int(x[2])),bool(x[3])) for x in placements)
   wkey=tuple((x.row,x.col,x.letter,x.is_blank) for x in m.placements)
   if (float(v),int(score),str(word),int(r),int(c),str(direction),pkey)!=(wv,m.score,m.main_word,m.row,m.col,m.direction,wkey):parity=False
  bridge_delta.append(cold_full[-1]-raw_core[-1])
 if not parity:raise RuntimeError('full bridge and raw extension top-k outputs differ')
 payload={'experiment':'M1301','purpose':'cold bridge vs cross-mask vs native extension hot-path attribution','positions':len(rows),'wrapper_total':stats(cold_full),'cross_mask_build_cold':stats(cold_cross),'raw_extension_prepacked':stats(raw_core),
  'paired_wrapper_minus_raw_mean_ms':statistics.fmean(bridge_delta)/1e6,'paired_wrapper_minus_raw_median_ms':statistics.median(bridge_delta)/1e6,
  'raw_extension_share_of_wrapper_median':statistics.median(raw_core)/statistics.median(cold_full),
  'wrapper_raw_move_parity':'PASS','native_extension_path':str(Path(ext.__file__).resolve()),'native_extension_sha256':sha(ext.__file__),
  'source_sha256':sha(src),'runner_sha256':sha(Path(__file__)),'lexicon_sha256':sha(default_lexicon_path())}
 with out.open('x',encoding='utf-8',newline='\n') as f:json.dump(payload,f,indent=2);f.write('\n')
 print(json.dumps(payload,indent=2))
if __name__=='__main__':main()
