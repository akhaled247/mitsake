"""One-shot M734 seed-free full-profile feasibility fixture."""
from __future__ import annotations
import hashlib, json, os, subprocess, sys, time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
ENGINE=ROOT/'mitsake'; EXP=ROOT/'ai-vault-scrabble'/'AI_Vault'/'experiments'
PY=ENGINE/'.venv'/'Scripts'/'python.exe'
PANEL=ENGINE/'scripts'/'ex043_macondo_panel.py'
RUNNER=ENGINE/'scripts'/'research_panel_runner.py'
MACONDO=ROOT/'.tools'/'macondo-v0.13.9'
BOT=ROOT/'.tools'/'macondo-cgp-bot-v0.13.9-cgo-1p2.exe'
ONNX=ROOT/'.tools'/'onnxruntime-v1.29.1'/'onnxruntime-win-x64-1.29.1'/'lib'/'onnxruntime.dll'
FREEZE=EXP/'M-734_tier2_freeze.json'; RES=EXP/'M-734_tier2_fixture_reservation.json'
FIX=EXP/'worker-state'/'M-734-tier2'; WALL=3600.; CHILD=420.
ARMS=(('max-score','max_score',10.),('shared-t4','equity_softmax_stream',4.),
      ('hasty-t2','equity_softmax_hasty_stream',10.),('simming-t6','equity_softmax_simming_stream',10.))
PROFILES=('macondo-hasty','macondo-simming')
def sha(p:Path)->str:return hashlib.sha256(p.read_bytes()).hexdigest()
def atomic(path:Path,value:dict)->None:
 path.parent.mkdir(parents=True,exist_ok=True); tmp=path.with_suffix(path.suffix+'.tmp')
 tmp.write_text(json.dumps(value,indent=2,sort_keys=True)+'\n',encoding='utf-8'); os.replace(tmp,path)
