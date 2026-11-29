from __future__ import annotations
import argparse,hashlib,json,os,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];REPO=ROOT;EXP=REPO/'ai-vault-scrabble'/'AI_Vault'/'experiments'
HELPER=REPO/'.tools'/'macondo-cgp-bot-v0.13.9.exe';DATA=REPO/'.tools'/'macondo-v0.13.9'
MASTER='db4631ec4107cabeb55b5869592f9445dc65858ef3184f1b77919cd86a8eebfe'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--execute',action='store_true',required=True);ap.add_argument('--freeze',type=Path,required=True);ap.add_argument('--out',type=Path,required=True);a=ap.parse_args()
 if a.out.exists():raise SystemExit(f'refusing to overwrite {a.out}')
 frozen=json.loads(a.freeze.read_text(encoding='utf-8'))
 for rel,h in frozen['source_hashes'].items():
  if sha(REPO/rel)!=h:raise SystemExit(f'frozen hash mismatch: {rel}')
 sys.path.insert(0,str(ROOT/'mitsake'));from scrabble_engine.macondo_client import macondo_bot_play
 trace=a.out.parent/'M-776_seedless_preflight.jsonl'
 if trace.exists():raise SystemExit(f'refusing to overwrite {trace}')
 os.environ['MACONDO_CGP_BOT_MASTER_SEED']=MASTER;os.environ['MACONDO_BOT_SIM_THREADS']='16';os.environ['MITSAKE_MACONDO_HELPER_TRACE_JSONL']=str(trace);os.environ.pop('MACONDO_BOT_DECISION_TIMEOUT_SEC',None)
 cgp='15/15/15/15/15/15/15/15/15/15/15/15/15/15/15 HAAELRN/ 0/0 0 lex NWL23; ld english;'
 started=time.perf_counter();plays=macondo_bot_play(cgp,bot_code='SIMMING_BOT',cgp_bot_exe=HELPER,macondo_data_dir=DATA,timeout=60.0);elapsed=time.perf_counter()-started
 os.environ.pop('MITSAKE_MACONDO_HELPER_TRACE_JSONL',None);row=json.loads(trace.read_text(encoding='utf-8').splitlines()[0]);cpu=row['kernel_cpu_seconds']+row['user_cpu_seconds']
 valid=row['returncode']==0 and not row['timed_out'] and not row['cpu_limit_fired'] and row['pid']>0 and row['exit_filetime_100ns']>=row['create_filetime_100ns'] and cpu>=0 and len(plays)==1
 result={'experiment_id':'M-776','preflight':'PASS' if valid else 'FAIL','official_seed_calls':0,'helper_trace_rows':1,'direct_cpu_seconds':cpu,'direct_wall_seconds':row['wall_seconds'],'call_elapsed_seconds':elapsed,'response_sha256':hashlib.sha256(json.dumps(plays,separators=(',',':')).encode()).hexdigest(),'move_text_recorded':False,'integrity_valid':valid,'source_freeze':str(a.freeze)}
 a.out.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8');print(json.dumps(result,indent=2));return 0 if valid else 2
if __name__=='__main__':raise SystemExit(main())
