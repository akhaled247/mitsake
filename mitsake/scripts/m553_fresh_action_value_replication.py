"""Fresh-state M553 action-value replication with exact-rack post-choice oracle."""
from __future__ import annotations
import hashlib,json,os,subprocess,time,sys
from collections import defaultdict
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; REPO=ROOT.parent; EXP=REPO/"ai-vault-scrabble"/"AI_Vault"/"experiments"; FIX=EXP/"M-553_fixtures_retry1"
OUT=EXP/"M-553_fresh_action_value_replication.json"; HELP=REPO/".tools"/"macondo-cgp-bot-v0.13.9-context-bound.exe"; MAC=REPO/".tools"/"macondo-v0.13.9"; ORT=REPO/".tools"/"onnxruntime-v1.29.1"/"onnxruntime-win-x64-1.29.1"/"lib"/"onnxruntime.dll"; TIMEOUT=20.0; CAP=300.0; SEED=hashlib.sha256(b"M532-inference-leaf-budget-fixed-seed-v1").digest()[:32].hex()
sys.path.insert(0,str(ROOT)); from scrabble_engine.game import Game; from scrabble_engine.lexicon import default_lexicon_path,get_cached_lexicon; from scrabble_engine.moves import generate_plays; from scrabble_engine.macondo_move import parse_macondo_play_line; from scripts.m530_fresh_rack_posterior_calibration import move_from_trace
def oracle(state,play,lex):
 move=parse_macondo_play_line(state.board,play,lex); g=Game.from_dict(state.to_dict(),lex); g.apply(move); own=move.score
 if g.over: return {"own_score":own,"best_reply_score":0,"proxy":own,"reply":"GAME_OVER"}
 replies=generate_plays(g.board,g.racks[g.turn],lex); best=replies[0] if replies else None; reply=best.score if best else 0
 return {"own_score":own,"best_reply_score":reply,"proxy":own-reply,"reply":best.main_word if best else "PASS"}
def call(bot,env,cgp,gcg,timeout):
 p=subprocess.run([str(HELP),str(cgp),bot,str(gcg)],cwd=MAC,env=env,capture_output=True,text=True,timeout=timeout)
 if p.returncode: raise RuntimeError(f"{bot} helper rc={p.returncode}: {p.stderr[-500:]}")
 play=next((z.split("PLAY:",1)[1].strip() for z in p.stdout.splitlines() if z.startswith("PLAY:")),None)
 if not play: raise RuntimeError(f"{bot} missing PLAY")
 return play,p.stdout

def main():
 if OUT.exists(): raise FileExistsError(OUT)
 manifest=json.loads((FIX/"fixture_manifest.json").read_text()); truths=json.loads((FIX/"true_leaves.json").read_text()); traces=[json.loads(z) for z in (EXP/"M-553_panel.jsonl").read_text().splitlines() if z.strip()]; by=defaultdict(list)
 for r in traces: by[int(r["game_index"])].append(r)
 lex=get_cached_lexicon(str(default_lexicon_path())); env=os.environ.copy(); env.update({"MACONDO_BOT_SIM_THREADS":"1","MACONDO_DEFAULT_LEXICON":"NWL23","MACONDO_DATA_PATH":str((MAC/"data").resolve()),"MACONDO_ONNXRUNTIME_LIB":str(ORT.resolve()),"MACONDO_BOT_SEED":SEED,"MACONDO_BOT_INFERENCE_BUDGET":"10"}); env.pop("MACONDO_BOT_MASTER_SEED",None)
 rows=[]; start=time.monotonic(); status="COMPLETE"
 for f in manifest:
  stem=f"seed{f['seed']}_game{f['game_index']}"; idx=int(f["turn_index"]); records=sorted(by[int(f["game_index"])],key=lambda r:int(r["turn_index"])); g=Game.new(lex,seed=int(f["seed"]))
  for r in records[:idx]: g.apply(move_from_trace(r))
  if g.turn!=int(f["current_player_source_index"]) or len(g.bag)!=int(f["bag_count"]): raise RuntimeError(f"state mismatch {stem}")
  cgp=FIX/(stem+".cgp"); gcg=FIX/(stem+".gcg"); expected=f"HISTORY_PARITY: PASS events={idx} onturn=0 bag={int(f['bag_count'])+7}"; result={"fixture":stem,"seed":f["seed"],"turn_index":idx,"parity_expected":expected}
  try:
   arms=[]
   for bot in ("SIMMING_INFER_BOT","SIMMING_BOT"):
    preenv=dict(env,MACONDO_BOT_VALIDATE_ONLY="true",MACONDO_BOT_DECISION_TIMEOUT_SEC="3.0")
    pre=subprocess.run([str(HELP),str(cgp),bot,str(gcg)],cwd=MAC,env=preenv,capture_output=True,text=True,timeout=TIMEOUT); parity=next((z for z in pre.stdout.splitlines() if z.startswith("HISTORY_PARITY:")),None)
    result[bot+"_parity"]=parity
    if pre.returncode!=0 or parity!=expected: raise RuntimeError(f"parity mismatch {bot}: {parity}")
    callenv=dict(env,MACONDO_BOT_DECISION_TIMEOUT_SEC="3.0",MACONDO_BOT_TRUE_LEAVE=truths[stem]); t=time.monotonic(); play,stdout=call(bot,callenv,cgp,gcg,TIMEOUT); wall=time.monotonic()-t
    arms.append((bot,play,stdout,wall))
   treatment,control=arms; tv=oracle(g,treatment[1],lex); cv=oracle(g,control[1],lex)
   result.update({"treatment_play":treatment[1],"control_play":control[1],"same_move":treatment[1]==control[1],"treatment_oracle":tv,"control_oracle":cv,"delta_proxy":tv["proxy"]-cv["proxy"],"delta_own_score":tv["own_score"]-cv["own_score"],"delta_reply_score":tv["best_reply_score"]-cv["best_reply_score"],"treatment_wall_seconds":treatment[3],"control_wall_seconds":control[3],"treatment_stdout":treatment[2],"control_stdout":control[2],"true_leave_hash":hashlib.sha256(truths[stem].encode()).hexdigest()})
  except Exception as e:
   result["error"]=repr(e); rows.append(result); status="PARTIAL_FAILURE"; break
  rows.append(result)
  if time.monotonic()-start>=CAP: status="CAP_EXPIRED"; break
 result={"experiment_id":"M-553","status":status,"classification":"fresh-history one-reply tactical proxy replication","helper_sha256":hashlib.sha256(HELP.read_bytes()).hexdigest(),"fixed_seed":SEED,"budget":10,"decision_timeout_seconds":3,"paired_states":len(manifest),"rows":rows,"elapsed_seconds":time.monotonic()-start}
 OUT.write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8"); print(json.dumps({"status":status,"pairs":len(rows),"parity_pairs":sum("delta_proxy" in r for r in rows),"treatment_better":sum(r.get("delta_proxy",0)>0 for r in rows),"mean_delta":sum(r.get("delta_proxy",0) for r in rows)/max(1,sum("delta_proxy" in r for r in rows)),"elapsed":result["elapsed_seconds"]},indent=2))
if __name__=="__main__": main()
