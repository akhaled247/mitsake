"""Fault-contained two-game M776 seat-swap confirmation cluster runner."""
from __future__ import annotations
import argparse,hashlib,json,os,subprocess,time
from pathlib import Path
import psutil
ROOT=Path(__file__).resolve().parents[1];REPO=ROOT.parent
EXPERIMENTS=REPO/'ai-vault-scrabble'/'AI_Vault'/'experiments'
MACONDO_ROOT=REPO/'.tools'/'macondo-v0.13.9';MACONDO_EXE=MACONDO_ROOT/'macondo.exe'
CGP_HELPER=REPO/'.tools'/'macondo-cgp-bot-v0.13.9.exe'
SEEDS=tuple(range(20297304,20297336));NATIVE_BINARY=ROOT/'.venv'/'Lib'/'site-packages'/'scrabble_native'/'scrabble_native.cp313-win_amd64.pyd'
MASTER_SEED='db4631ec4107cabeb55b5869592f9445dc65858ef3184f1b77919cd86a8eebfe'
def sha256(path):
 h=hashlib.sha256()
 with path.open('rb') as f:
  for b in iter(lambda:f.read(1<<20),b''):h.update(b)
 return h.hexdigest()
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--seed',required=True,type=int);ap.add_argument('--artifact-dir',type=Path,default=EXPERIMENTS/'M-776_data');a=ap.parse_args()
 if a.seed not in SEEDS:ap.error('seed outside frozen M776 reservation')
 if not MACONDO_EXE.is_file() or not CGP_HELPER.is_file():ap.error('pinned Macondo v0.13.9 executable/helper missing')
 folder=a.artifact_dir.resolve()/str(a.seed);folder.mkdir(parents=True,exist_ok=False)
 panel_path=folder/'panel.json';turns_path=folder/'turns.jsonl';trace_path=folder/'direct_helper_processes.jsonl';stdout_path=folder/'stdout.log';stderr_path=folder/'stderr.log'
 cmd=[str(ROOT/'.venv'/'Scripts'/'python.exe'),str(ROOT/'scripts'/'ex043_macondo_panel.py'),'--base-seed',str(a.seed),'--games','2','--seat-swap-pairs','--preserve-agent-racks','--macondo-dir',str(MACONDO_ROOT),'--macondo-opponent','macondo-simming','--experiment-id','M-776','--search-trials','8','--search-candidates','12','--search-rollout-depth','2','--search-rollout-depth-ms-cap','6000','--search-candidate-pool','equity_score_union','--search-parallel-rollouts','--json-out',str(panel_path),'--turn-jsonl-out',str(turns_path)]
 env=os.environ.copy();env.update({'SCRABBLE_ENGINE':'rust','MITSAKE_SEARCH_PARALLEL_WORKERS':'16','MITSAKE_SEARCH_PAIRED_PERSISTENT_WORKERS':'0','MACONDO_CGP_BOT_EXE':str(CGP_HELPER),'MACONDO_CGP_BOT_TIMEOUT_SIM':'600','MACONDO_BOT_SIM_THREADS':'16','MACONDO_BOT_MASTER_SEED':MASTER_SEED,'EX043_OPPONENT_VERSION':'Macondo-v0.13.9-SIMMING_BOT-M776-direct-telemetry','MITSAKE_MACONDO_HELPER_TRACE_JSONL':str(trace_path)})
 env.pop('MITSAKE_SEARCH_TRACE_ROOT_WORK_NS',None)
 for k in ('MACONDO_BOT_SEED','MACONDO_BOT_DECISION_TIMEOUT_SEC','MITSAKE_MACONDO_HELPER_CPU_LIMIT_SEC') : env.pop(k,None)
 started=time.perf_counter();cpu_by_pid={};observed_helper_pids=set()
 def sample(proc):
  try:
   t=proc.cpu_times();cpu_by_pid[proc.pid]=max(cpu_by_pid.get(proc.pid,0),t.user+t.system)
  except psutil.Error:pass
 with stdout_path.open('w',encoding='utf-8') as out,stderr_path.open('w',encoding='utf-8') as err:
  process=subprocess.Popen(cmd,cwd=ROOT,env=env,stdout=out,stderr=err);parent=psutil.Process(process.pid);timed_out=False
  while process.poll() is None:
   try:
    sample(parent)
    for child in parent.children(recursive=True):
     try:
      if 'macondo-cgp-bot-v0.13.9' in child.name().lower():observed_helper_pids.add(child.pid)
      else:sample(child)
     except psutil.Error:pass
   except psutil.Error:pass
   if time.perf_counter()-started>=1800:
    timed_out=True
    try:
     for child in parent.children(recursive=True):child.kill()
    except psutil.Error:pass
    process.kill();break
   time.sleep(.01)
  process.wait();sample(parent)
  try:
   for child in parent.children(recursive=True):
    if 'macondo-cgp-bot-v0.13.9' in child.name().lower():observed_helper_pids.add(child.pid)
    else:sample(child)
  except psutil.Error:pass
 elapsed=time.perf_counter()-started
 turn_rows=[json.loads(x) for x in turns_path.read_text(encoding='utf-8').splitlines() if x] if turns_path.exists() else []
 expected=sum(r.get('agent_id')=='macondo-simming' for r in turn_rows)
 trace_rows=[];trace_error=None
 if trace_path.exists():
  try:trace_rows=[json.loads(x) for x in trace_path.read_text(encoding='utf-8').splitlines() if x]
  except Exception as e:trace_error=repr(e)
 identities=[(r.get('pid'),r.get('create_filetime_100ns')) for r in trace_rows]
 unique_ids=len(set(identities))==len(identities) and all(pid and created for pid,created in identities)
 row_valid=all(r.get('returncode')==0 and not r.get('timed_out') and not r.get('cpu_limit_fired') and r.get('exit_filetime_100ns',0)>=r.get('create_filetime_100ns',1) and r.get('kernel_cpu_seconds',-1)>=0 and r.get('user_cpu_seconds',-1)>=0 for r in trace_rows)
 helper_count=len(trace_rows);helper_pids={r.get('pid') for r in trace_rows if r.get('pid')};helper_cpu=sum(r.get('kernel_cpu_seconds',0)+r.get('user_cpu_seconds',0) for r in trace_rows)
 coverage=(expected>0 and helper_count==expected and unique_ids and row_valid)
 collector_pids=set(cpu_by_pid)-helper_pids-observed_helper_pids;collector_cpu=sum(cpu_by_pid[p] for p in collector_pids)
 panel=json.loads(panel_path.read_text(encoding='utf-8')) if panel_path.exists() else None
 game_rows=(panel or {}).get('games_detail',[]);decision_wall=[]
 for g in game_rows:decision_wall.extend(g.get('full_decision_wall_ms_by_decision',[]))
 record={'experiment_id':'M-776','seed_cluster':a.seed,'status':'TIMED_OUT' if timed_out else 'COMPLETE' if process.returncode==0 and panel else 'FAILED','exit_code':process.returncode,'cluster_wall_seconds':elapsed,'collector_process_cpu_seconds':collector_cpu,'collector_process_count_observed':len(collector_pids),'collector_cpu_measurement_valid':len(collector_pids)>=2 and collector_cpu>0,'macondo_helper_process_cpu_seconds':helper_cpu,'macondo_helper_process_count_observed':len(set(identities)),'macondo_helper_trace_rows':helper_count,'macondo_helper_calls_expected_from_trace':expected,'macondo_helper_cpu_coverage_complete':coverage,'macondo_helper_cpu_measurement_valid':coverage and helper_cpu>0,'macondo_helper_trace_error':trace_error,'macondo_helper_trace_sha256':sha256(trace_path) if trace_path.exists() else None,'turn_trace_rows':len(turn_rows),'per_game_wall_seconds':[g.get('wall_seconds') for g in game_rows],'mitsake_decision_wall_ms':decision_wall,'panel_path':str(panel_path) if panel else None,'turns_path':str(turns_path) if turns_path.exists() else None,'helper_trace_path':str(trace_path) if trace_path.exists() else None,'logs':{'stdout_sha256':sha256(stdout_path),'stderr_sha256':sha256(stderr_path)},'frozen_runtime':{'logical_cpus':psutil.cpu_count(logical=True),'mitsake_workers_requested':16,'mitsake_depth2_allocator':'uniform','mitsake_persistent_workers_enabled':False,'mitsake_root_work_trace_enabled':False,'macondo_workers_expected':16,'macondo_sim_threads':16,'macondo_master_seed_sha256':hashlib.sha256(MASTER_SEED.encode()).hexdigest(),'macondo_helper_sha256':sha256(CGP_HELPER),'macondo_exe_sha256':sha256(MACONDO_EXE),'macondo_kwg_sha256':sha256(MACONDO_ROOT/'data'/'lexica'/'gaddag'/'NWL23.kwg'),'macondo_klv2_sha256':sha256(MACONDO_ROOT/'data'/'lexica'/'gaddag'/'NWL23.klv2'),'mitsake_search_source_sha256':sha256(ROOT/'scrabble_native'/'src'/'search.rs'),'mitsake_agents_source_sha256':sha256(ROOT/'scrabble_engine'/'agents.py'),'mitsake_native_binary_sha256':sha256(NATIVE_BINARY)}}
 (folder/'process_record.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf-8')
 print(json.dumps({'seed':a.seed,'status':record['status'],'cluster_wall_seconds':elapsed,'turn_rows':len(turn_rows),'helper_calls':expected,'direct_helper_rows':helper_count,'helper_integrity':coverage},indent=2))
 return 0 if record['status']=='COMPLETE' and coverage and record['collector_cpu_measurement_valid'] else 1
if __name__=='__main__':raise SystemExit(main())