def main()->int:
 if Path(sys.executable).resolve()!=PY.resolve(): raise RuntimeError('wrong Python interpreter')
 if not FREEZE.is_file() or not RES.is_file(): raise FileNotFoundError('M734 Tier2 freeze/reservation required')
 fr=json.loads(FREEZE.read_text()); re=json.loads(RES.read_text())
 if fr.get('status')!='FROZEN_PRE_TIER2' or re.get('status')!='RESERVED_UNUSED' or re.get('fixture_seeds')!=[7340001,7340002]: raise RuntimeError('M734 Tier2 freeze or reservation mismatch')
 for entry in fr.get('files',[])+fr.get('binaries',[]):
  p=ROOT/entry['path']
  if not p.is_file() or p.stat().st_size!=entry['bytes'] or sha(p)!=entry['sha256']: raise RuntimeError(f'M734 Tier2 frozen input changed: {entry["path"]}')
 for p in (PY,PANEL,RUNNER,MACONDO/'macondo.exe',BOT,ONNX,MACONDO/'data/lexica/gaddag/NWL23.kwg'):
  if not p.is_file(): raise FileNotFoundError(p)
 if FIX.exists(): raise FileExistsError('M734 Tier2 already invoked; do not retry')
 FIX.mkdir(parents=True,exist_ok=False)
 env=os.environ.copy(); env.update({'EX043_OPPONENT_VERSION':'v0.13.9+NWL23.kwg+cgp-bot',
  'MACONDO_DEFAULT_LEXICON':'NWL23','MACONDO_CGP_BOT_EXE':str(BOT),
  'MACONDO_CGP_BOT_TIMEOUT':'180','MACONDO_CGP_BOT_TIMEOUT_SIM':'600',
  'MACONDO_BOT_SIM_THREADS':'1','MACONDO_BOT_MASTER_SEED':hashlib.sha256(b'M734-tier2-fixed-helper-seed').hexdigest(),
  'MACONDO_ONNXRUNTIME_LIB':str(ONNX),'PYTHONUNBUFFERED':'1'})
 common=['--games','2','--search-trials','8','--search-candidates','12','--search-rollout-depth','2',
  '--search-rollout-depth-ms-cap','6000','--search-candidate-pool','equity_score_union',
  '--search-rollout-utility','legacy','--search-warmup-native']
 started=time.monotonic(); rows=[]; status='COMPLETE'; failure=None
 atomic(FIX/'manifest.json',{'experiment':'M734','stage':'tier2','status':'RUNNING','started_monotonic':started,
  'child_timeout_seconds':CHILD,'aggregate_cap_seconds':WALL,'fixture_seeds':[7340001,7340002],
  'environment':{k:env[k] for k in ['MACONDO_CGP_BOT_TIMEOUT','MACONDO_CGP_BOT_TIMEOUT_SIM','MACONDO_BOT_SIM_THREADS','EX043_OPPONENT_VERSION']},'arms':[]})
 try:
  for profile in PROFILES:
   for arm,reply,tau in ARMS:
    remaining=WALL-(time.monotonic()-started)
    if remaining<=0: raise TimeoutError('M734 Tier2 aggregate wall cap reached')
    key=f'{profile}_{arm}'; out=EXP/'bench-external'/f'M-734_tier2_{key}.json'
    log=FIX/f'{key}.log'; state=FIX/f'{key}.worker.json'
    for q in (out,log,state):
     if q.exists(): raise FileExistsError(q)
    cmd=[str(PY),'-u',str(PANEL),'--base-seed','7340001','--games','2','--json-out',str(out),
     '--experiment-id','M734-Tier2','--macondo-dir',str(MACONDO),'--macondo-opponent',profile,
     '--search-reply-eval',reply,'--search-depth2-reply-tau',str(tau),*common[2:]]
    # common includes games; replace with exact fixed two-game setting once.
    supervisor=[str(PY),'-u',str(RUNNER),'--state',str(state),'--log',str(log),
      '--timeout-seconds',str(min(CHILD,remaining)),'--heartbeat-seconds','2','--poll-seconds','0.1',
      '--cwd',str(ENGINE),'--',*cmd]
    t=time.monotonic(); proc=subprocess.run(supervisor,cwd=ENGINE,env=env,capture_output=True,text=True,
      timeout=min(CHILD+30,remaining+30),check=False)
    elapsed=time.monotonic()-t
    worker=json.loads(state.read_text()) if state.is_file() else {}
    row={'profile':profile,'arm':arm,'seed_range':[7340001,7340002], 'elapsed_seconds':elapsed,
      'supervisor_exit_code':proc.returncode,'worker_status':worker.get('status'),'panel_path':str(out),
      'panel_sha256':sha(out) if out.is_file() else None,'log_path':str(log),
      'worker_path':str(state),'worker_sha256':sha(state) if state.is_file() else None}
    rows.append(row); atomic(FIX/'manifest.json',{'experiment':'M734','stage':'tier2','status':'RUNNING',
      'started_monotonic':started,'elapsed_seconds':time.monotonic()-started,'child_timeout_seconds':CHILD,
      'aggregate_cap_seconds':WALL,'fixture_seeds':[7340001,7340002],'arms':rows})
    if proc.returncode!=0 or worker.get('status')!='COMPLETE' or not out.is_file():
     raise RuntimeError(f'M734 Tier2 child failed: {key}; status={worker.get("status")}; output_tail={proc.stdout[-1000:]}{proc.stderr[-1000:]}')
    report=json.loads(out.read_text(encoding='utf-8')); games=report.get('games_detail',[])
    if len(games)!=2 or any(g.get('truncated') for g in games): raise RuntimeError(f'M734 incomplete/truncated fixture games: {key}')
    for g in games:
     diag=g.get('search_diagnostics',{})
     if diag.get('depth2_cap_hit') or diag.get('depth2_trials_fallback_depth1',0): raise RuntimeError(f'M734 decision cap/fallback: {key}')
    print(f'completed {key} {elapsed:.1f}s',flush=True)
 except BaseException as exc:
  status='INCOMPLETE'; failure=f'{type(exc).__name__}: {exc}'
 finally:
  elapsed=time.monotonic()-started
  terminal={'experiment':'M734','stage':'tier2','status':status,'failure':failure,
    'elapsed_seconds':elapsed,'aggregate_cap_seconds':WALL,'child_timeout_seconds':CHILD,
    'fixture_seeds':[7340001,7340002],'arms':rows,'freeze_sha256':sha(FREEZE),'reservation_sha256':sha(RES)}
  atomic(FIX/'manifest.json',terminal)
 return 0 if status=='COMPLETE' else 1
if __name__=='__main__': raise SystemExit(main())
