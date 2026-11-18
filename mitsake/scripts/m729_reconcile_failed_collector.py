"""One-shot forensic reconciliation for an M729 collector crash; never relaunches panels."""
from __future__ import annotations
import hashlib,json,os,tempfile,time,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
if str(ROOT/'mitsake') not in sys.path: sys.path.insert(0,str(ROOT/'mitsake'))
from scrabble_engine.research_supervisor import pid_is_alive,reconcile_stale_worker
EXP=ROOT/'ai-vault-scrabble'/'AI_Vault'/'experiments'
MANIFEST=EXP/'M-729_collection_manifest.json'
REPORT=EXP/'M-729_interruption_reconciliation.json'

def sha(p:Path)->str:return hashlib.sha256(p.read_bytes()).hexdigest()
def atomic(path:Path,value:dict)->None:
 temp=None
 try:
  with tempfile.NamedTemporaryFile('w',encoding='utf-8',newline='\n',dir=path.parent,prefix=f'.{path.name}.',suffix='.tmp',delete=False) as f:
   temp=Path(f.name);json.dump(value,f,indent=2,sort_keys=True);f.write('\n');f.flush();os.fsync(f.fileno())
  for attempt in range(3):
   try:os.replace(temp,path);return
   except PermissionError:
    if attempt==2:raise
    time.sleep(0.25*(attempt+1))
 finally:
  if temp is not None:temp.unlink(missing_ok=True)

def main()->int:
 if REPORT.exists():raise FileExistsError(REPORT)
 m=json.loads(MANIFEST.read_text(encoding='utf-8'))
 if m.get('experiment')!='M729' or m.get('status')!='INCOMPLETE' or not str(m.get('failure','')).startswith('PermissionError: [WinError 5]'):
  raise RuntimeError('manifest is not the expected failed M729 collection')
 if pid_is_alive(int(m.get('collector_pid',-1))):raise RuntimeError('collector process is still alive; no reconciliation written')
 now=time.monotonic(); finished=[]; interrupted=[]; retired=[]
 for row in m['arms']:
  status=row.get('status')
  if status=='COMPLETE':
   p=Path(row['panel_path'])
   if not p.is_file() or sha(p)!=row.get('panel_sha256'):raise RuntimeError(f"completed panel integrity mismatch: {row['arm']}")
   finished.append(row['profile']+'/'+row['arm'])
  elif status=='RUNNING':
   state_path=Path(row['worker_state_path'])
   if not state_path.is_file():raise RuntimeError('active worker state is absent')
   before=json.loads(state_path.read_text(encoding='utf-8'))
   if pid_is_alive(int(before.get('pid',-1))):raise RuntimeError('panel worker still alive; no reconciliation written')
   worker=reconcile_stale_worker(state_path,stale_after_seconds=0.0,now=now)
   if worker.get('status')!='INTERRUPTED':raise RuntimeError('stale worker did not reconcile to INTERRUPTED')
   row.update(status='INTERRUPTED',worker_status='INTERRUPTED',worker_state_sha256=sha(state_path),
              interruption_reason='collector terminated the panel process tree after manifest heartbeat os.replace failed')
   partial=Path(row['panel_log_path'])
   panel=Path(row['panel_path'])
   interrupted.append({'profile':row['profile'],'arm':row['arm'],'worker_pid':before.get('pid'),
      'panel_json_exists':panel.exists(),'panel_log_bytes':partial.stat().st_size if partial.exists() else None,
      'panel_log_sha256':sha(partial) if partial.exists() else None,'worker_state_sha256':sha(state_path)})
  elif status=='NOT_STARTED':
   row['status']='RETIRED_NOT_STARTED';retired.append(row['profile']+'/'+row['arm'])
  elif status in {'RETIRED_NOT_STARTED','INTERRUPTED'}:continue
  else:raise RuntimeError(f'unexpected arm status {status}')
 if len(finished)!=3 or len(interrupted)!=1 or len(retired)!=4:
  raise RuntimeError(f'unexpected execution boundary: complete={len(finished)} interrupted={len(interrupted)} retired={len(retired)}')
 if interrupted[0]['panel_json_exists']:raise RuntimeError('partial arm unexpectedly has panel JSON; inspect manually')
 m['reconciliation']={
  'status':'RECONCILED_INCOMPLETE_NO_RETRY','reconciled_monotonic':now,
  'collector_process_absent':True,'completed_arms':finished,
  'interrupted_arms':[x['profile']+'/'+x['arm'] for x in interrupted],
  'retired_not_started_arms':retired,
  'seed_disposition':'retire all HASTY 20296818-20296847 and SIMMING 20296848-20296877; no replacement or relaunch',
  'strength_analysis_allowed':False,
 }
 # Keep the original terminal collector failure and manifest status INCOMPLETE.
 atomic(MANIFEST,m)
 report={'experiment':'M729','status':'RECONCILED_INCOMPLETE_NO_RETRY',
  'failure':m['failure'],'failure_site':'collector atomic manifest heartbeat os.replace at scripts/m729_collect.py:254',
  'completed_arms':finished,'interrupted_arm':interrupted[0],
  'retired_not_started_arms':retired,'all_hasty_and_simming_seed_blocks_retired':True,
  'no_relaunch_or_replacement':True,'manifest_sha256_after_reconciliation':sha(MANIFEST)}
 atomic(REPORT,report)
 print(json.dumps(report,indent=2))
 return 0
if __name__=='__main__':raise SystemExit(main())
