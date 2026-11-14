from __future__ import annotations
import json,os,queue,re,signal,subprocess,threading,time,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:sys.path.insert(0,str(ROOT))
from scripts.m395_bounded_panel_probe import _terminate_tree

def run_bounded_panel(command:list[str], *, cwd:Path, env:dict[str,str], trace:Path, progress:Path,
                      games:int=40, per_game_timeout:float=1200.0, whole_timeout:float=14400.0,
                      kill_reap:float=5.0)->dict:
    if progress.exists():raise FileExistsError(progress)
    trace=trace.resolve();progress=progress.resolve();progress.parent.mkdir(parents=True,exist_ok=True)
    flags=subprocess.CREATE_NEW_PROCESS_GROUP if os.name=='nt' else 0
    proc=subprocess.Popen(command,cwd=cwd,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,
       bufsize=1,creationflags=flags,start_new_session=(os.name!='nt'))
    q=queue.Queue()
    def drain(stream,label):
       try:
          for line in iter(stream.readline,''):q.put((label,line.rstrip('\r\n')))
       finally:q.put((label,None))
    threads=[threading.Thread(target=drain,args=(proc.stdout,'stdout'),daemon=True),threading.Thread(target=drain,args=(proc.stderr,'stderr'),daemon=True)]
    for t in threads:t.start()
    started=time.perf_counter();game_started=started;completed=0;last_size=trace.stat().st_size if trace.exists() else 0
    outs=[];errs=[];events=[];streams=set();status=None
    with progress.open('w',encoding='utf-8') as j:
       def write(obj):j.write(json.dumps(obj,separators=(',',':'))+'\n');j.flush()
       write({'kind':'manifest','pid':proc.pid,'games':games,'per_game_timeout':per_game_timeout,'whole_timeout':whole_timeout,'command':command})
       while proc.poll() is None:
          now=time.perf_counter(); elapsed=now-started
          if elapsed>=whole_timeout:
             kill=_terminate_tree(proc,reap_seconds=kill_reap)
             status='whole_timeout';write({'kind':status,'elapsed_seconds':time.perf_counter()-started,**kill});break
          if now-game_started>=per_game_timeout:
             kill=_terminate_tree(proc,reap_seconds=kill_reap)
             status='game_timeout';write({'kind':status,'completed_games':completed,'game_elapsed_seconds':now-game_started,'elapsed_seconds':time.perf_counter()-started,**kill});break
          try:label,line=q.get(timeout=min(1.0,whole_timeout-elapsed,per_game_timeout-(now-game_started)))
          except queue.Empty:label=line=None
          if line is not None:
             (outs if label=='stdout' else errs).append(line);(outs if label=='stdout' else errs)[:] = (outs if label=='stdout' else errs)[-100:]
             if label=='stdout':
                m=re.match(r'^game (\d+)/(\d+)\b',line)
                if m:
                   ordinal,total=map(int,m.groups())
                   if total!=games or ordinal!=completed+1:
                      status='completion_sequence_error';write({'kind':status,'line':line,'completed_games':completed});break
                   completed=ordinal;game_started=time.perf_counter();write({'kind':'game_complete','ordinal':completed,'line':line,'elapsed_seconds':game_started-started})
             events.append((label,line))
             write({'kind':'output','stream':label,'line':line[-1000:],'elapsed_seconds':time.perf_counter()-started})
          elif label is not None:streams.add(label)
          size=trace.stat().st_size if trace.exists() else 0
          if size!=last_size:write({'kind':'trace_growth','bytes':size,'delta_bytes':size-last_size,'elapsed_seconds':time.perf_counter()-started});last_size=size
       if status is None:
          for t in threads:t.join(timeout=1)
          while not q.empty():
             label,line=q.get_nowait()
             if line is not None:
                (outs if label=='stdout' else errs).append(line)
                if label=='stdout':
                   m=re.match(r'^game (\d+)/(\d+)\b',line)
                   if m and int(m.group(2))==games and int(m.group(1))==completed+1:completed+=1
          status='complete' if proc.returncode==0 and completed==games else 'incomplete'
          write({'kind':status,'returncode':proc.returncode,'completed_games':completed,'elapsed_seconds':time.perf_counter()-started,'reaped':proc.poll() is not None})
    return {'status':status,'returncode':proc.returncode,'completed_games':completed,'elapsed_seconds':time.perf_counter()-started,
            'reaped':proc.poll() is not None,'trace_bytes':trace.stat().st_size if trace.exists() else 0,
            'stdout_tail':outs[-30:],'stderr_tail':errs[-30:]}

def main():
 import argparse,sys
 p=argparse.ArgumentParser();p.add_argument('--trace',type=Path,required=True);p.add_argument('--progress',type=Path,required=True)
 p.add_argument('--games',type=int,default=40);p.add_argument('--per-game-timeout',type=float,default=1200)
 p.add_argument('--whole-run-cap',type=float,default=14400);p.add_argument('--kill-reap',type=float,default=5)
 p.add_argument('command',nargs=argparse.REMAINDER);a=p.parse_args();cmd=a.command[1:] if a.command[:1]==['--'] else a.command
 if not cmd:p.error('provide panel command after --')
 result=run_bounded_panel(cmd,cwd=Path.cwd(),env=os.environ.copy(),trace=a.trace,progress=a.progress,games=a.games,
    per_game_timeout=a.per_game_timeout,whole_timeout=a.whole_run_cap,kill_reap=a.kill_reap)
 print(json.dumps({k:v for k,v in result.items() if k not in ('stdout_tail','stderr_tail')},indent=2))
 return 0 if result['status']=='complete' else 1
if __name__=='__main__':raise SystemExit(main())
