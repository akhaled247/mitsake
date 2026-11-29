from __future__ import annotations
import argparse, hashlib, json, os, subprocess, sys, time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
HELPER=ROOT/'.tools/macondo-cgp-bot-v0.13.9.exe'; DATA=ROOT/'.tools/macondo-v0.13.9'
TRACE='MITSAKE_MACONDO_HELPER_TRACE_JSONL'; CPU='MITSAKE_MACONDO_HELPER_CPU_LIMIT_SEC'
def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()
def env_digest(env):
 clean={k:v for k,v in env.items() if k!='CGP_FILE'}
 return hashlib.sha256(json.dumps(clean,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def digest(text): return hashlib.sha256((text or '').encode()).hexdigest()
def write_new(path,value):
 if path.exists(): raise SystemExit(f'refusing to overwrite {path}')
 path.write_text(json.dumps(value,indent=2)+'\n',encoding='utf-8')
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--execute',action='store_true',required=True);ap.add_argument('--freeze',type=Path,required=True);ap.add_argument('--out',type=Path,required=True);a=ap.parse_args()
 if a.out.exists():raise SystemExit(f'refusing to overwrite {a.out}')
 frozen=json.loads(a.freeze.read_text(encoding='utf-8'))
 for rel,h in frozen['source_hashes'].items():
  if sha(ROOT/rel)!=h:raise SystemExit(f'frozen hash mismatch: {rel}')
 sys.path.insert(0,str(ROOT/'mitsake'));import psutil;import scrabble_engine.macondo_client as client
 original_run=subprocess.run;original_trace=client._run_traced_helper
 os.environ['MACONDO_BOT_MASTER_SEED']='74'*32;os.environ['MACONDO_BOT_SIM_THREADS']='1';os.environ.pop('MACONDO_BOT_SEED',None)
 fixtures=[('15/'*0+'15/15/15/15/15/15/15/15/15/15/15/15/15/15/15 HAAELRN/ 0/0 0 lex NWL23; ld english;','rack_HAAELRN'),('15/15/15/15/15/15/15/15/15/15/15/15/15/15/15 AEIRST?/ 0/0 0 lex NWL23; ld english;','rack_AEIRST_blank')]
 started=time.perf_counter();results=[];total_cpu=0.0
 for index,(cgp,label) in enumerate(fixtures):
  controls=[]
  effective=[]
  for rep in range(2):
   capture={}
   def run_capture(*args,**kwargs):
    env=kwargs.get('env',{});effective.append(env_digest(env));r=original_run(*args,**kwargs)
    capture.update(returncode=r.returncode,stdout=r.stdout,stderr=r.stderr,stdout_sha256=digest(r.stdout),stderr_sha256=digest(r.stderr));return r
   client.subprocess.run=run_capture
   try:plays=client.macondo_bot_play(cgp,bot_code='SIMMING_BOT',cgp_bot_exe=HELPER,macondo_data_dir=DATA,timeout=35)
   finally:client.subprocess.run=original_run
   controls.append({'plays':plays,'returncode':capture['returncode'],'stdout':capture['stdout'],'stderr':capture['stderr'],'stdout_sha256':capture['stdout_sha256'],'stderr_sha256':capture['stderr_sha256']})
  tracepath=a.out.parent/f'M-774-{label}.jsonl';pairpath=a.out.parent/f'M-774-{label}.json'
  if tracepath.exists() or pairpath.exists():raise SystemExit(f'refusing to overwrite {label} artifacts')
  captured={}
  def trace_capture(command,**kwargs):
   captured.update(command=command,cwd=str(kwargs['cwd']),env_digest=env_digest(kwargs['env']),cpu_limit_seconds=kwargs.get('cpu_limit_seconds'))
   return original_trace(command,**kwargs)
  client._run_traced_helper=trace_capture
  os.environ[TRACE]=str(tracepath);os.environ[CPU]='30'
  try:treated=client.macondo_bot_play(cgp,bot_code='SIMMING_BOT',cgp_bot_exe=HELPER,macondo_data_dir=DATA,timeout=35)
  finally:client._run_traced_helper=original_trace;os.environ.pop(TRACE,None);os.environ.pop(CPU,None)
  row=json.loads(tracepath.read_text(encoding='utf-8').splitlines()[0]);cpu=row['kernel_cpu_seconds']+row['user_cpu_seconds'];total_cpu+=cpu
  same_control=controls[0]==controls[1]
  trace_output={'plays':treated,'returncode':row['returncode'],'stdout_sha256':row['stdout_sha256'],'stderr_sha256':row['stderr_sha256']}
  same_trace=(trace_output=={k:controls[0][k] for k in ('plays','returncode','stdout_sha256','stderr_sha256')})
  env_match=all(x==captured['env_digest'] for x in effective) and captured['cpu_limit_seconds']==30
  passed=same_control and same_trace and env_match and row['cpu_limit_fired'] is False and 0<=cpu<=30.6 and row['exit_filetime_100ns']>=row['create_filetime_100ns']
  pair={'fixture':label,'trace_off_repeatable':same_control,'trace_matches_control':same_trace,'helper_environment_matches':env_match,'direct_trace_valid':row['exit_filetime_100ns']>=row['create_filetime_100ns'],'cpu_limit_fired':row['cpu_limit_fired'],'cpu_seconds':cpu,'controls':controls,'trace_output':trace_output,'helper_command':captured['command'],'helper_cwd':captured['cwd'],'helper_env_digest':captured['env_digest'],'pass':passed}
  write_new(pairpath,pair);results.append(pair)
  if not passed:raise SystemExit(f'single-thread parity failed at {label}')
  if total_cpu>60.0 or time.perf_counter()-started>240.0:raise SystemExit('frozen aggregate resource bound exceeded')
  if total_cpu>60.0:raise SystemExit('aggregate trace CPU exceeded 60 seconds')
 # Verify the active CPU watchdog on an independent busy-loop process.
 cpupath=a.out.parent/'M-774-cpu-watchdog.jsonl'
 if cpupath.exists():raise SystemExit(f'refusing to overwrite {cpupath}')
 cmd=[sys.executable,'-c','while True: pass']
 done=client._run_traced_helper(cmd,cwd=ROOT,env=os.environ.copy(),timeout=10,trace_path=str(cpupath),cpu_limit_seconds=.25)
 crow=json.loads(cpupath.read_text(encoding='utf-8').splitlines()[0]);bcpu=crow['kernel_cpu_seconds']+crow['user_cpu_seconds']
 watchdog=crow['cpu_limit_fired'] and done.returncode!=0 and .20<=bcpu<=.60 and not psutil.pid_exists(crow['pid'])
 if not watchdog:raise SystemExit('CPU watchdog control failed')
 # Normal timeout behavior with traced/untraced invocation.
 timeout_cmd=[sys.executable,'-c','import time; time.sleep(5)'];timeout_results=[]
 for traced in (False,True):
  tp=a.out.parent/f'M-774-timeout-{int(traced)}.jsonl'
  if tp.exists():raise SystemExit(f'refusing to overwrite {tp}')
  try:
   if traced:client._run_traced_helper(timeout_cmd,cwd=ROOT,env=os.environ.copy(),timeout=.2,trace_path=str(tp),cpu_limit_seconds=30)
   else:original_run(timeout_cmd,cwd=ROOT,capture_output=True,text=True,timeout=.2)
  except subprocess.TimeoutExpired as exc:timeout_results.append({'traced':traced,'type':type(exc).__name__,'cmd':exc.cmd,'timeout':exc.timeout})
  else:timeout_results.append({'traced':traced,'type':None})
 trow=json.loads((a.out.parent/'M-774-timeout-1.jsonl').read_text(encoding='utf-8').splitlines()[0])
 timeoutpass=len(timeout_results)==2 and all(x['type']=='TimeoutExpired' and x['timeout']==.2 for x in timeout_results) and timeout_results[0]['cmd']==timeout_results[1]['cmd'] and trow['timed_out']
 if not timeoutpass:raise SystemExit('timeout parity failed')
 data={'experiment_id':'M-774','status':'PASS' if len(results)==2 and watchdog and timeoutpass else 'FAIL','fixture_results':results,'fixtures_passed':sum(x['pass'] for x in results),'trace_cpu_seconds':total_cpu,'watchdog_control_pass':watchdog,'watchdog_cpu_seconds':bcpu,'timeout_control_pass':timeoutpass,'elapsed_seconds':time.perf_counter()-started,'source_freeze':str(a.freeze)}
 write_new(a.out,data);print(json.dumps({k:data[k] for k in ('experiment_id','status','fixtures_passed','trace_cpu_seconds','watchdog_control_pass','watchdog_cpu_seconds','timeout_control_pass','elapsed_seconds')},indent=2));return 0 if data['status']=='PASS' else 2
if __name__=='__main__':raise SystemExit(main())
