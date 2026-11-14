from __future__ import annotations
import json, os, queue, signal, subprocess, threading, time
from pathlib import Path

def _terminate_tree(proc: subprocess.Popen, *, reap_seconds: float = 5.0) -> dict:
    started=time.perf_counter(); method='process_kill'
    if os.name=='nt':
        method='taskkill_tree'
        try:
            subprocess.run(['taskkill','/PID',str(proc.pid),'/T','/F'],capture_output=True,text=True,timeout=reap_seconds)
        except (subprocess.TimeoutExpired, OSError):
            proc.kill()
    else:
        try: os.killpg(proc.pid, signal.SIGKILL); method='process_group_kill'
        except (ProcessLookupError, OSError): proc.kill()
    try:
        proc.communicate(timeout=reap_seconds)
        reaped=proc.poll() is not None
    except subprocess.TimeoutExpired:
        proc.kill()
        try: proc.communicate(timeout=reap_seconds); reaped=proc.poll() is not None
        except subprocess.TimeoutExpired: reaped=False
    return {'termination_method':method,'reaped':reaped,'kill_reap_seconds':time.perf_counter()-started}

def run_bounded_game(command:list[str], *, cwd:Path, env:dict[str,str], trace:Path,
                     progress:Path, timeout_seconds:float=1200.0, kill_reap_seconds:float=5.0)->dict:
    if progress.exists(): raise FileExistsError(progress)
    trace=trace.resolve(); progress=progress.resolve(); progress.parent.mkdir(parents=True,exist_ok=True)
    creationflags=subprocess.CREATE_NEW_PROCESS_GROUP if os.name=='nt' else 0
    proc=subprocess.Popen(command,cwd=cwd,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
                          text=True,bufsize=1,creationflags=creationflags,
                          start_new_session=(os.name!='nt'))
    q=queue.Queue()
    def drain(stream,label):
        try:
            for line in iter(stream.readline,''): q.put((label,line.rstrip('\r\n')))
        finally: q.put((label,None))
    threads=[threading.Thread(target=drain,args=(proc.stdout,'stdout'),daemon=True),
             threading.Thread(target=drain,args=(proc.stderr,'stderr'),daemon=True)]
    for t in threads:t.start()
    started=time.perf_counter(); last_size=trace.stat().st_size if trace.exists() else 0
    stdout_tail=[];stderr_tail=[]; completed_line=None; ended_streams=set()
    with progress.open('w',encoding='utf-8') as journal:
        journal.write(json.dumps({'kind':'start','pid':proc.pid,'timeout_seconds':timeout_seconds,'command':command})+'\n');journal.flush()
        while proc.poll() is None:
            now=time.perf_counter(); elapsed=now-started
            if elapsed>=timeout_seconds:
                kill=_terminate_tree(proc,reap_seconds=kill_reap_seconds)
                result={'status':'timeout','elapsed_seconds':time.perf_counter()-started,**kill}
                journal.write(json.dumps({'kind':'timeout',**result})+'\n');journal.flush()
                return result | {'stdout_tail':stdout_tail[-30:],'stderr_tail':stderr_tail[-30:],'completed_line':completed_line}
            try: label,line=q.get(timeout=min(1.0,timeout_seconds-elapsed))
            except queue.Empty: label=line=None
            if line is not None:
                target=stdout_tail if label=='stdout' else stderr_tail; target.append(line); del target[:-100]
                if label=='stdout' and line.startswith('game 1/1 '): completed_line=line
                journal.write(json.dumps({'kind':'output','stream':label,'line':line[-1000:],'elapsed_seconds':elapsed})+'\n');journal.flush()
            elif label is not None: ended_streams.add(label)
            size=trace.stat().st_size if trace.exists() else 0
            if size!=last_size:
                journal.write(json.dumps({'kind':'trace_growth','bytes':size,'delta_bytes':size-last_size,'elapsed_seconds':time.perf_counter()-started})+'\n');journal.flush();last_size=size
        # Drain remaining output after normal process exit.
        for t in threads:t.join(timeout=1)
        while not q.empty():
            label,line=q.get_nowait()
            if line is not None:
                target=stdout_tail if label=='stdout' else stderr_tail;target.append(line);del target[:-100]
                if label=='stdout' and line.startswith('game 1/1 '):completed_line=line
        status='complete' if proc.returncode==0 and completed_line else 'error'
        result={'status':status,'returncode':proc.returncode,'elapsed_seconds':time.perf_counter()-started,
                'reaped':proc.poll() is not None,'trace_bytes':trace.stat().st_size if trace.exists() else 0,
                'completed_line':completed_line,'stdout_tail':stdout_tail[-30:],'stderr_tail':stderr_tail[-30:]}
        journal.write(json.dumps({'kind':status,**result})+'\n');journal.flush()
        return result


def main():
    import argparse, os, sys
    parser=argparse.ArgumentParser(description="Run one Macondo observation game under a hard process-tree watchdog")
    parser.add_argument('--trace',type=Path,required=True)
    parser.add_argument('--progress',type=Path,required=True)
    parser.add_argument('--timeout-seconds',type=float,default=1200.0)
    parser.add_argument('--kill-reap-seconds',type=float,default=5.0)
    parser.add_argument('command',nargs=argparse.REMAINDER)
    args=parser.parse_args()
    command=args.command[1:] if args.command[:1]==['--'] else args.command
    if not command: parser.error('provide child command after --')
    result=run_bounded_game(command,cwd=Path.cwd(),env=os.environ.copy(),trace=args.trace,
                            progress=args.progress,timeout_seconds=args.timeout_seconds,
                            kill_reap_seconds=args.kill_reap_seconds)
    print(json.dumps({k:v for k,v in result.items() if k not in ('stdout_tail','stderr_tail')},indent=2))
    return 0 if result['status']=='complete' else 1

if __name__=='__main__':
    raise SystemExit(main())
