"""Serial integrity-only M776 collector. Requires explicit --execute."""
from __future__ import annotations
import argparse,json,subprocess,sys,time
from pathlib import Path
import psutil
ROOT=Path(__file__).resolve().parents[1];REPO=ROOT.parent;EXP=REPO/'ai-vault-scrabble'/'AI_Vault'/'experiments'
SEEDS=tuple(range(20297304,20297336));DATA=EXP/'M-776_data';PROGRESS=EXP/'M-776_collection_progress.jsonl';RUNNER=ROOT/'scripts'/'m776_run_cluster.py';FREEZE=EXP/'M-776_source_freeze.json';TOTAL_WALL_LIMIT=5*60*60

def append(row):
 with PROGRESS.open('a',encoding='utf-8') as f:f.write(json.dumps(row,sort_keys=True)+'\n')
def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--execute',action='store_true',required=True);a=ap.parse_args()
 if PROGRESS.exists() or DATA.exists():raise SystemExit('refusing to overwrite M776 collection artifacts')
 freeze=json.loads(FREEZE.read_text(encoding='utf-8'))
 import hashlib
 for rel,expected in freeze['source_hashes'].items():
  h=hashlib.sha256((REPO/rel).read_bytes()).hexdigest()
  if h!=expected:raise SystemExit(f'frozen hash mismatch: {rel}')
 reservation=json.loads((EXP/'M-776_seed_reservation.json').read_text(encoding='utf-8'))
 if reservation.get('status')!='RESERVED_NOT_INVOKED' or tuple(reservation['cluster_seeds'])!=SEEDS:raise SystemExit('seed reservation mismatch')
 DATA.mkdir(parents=True,exist_ok=False);started=time.perf_counter();append({'experiment_id':'M-776','event':'COLLECTION_STARTED','seed_count':len(SEEDS)})
 valid_count=0;invoked=[]
 for index,seed in enumerate(SEEDS):
  elapsed=time.perf_counter()-started
  if elapsed+1810>TOTAL_WALL_LIMIT:
   append({'experiment_id':'M-776','event':'STOP_TOTAL_WALL_BOUND','elapsed_seconds':elapsed,'uninvoked_seeds':list(SEEDS[index:]),'integrity_only':True});break
  target=DATA/str(seed)
  if target.exists():append({'seed':seed,'status':'TARGET_EXISTS'});raise SystemExit(f'refusing overwrite {target}')
  began=time.perf_counter()
  proc=subprocess.Popen([sys.executable,str(RUNNER),'--seed',str(seed),'--artifact-dir',str(DATA)],cwd=ROOT,text=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
  try:
   stdout,stderr=proc.communicate(timeout=1810)
   exit_code=proc.returncode
  except subprocess.TimeoutExpired:
   try:
    rootproc=psutil.Process(proc.pid)
    for child in rootproc.children(recursive=True):child.kill()
   except psutil.Error:pass
   proc.kill();proc.communicate();exit_code=None
  invoked.append(seed);record_path=target/'process_record.json';record=json.loads(record_path.read_text(encoding='utf-8')) if record_path.exists() else {}
  ok=(exit_code==0 and record.get('status')=='COMPLETE' and record.get('experiment_id')=='M-776' and record.get('macondo_helper_cpu_coverage_complete') is True and record.get('collector_cpu_measurement_valid') is True)
  row={'experiment_id':'M-776','seed':seed,'status':'INTEGRITY_PASS' if ok else 'INTEGRITY_STOP','runner_exit_code':exit_code,'elapsed_seconds':time.perf_counter()-began,'turn_trace_rows':record.get('turn_trace_rows'),'expected_helper_calls':record.get('macondo_helper_calls_expected_from_trace'),'direct_helper_rows':record.get('macondo_helper_trace_rows'),'helper_coverage_complete':record.get('macondo_helper_cpu_coverage_complete'),'collector_cpu_valid':record.get('collector_cpu_measurement_valid'),'integrity_only':True}
  append(row)
  if ok:valid_count+=1
  else:
   append({'experiment_id':'M-776','event':'STOP_FIRST_INTEGRITY_FAILURE','valid_clusters':valid_count,'invoked_seeds':invoked,'uninvoked_seeds':list(SEEDS[index+1:]),'integrity_only':True});break
 else:
  append({'experiment_id':'M-776','event':'ALL_CLUSTERS_COMPLETED','valid_clusters':valid_count,'integrity_only':True})
 print(json.dumps({'experiment_id':'M-776','invoked_clusters':len(invoked),'integrity_valid_clusters':valid_count,'progress_log':str(PROGRESS),'data_dir':str(DATA)},indent=2))
 return 0 if len(invoked)==len(SEEDS) and valid_count==len(SEEDS) else 1
if __name__=='__main__':raise SystemExit(main())
