from __future__ import annotations
import argparse,hashlib,json,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--execute',action='store_true',required=True);ap.add_argument('--freeze',type=Path,required=True);ap.add_argument('--out',type=Path,required=True);a=ap.parse_args()
 if a.out.exists():raise SystemExit(f'refusing to overwrite {a.out}')
 frozen=json.loads(a.freeze.read_text(encoding='utf-8'))
 for rel,h in frozen['source_hashes'].items():
  if sha(ROOT/rel)!=h:raise SystemExit(f'frozen hash mismatch: {rel}')
 sys.path.insert(0,str(ROOT/'mitsake'));import psutil;import scrabble_engine.macondo_client as client
 started=time.perf_counter();trace=a.out.parent/'M-775-spinner.jsonl'
 if trace.exists():raise SystemExit(f'refusing to overwrite {trace}')
 spinner=ROOT/'ai-vault-scrabble/AI_Vault/experiments/M-775_cpu_watchdog.exe'
 completed=client._run_traced_helper([str(spinner)],cwd=ROOT,env={},timeout=3,trace_path=str(trace),cpu_limit_seconds=.25)
 row=json.loads(trace.read_text(encoding='utf-8').splitlines()[0]);cpu=row['kernel_cpu_seconds']+row['user_cpu_seconds']
 watchdog=row['cpu_limit_fired'] is True and completed.returncode!=0 and .20<=cpu<=.60 and not psutil.pid_exists(row['pid']) and row['exit_filetime_100ns']>=row['create_filetime_100ns']
 timeoutcmd=[sys.executable,'-c','import time; time.sleep(5)']; timeout_results=[]
 for traced in (False,True):
  path=a.out.parent/f'M-775-timeout-{int(traced)}.jsonl'
  if path.exists():raise SystemExit(f'refusing to overwrite {path}')
  try:
   if traced:client._run_traced_helper(timeoutcmd,cwd=ROOT,env={},timeout=.2,trace_path=str(path),cpu_limit_seconds=30)
   else:subprocess.run(timeoutcmd,cwd=ROOT,capture_output=True,text=True,timeout=.2)
  except subprocess.TimeoutExpired as e:timeout_results.append({'traced':traced,'type':type(e).__name__,'cmd':e.cmd,'timeout':e.timeout})
  else:timeout_results.append({'traced':traced,'type':None})
 trow=json.loads((a.out.parent/'M-775-timeout-1.jsonl').read_text(encoding='utf-8').splitlines()[0])
 timeoutpass=len(timeout_results)==2 and all(x['type']=='TimeoutExpired' and x['timeout']==.2 for x in timeout_results) and timeout_results[0]['cmd']==timeout_results[1]['cmd'] and trow['timed_out'] and not trow['cpu_limit_fired']
 data={'experiment_id':'M-775','status':'PASS' if watchdog and timeoutpass and time.perf_counter()-started<30 else 'FAIL','watchdog_pass':watchdog,'spinner_cpu_seconds':cpu,'spinner_pid':row['pid'],'spinner_returncode':completed.returncode,'watchdog_fired':row['cpu_limit_fired'],'spinner_pid_alive':psutil.pid_exists(row['pid']),'timeout_pass':timeoutpass,'timeout_results':timeout_results,'elapsed_seconds':time.perf_counter()-started,'source_freeze':str(a.freeze)}
 if a.out.exists():raise SystemExit(f'refusing to overwrite {a.out}')
 a.out.write_text(json.dumps(data,indent=2)+'\n',encoding='utf-8');print(json.dumps(data,indent=2));return 0 if data['status']=='PASS' else 2
if __name__=='__main__':raise SystemExit(main())
