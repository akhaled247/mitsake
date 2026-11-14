"""M552 paired action diagnostic with a post-decision exact-rack reply oracle."""
from __future__ import annotations
import hashlib,json,os,re,subprocess,time,sys
from collections import defaultdict
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];REPO=ROOT.parent;EXP=REPO/"ai-vault-scrabble"/"AI_Vault"/"experiments";FIX=EXP/"M-548_fixtures_retry1";OUT=EXP/"M-552_true_rack_reply_value.json";HELP=REPO/".tools"/"macondo-cgp-bot-v0.13.9-context-bound.exe";MAC=REPO/".tools"/"macondo-v0.13.9";ORT=REPO/".tools"/"onnxruntime-v1.29.1"/"onnxruntime-win-x64-1.29.1"/"lib"/"onnxruntime.dll";TIMEOUT=20.0;CAP=120.0;SEED=hashlib.sha256(b"M532-inference-leaf-budget-fixed-seed-v1").digest()[:32].hex()
sys.path.insert(0,str(ROOT));from scrabble_engine.game import Game;from scrabble_engine.lexicon import default_lexicon_path,get_cached_lexicon;from scrabble_engine.moves import generate_plays;from scrabble_engine.macondo_move import parse_macondo_play_line;from scripts.m530_fresh_rack_posterior_calibration import move_from_trace
def oracle(game_state,play,lex):
 move=parse_macondo_play_line(game_state.board,play,lex);g=Game.from_dict(game_state.to_dict(),lex);g.apply(move);own=move.score
 if g.over:return {"own_score":own,"best_reply_score":0,"proxy":own,"reply":"GAME_OVER"}
 replies=generate_plays(g.board,g.racks[g.turn],lex);best=replies[0] if replies else None;reply_score=best.score if best else 0;return {"own_score":own,"best_reply_score":reply_score,"proxy":own-reply_score,"reply":best.main_word if best else "PASS"}
def main():
 if OUT.exists():raise FileExistsError(OUT)
 manifest=json.loads((FIX/"fixture_manifest.json").read_text());control_raw=json.loads((EXP/"M-548_independent_posterior_replication.json").read_text());treatment={r["fixture"]:r for r in control_raw["rows"]};truths=json.loads((FIX/"true_leaves.json").read_text());traces=[json.loads(z) for z in (EXP/"M-547_panel.jsonl").read_text().splitlines() if z.strip()];by=defaultdict(list)
 for row in traces:by[int(row["game_index"])].append(row)
 lex=get_cached_lexicon(str(default_lexicon_path()));env=os.environ.copy();env.update({"MACONDO_BOT_SIM_THREADS":"1","MACONDO_DEFAULT_LEXICON":"NWL23","MACONDO_DATA_PATH":str((MAC/"data").resolve()),"MACONDO_ONNXRUNTIME_LIB":str(ORT.resolve()),"MACONDO_BOT_SEED":SEED,"MACONDO_BOT_DECISION_TIMEOUT_SEC":"3.0","MACONDO_BOT_INFERENCE_BUDGET":"10"});env.pop("MACONDO_BOT_MASTER_SEED",None);rows=[];start=time.monotonic()
 for f in manifest:
  stem=f"seed{f['seed']}_game{f['game_index']}";idx=int(f["turn_index"]);records=sorted(by[int(f["game_index"])],key=lambda r:int(r["turn_index"]));g=Game.new(lex,seed=int(f["seed"]))
  for row in records[:idx]:g.apply(move_from_trace(row))
  if g.turn!=int(f["current_player_source_index"]) or len(g.bag)!=int(f["bag_count"]):raise RuntimeError("full state disagrees with frozen fixture metadata")
  treatment_play=next((z.split("PLAY:",1)[1].strip() for z in treatment[stem]["stdout"].splitlines() if z.startswith("PLAY:")),None)
  if not treatment_play:raise RuntimeError("frozen M548 treatment missing PLAY")
  cgp=FIX/(stem+".cgp");gcg=FIX/(stem+".gcg");expected=f"HISTORY_PARITY: PASS events={idx} onturn=0 bag={int(f['bag_count'])+7}";preenv=dict(env,MACONDO_BOT_VALIDATE_ONLY="true")
  pre=subprocess.run([str(HELP),str(cgp),"SIMMING_BOT",str(gcg)],cwd=MAC,env=preenv,capture_output=True,text=True,timeout=TIMEOUT);par=next((z for z in pre.stdout.splitlines() if z.startswith("HISTORY_PARITY:")),None)
  if pre.returncode!=0 or par!=expected:raise RuntimeError(f"control preflight parity failure {stem}: {par}")
  callenv=dict(env,MACONDO_BOT_TRUE_LEAVE=truths[stem]);t=time.monotonic();p=subprocess.run([str(HELP),str(cgp),"SIMMING_BOT",str(gcg)],cwd=MAC,env=callenv,capture_output=True,text=True,timeout=TIMEOUT);wall=time.monotonic()-t
  if p.returncode!=0:raise RuntimeError(f"uniform control helper failed {stem}: {p.stderr[-1000:]}")
  control_play=next((z.split("PLAY:",1)[1].strip() for z in p.stdout.splitlines() if z.startswith("PLAY:")),None)
  if not control_play:raise RuntimeError("control missing PLAY")
  tv=oracle(g,treatment_play,lex);cv=oracle(g,control_play,lex);rows.append({"fixture":stem,"seed":f["seed"],"turn_index":idx,"parity":par,"treatment_play":treatment_play,"control_play":control_play,"same_move":treatment_play==control_play,"treatment_oracle":tv,"control_oracle":cv,"delta_proxy":tv["proxy"]-cv["proxy"],"control_wall_seconds":wall,"control_context_deadline_seconds":3,"treatment_context_deadline_seconds":3,"true_leave_hash":hashlib.sha256(truths[stem].encode()).hexdigest()})
  if time.monotonic()-start>=CAP:break
 result={"experiment_id":"M-552","classification":"opened-state tactical reply-proxy diagnostic","helper_sha256":hashlib.sha256(HELP.read_bytes()).hexdigest(),"fixed_seed":SEED,"rows":rows,"elapsed_seconds":time.monotonic()-start};OUT.write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8");print(json.dumps({"pairs":len(rows),"moves_changed":sum(not r['same_move'] for r in rows),"positive_delta":sum(r['delta_proxy']>0 for r in rows),"mean_delta":sum(r['delta_proxy'] for r in rows)/len(rows) if rows else None,"elapsed":result['elapsed_seconds']},indent=2))
if __name__=="__main__":main()
