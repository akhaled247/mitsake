from __future__ import annotations
import argparse, hashlib, json, os, subprocess, sys, time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
FIXTURES=ROOT/'ai-vault-scrabble/AI_Vault/experiments/M-545_fixtures'
HELPER=ROOT/'.tools/macondo-cgp-bot-v0.13.9.exe'
MACONDO_DIR=ROOT/'.tools/macondo-v0.13.9'
TRACE_ENV='MITSAKE_MACONDO_HELPER_TRACE_JSONL'; CPU_ENV='MITSAKE_MACONDO_HELPER_CPU_LIMIT_SEC'
def sha(path):
 h=hashlib.sha256()
 with path.open('rb') as f:
  for block in iter(lambda:f.read(1<<20),b''): h.update(block)
 return h.hexdigest()
def digest(value): return hashlib.sha256((value or '').encode()).hexdigest()
def write_row(path,row):
 if path.exists(): raise SystemExit(f'refusing to overwrite {path}')
 path.write_text(json.dumps(row,indent=2)+'\n',encoding='utf-8')
def main():
 ap=argparse.ArgumentParser(); ap.add_argument('--execute',action='store_true',required=True); ap.add_argument('--out',type=Path,required=True); ap.add_argument('--freeze',type=Path,required=True); a=ap.parse_args()
 if a.out.exists(): raise SystemExit(f'refusing to overwrite {a.out}')
 freeze=json.loads(a.freeze.read_text(encoding='utf-8'))
 for rel,expected in freeze['source_hashes'].items():
  if sha(ROOT/rel)!=expected: raise SystemExit(f'frozen hash mismatch: {rel}')
 sys.path.insert(0,str(ROOT/'mitsake'))
 import psutil
 import scrabble_engine.macondo_client as client
 fixtures=[FIXTURES/f'seed{20269703+i}_game{i}.cgp' for i in range(5)]
 original_run=subprocess.run; started=time.perf_counter(); observations=[]; helper_cpu=0.0
 for i,fixture in enumerate(fixtures):
  cgp=fixture.read_text(encoding='utf-8').strip(); os.environ['MACONDO_CGP_BOT_MASTER_SEED']='73'*32; os.environ.pop('MACONDO_BOT_SEED',None); captured={}
  def capture_run(*args,**kwargs):
   result=original_run(*args,**kwargs); captured.update(returncode=result.returncode,stdout_sha256=digest(result.stdout),stderr_sha256=digest(result.stderr)); return result
  client.subprocess.run=capture_run
  try: off=client.macondo_bot_play(cgp,bot_code='SIMMING_BOT',cgp_bot_exe=HELPER,macondo_data_dir=MACONDO_DIR,timeout=20.0)
  finally: client.subprocess.run=original_run
  trace=a.out.parent/f'M-773-call-{i}.jsonl'; pairpath=a.out.parent/f'M-773-pair-{i}.json'
  if trace.exists() or pairpath.exists(): raise SystemExit(f'refusing to overwrite M773 fixture artifacts {i}')
  os.environ[TRACE_ENV]=str(trace); os.environ[CPU_ENV]='180'
  try: on=client.macondo_bot_play(cgp,bot_code='SIMMING_BOT',cgp_bot_exe=HELPER,macondo_data_dir=MACONDO_DIR,timeout=20.0)
  finally: os.environ.pop(TRACE_ENV,None); os.environ.pop(CPU_ENV,None)
  row=json.loads(trace.read_text(encoding='utf-8').splitlines()[0]); cpu=row['kernel_cpu_seconds']+row['user_cpu_seconds']; helper_cpu+=cpu
  if cpu>180.60 or helper_cpu>903.0: raise SystemExit('trace-on helper CPU exceeded frozen bound')
  passed=(off==on and row['stdout_sha256']==captured['stdout_sha256'] and row['stderr_sha256']==captured['stderr_sha256'] and row['returncode']==captured['returncode']==0 and row['cpu_limit_fired'] is False and row['exit_filetime_100ns']>=row['create_filetime_100ns'] and 0<=cpu<=180.60)
  pair={'fixture':fixture.name,'plays_equal':off==on,'stdout_hash_equal':row['stdout_sha256']==captured['stdout_sha256'],'stderr_hash_equal':row['stderr_sha256']==captured['stderr_sha256'],'returncode_equal':row['returncode']==captured['returncode']==0,'cpu_limit_fired':row['cpu_limit_fired'],'cpu_seconds':cpu,'wall_seconds':row['wall_seconds'],'pid':row['pid'],'pass':passed}
  write_row(pairpath,pair); observations.append(pair)
  if not passed: raise SystemExit(f'fixture parity/integrity failed: {fixture.name}')
 # A controlled busy loop must be stopped at the per-process CPU limit.
 cpu_trace=a.out.parent/'M-773-cpu-limit.jsonl'
 if cpu_trace.exists(): raise SystemExit(f'refusing to overwrite {cpu_trace}')
 cmd=[sys.executable,'-c','while True: pass']
 completed=client._run_traced_helper(cmd,cwd=ROOT,env=os.environ.copy(),timeout=10.0,trace_path=str(cpu_trace),cpu_limit_seconds=.25)
 cpu_row=json.loads(cpu_trace.read_text(encoding='utf-8').splitlines()[0]); busy=cpu_row['kernel_cpu_seconds']+cpu_row['user_cpu_seconds']
 watchdog=cpu_row['cpu_limit_fired'] is True and completed.returncode!=0 and .20<=busy<=.60 and not psutil.pid_exists(cpu_row['pid'])
 if not watchdog: raise SystemExit('CPU watchdog busy-loop control failed')
 # Compare both paths' ordinary timeout behavior with a high, nonbinding CPU limit.
 sleepcmd=[sys.executable,'-c','import time; time.sleep(5)']; timeout_rows=[]
 for traced in (False,True):
  trace=a.out.parent/f'M-773-timeout-{int(traced)}.jsonl'
  if trace.exists(): raise SystemExit(f'refusing to overwrite {trace}')
  try:
   if traced: client._run_traced_helper(sleepcmd,cwd=ROOT,env=os.environ.copy(),timeout=.2,trace_path=str(trace),cpu_limit_seconds=180.0)
   else: original_run(sleepcmd,cwd=ROOT,capture_output=True,text=True,timeout=.2)
  except subprocess.TimeoutExpired as exc: timeout_rows.append({'traced':traced,'exception':type(exc).__name__,'cmd':exc.cmd,'timeout':exc.timeout})
  else: timeout_rows.append({'traced':traced,'exception':None})
 timeout_trace=json.loads((a.out.parent/'M-773-timeout-1.jsonl').read_text(encoding='utf-8').splitlines()[0])
 timeoutpass=len(timeout_rows)==2 and all(x['exception']=='TimeoutExpired' and x['timeout']==.2 for x in timeout_rows) and timeout_rows[0]['cmd']==timeout_rows[1]['cmd'] and timeout_trace['timed_out']
 if not timeoutpass: raise SystemExit('timeout control failed')
 data={'experiment_id':'M-773','status':'PASS' if len(observations)==5 and watchdog and timeoutpass else 'FAIL','fixtures':observations,'fixture_pass_count':sum(x['pass'] for x in observations),'trace_on_cpu_seconds':helper_cpu,'busy_loop_watchdog_pass':watchdog,'busy_loop_cpu_seconds':busy,'timeout_pass':timeoutpass,'elapsed_seconds':time.perf_counter()-started,'source_freeze':str(a.freeze)}
 write_row(a.out,data); print(json.dumps({k:data[k] for k in ('experiment_id','status','fixture_pass_count','trace_on_cpu_seconds','busy_loop_watchdog_pass','busy_loop_cpu_seconds','timeout_pass','elapsed_seconds')},indent=2)); return 0 if data['status']=='PASS' else 2
if __name__=='__main__': raise SystemExit(main())
