"""M-401 fresh-position protected-incumbent regret analysis."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import statistics
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.m310_live_data_audit import audit as run_live_audit
from scripts.m377_paired_sequential_move_identification import _eligible_roots
from scripts.m388_candidate_support import _bootstrap

SEEDS = tuple(range(20267060, 20267100))
ROOT_TIMEOUT_SECONDS = 120.0
KILL_REAP_SECONDS = 5.0
ANALYSIS_CAP_SECONDS = 7200.0
MIN_COMPLETE_ROOTS = 30
EXPECTED_TRACE = "M-401-observation"
WORKER = (ROOT / "scripts" / "m401_protected_worker.py").resolve()


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _load_roots(trace: Path, audit_path: Path) -> list[dict]:
    audit = json.loads(audit_path.read_text(encoding="utf-8"))
    summary = audit.get("summary", {})
    if audit.get("experiment_id") != EXPECTED_TRACE or not audit.get("integrity_pass"):
        raise ValueError("M-310 audit failed or has wrong experiment id")
    if (summary.get("scheduled_games") != 40 or summary.get("completed_valid_games") != 40
            or summary.get("excluded_games") or summary.get("privacy_violations")):
        raise ValueError("M-310 audit does not pass the frozen 40-game integrity gate")
    rows = [json.loads(line) for line in trace.read_text(encoding="utf-8").splitlines() if line.strip()]
    expected = {(seed, seed - SEEDS[0]) for seed in SEEDS}
    if ({(int(row["seed"]), int(row["game_index"])) for row in rows} != expected
            or any(row.get("experiment_id") != EXPECTED_TRACE for row in rows)):
        raise ValueError("M-401 trace seed/index coverage mismatch")
    roots = _eligible_roots(rows)
    if len(roots) > 40 or len({(r['seed'], r['game_index']) for r in roots}) != len(roots):
        raise ValueError("M-401 root identity filter failed")
    if len(roots) < MIN_COMPLETE_ROOTS:
        raise ValueError("fewer than 30 eligible roots; M-401 design infeasible")
    return roots


def _run_worker(command: list[str], *, cwd: Path, env: dict[str, str]):
    proc = subprocess.Popen(command, cwd=cwd, env=env, stdout=subprocess.PIPE,
                            stderr=subprocess.PIPE, text=True)
    started = time.perf_counter()
    try:
        stdout, stderr = proc.communicate(timeout=ROOT_TIMEOUT_SECONDS)
        return {'status': 'exit' if proc.returncode == 0 else 'error',
                'returncode': proc.returncode, 'elapsed_seconds': time.perf_counter() - started,
                'stdout': stdout[-1500:], 'stderr': stderr[-3000:], 'reaped': proc.poll() is not None}
    except subprocess.TimeoutExpired:
        kill_started = time.perf_counter()
        proc.kill()
        try:
            stdout, stderr = proc.communicate(timeout=KILL_REAP_SECONDS)
            reaped = proc.poll() is not None
        except subprocess.TimeoutExpired:
            stdout, stderr, reaped = '', 'child not reaped after kill', False
        return {'status': 'timeout', 'returncode': proc.returncode,
                'elapsed_seconds': time.perf_counter() - started,
                'kill_reap_seconds': time.perf_counter() - kill_started,
                'stdout': stdout[-1500:] if stdout else '',
                'stderr': stderr[-3000:] if stderr else '', 'reaped': reaped}


def run(trace: Path, audit: Path, input_freeze: Path, output: Path) -> dict:
    if output.exists():
        raise FileExistsError(f"refusing to overwrite M-401 output: {output}")
    if not input_freeze.exists():
        raise FileNotFoundError("M-401 analysis-input freeze must be created after M-310 and before evaluator calls")
    freeze = json.loads(input_freeze.read_text(encoding="utf-8"))
    hashes = {'trace': _sha256(trace), 'audit': _sha256(audit)}
    if (freeze.get('experiment_id') != 'M-401' or freeze.get('inputs') != hashes
            or freeze.get('runner_sha256') != _sha256(Path(__file__))
            or freeze.get('worker_sha256') != _sha256(WORKER)):
        raise ValueError("M-401 input/code freeze mismatch")
    roots = _load_roots(trace, audit)
    output = output.resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    progress = output.with_suffix(output.suffix + '.progress.jsonl')
    if progress.exists():
        raise FileExistsError(f"refusing to overwrite M-401 progress: {progress}")
    env = os.environ.copy()
    env['PYTHONPATH'] = str(ROOT) + os.pathsep + env.get('PYTHONPATH', '')
    input_hashes = {**hashes, 'input_freeze': _sha256(input_freeze)}
    with progress.open('w', encoding='utf-8') as stream:
        stream.write(json.dumps({'kind':'manifest','experiment_id':'M-401','input_sha256':input_hashes})+'\n')
    started_all = time.perf_counter()
    complete, incomplete = [], []
    with tempfile.TemporaryDirectory(prefix='m401-') as tmp:
        tempdir = Path(tmp).resolve()
        for root_index, row in enumerate(roots, 1):
            if time.perf_counter() - started_all >= ANALYSIS_CAP_SECONDS:
                record={'kind':'not_started_cap','root_index':root_index,'reason':'two-hour analysis cap'}
                incomplete.append(record)
                with progress.open('a',encoding='utf-8') as stream: stream.write(json.dumps(record)+'\n')
                continue
            row_path=tempdir/f'root{root_index:02d}.json'
            result_path=(output.parent/f'M-401_root_{root_index:02d}_summary.json').resolve()
            events_path=(output.parent/f'M-401_root_{root_index:02d}_events.jsonl').resolve()
            if result_path.exists() or events_path.exists():
                raise FileExistsError(f'M-401 root artifacts exist for index {root_index}')
            row_path.write_text(json.dumps(row),encoding='utf-8')
            cmd=[sys.executable,str(WORKER),'--row',str(row_path.resolve()),
                 '--result',str(result_path),'--events',str(events_path)]
            record=_run_worker(cmd,cwd=ROOT,env=env)
            row_path.unlink(missing_ok=True)
            record.update({'kind':record['status'],'root_index':root_index,
                           'events_exists':events_path.exists(),'result_exists':result_path.exists(),
                           'events_sha256':_sha256(events_path) if events_path.exists() else None,
                           'worker_result_sha256':_sha256(result_path) if result_path.exists() else None})
            if record['status']=='exit':
                if not events_path.exists() or not result_path.exists():
                    record['status']=record['kind']='error';record['reason']='required worker artifact missing'
                else:
                    detail=json.loads(result_path.read_text(encoding='utf-8'))
                    identity=(detail.get('seed')==int(row['seed']) and detail.get('game_index')==int(row['game_index']))
                    count=int(detail.get('candidate_universe_count',-1))
                    if identity and detail.get('eligible') is False and 0<=count<20 and detail.get('calls_completed')==0:
                        record['status']=record['kind']='ineligible';record['candidate_universe_count']=count
                        record['analysis']=detail
                    else:
                        calls=(detail.get('eligible') is not False and 20<=count<=48
                               and detail.get('calls_completed')==192+64*count
                               and detail.get('discovery_calls_each_arm')==96
                               and detail.get('holdout_calls')==64*count
                               and detail.get('holdout_worlds')==64)
                        finite=all(abs(float(detail[k]))<float('inf') for k in ('narrow_holdout_regret','static_protected_holdout_regret','gated_holdout_regret','gated_minus_static_regret','gated_minus_narrow_regret'))
                        if not (identity and calls and finite):
                            record['status']=record['kind']='error';record['reason']='worker identity, variable-pool budget, or finite-value failure'
                        else:
                            record['analysis']=detail
            if record['status']=='timeout' and (not record.get('reaped') or record.get('kill_reap_seconds',99)>KILL_REAP_SECONDS):
                record['status']=record['kind']='error';record['reason']='worker kill/reap bound failed'
            if record['status']=='exit': complete.append(record['analysis'])
            else: incomplete.append(record)
            with progress.open('a',encoding='utf-8') as stream:
                stream.write(json.dumps(record,separators=(',',':'))+'\n')
            print(f"root {root_index}/{len(roots)} {record['status']} in {record['elapsed_seconds']:.2f}s",flush=True)
    errors=[r for r in incomplete if r.get('kind')=='error']
    if errors: status='INVALID_INTEGRITY_OR_IMPLEMENTATION_ERROR'
    elif len(complete)<MIN_COMPLETE_ROOTS: status='INCONCLUSIVE_INSUFFICIENT_ROOTS'
    else:
        deltas=[r['gated_minus_static_regret'] for r in complete]
        mean=statistics.fmean(deltas);ci=_bootstrap(deltas,4010001)
        status='PAIRED_GATE_DEVELOPMENT_SIGNAL' if mean<=-2.0 and ci[1]<0 else 'PAIRED_GATE_DEVELOPMENT_GATE_FAILED'
    if len(complete)>=MIN_COMPLETE_ROOTS and not errors:
        deltas=[r['gated_minus_static_regret'] for r in complete]
        mean=statistics.fmean(deltas);ci=_bootstrap(deltas,4010001)
        passed=mean<=-2.0 and ci[1]<0
    else: mean,ci,passed=None,None,False
    result={'schema_version':1,'experiment_id':'M-401','status':status,
            'interpretation_limit':'Fresh-position move-regret diagnostic only; not game strength.',
            'selected_roots':len(roots),'complete_roots':len(complete),'incomplete_roots':incomplete,
            'errors':len(errors),'ineligible_roots':sum(r.get('kind')=='ineligible' for r in incomplete),
            'minimum_complete_roots':30,'root_timeout_seconds':120,
            'analysis_elapsed_seconds':time.perf_counter()-started_all,
            'primary_mean_regret_delta':mean,'primary_bootstrap_95':ci,
            'primary_signal_gate':'mean <= -2 and bootstrap 95% upper endpoint < 0',
            'primary_signal_observed':passed,'bootstrap_seed':4010001,
            'mean_narrow_regret':statistics.fmean(r['narrow_holdout_regret'] for r in complete) if complete else None,
            'mean_static_protected_regret':statistics.fmean(r['static_protected_holdout_regret'] for r in complete) if complete else None,
            'mean_gated_regret':statistics.fmean(r['gated_holdout_regret'] for r in complete) if complete else None,
            'mean_gated_minus_narrow_regret':statistics.fmean(r['gated_minus_narrow_regret'] for r in complete) if complete else None,
            'static_challenger_selection_rate':statistics.fmean(r['static_selected_challenger'] for r in complete) if complete else None,
            'gated_challenger_selection_rate':statistics.fmean(r['gate_selected_challenger'] for r in complete) if complete else None,
            'mean_root_elapsed_seconds':statistics.fmean(r['elapsed_seconds'] for r in complete) if complete else None,
            'm310_integrity_passed':True,'observation_outcomes_used':False,
            'input_sha256':input_hashes,'roots':complete}
    output.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    return result


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--trace',type=Path,required=True)
    parser.add_argument('--audit',type=Path,required=True)
    parser.add_argument('--input-freeze',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    result=run(args.trace,args.audit,args.input_freeze,args.output)
    print(json.dumps({k:v for k,v in result.items() if k!='roots'},indent=2))


if __name__=='__main__':
    main()




