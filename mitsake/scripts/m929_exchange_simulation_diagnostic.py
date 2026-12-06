"""M-929 frozen feasibility diagnostic; full registration is beside outputs."""
import dataclasses
import hashlib
import json
import os
from pathlib import Path
import statistics
import subprocess
import sys
import time

REPO = Path(__file__).resolve().parents[2]
PACKAGE = REPO/'mitsake'
OUT = REPO/'ai-vault-scrabble/AI_Vault/experiments/M-929'
LEXICON = PACKAGE/'lexicons/nwl23.txt'
KLV = REPO/'.tools/macondo-v0.13.9/data/lexica/gaddag/NWL23.klv2'
os.environ['MITSAKE_NWL23_KLV2_PATH'] = str(KLV)
os.environ['SCRABBLE_ENGINE'] = 'rust'
os.environ['SCRABBLE_NATIVE'] = '1'
sys.path.insert(0, str(PACKAGE))
sha = lambda data: hashlib.sha256(data).hexdigest()


def worker(index):
    import scrabble_native
    from scrabble_engine.agents import _exchange_keep_letters
    from scrabble_engine.evaluate import leave_value
    from scrabble_engine.exchange_simulation import simulate_public_action
    from scrabble_engine.klv2_reader import lexicon_uses_klv2
    from scrabble_engine.lexicon import get_cached_lexicon
    from scrabble_engine.m692_public_data import deserialize_view
    from scrabble_engine.moves import generate_exchanges
    from scrabble_engine.native_bridge import native_topk_static_equity
    freeze = json.loads((OUT/'freeze.json').read_text())
    for path, expected in freeze['sources'].items():
        assert sha((REPO/path).read_bytes()) == expected, path
    assert sha(Path(scrabble_native.__file__).read_bytes()) == freeze['native_binary']
    fixtures = json.loads((OUT/'fixtures.json').read_text())
    fixture = fixtures[index]
    lexicon = get_cached_lexicon(str(LEXICON))
    assert len(lexicon) == 196601
    assert lexicon_uses_klv2(lexicon.name)
    view = deserialize_view(fixture['view'],lexicon)
    plays = native_topk_static_equity(view.board, view.rack, lexicon, 1)
    exchanges = generate_exchanges(view.rack, view.bag_count)
    if not plays or not exchanges:
        (OUT/f'fixture-{index}-support.json').write_text(json.dumps({'status':'ineligible'})+'\n')
        return
    best_exchange = max(exchanges, key=lambda m: leave_value(_exchange_keep_letters(view.rack,m.exchange),lexicon_name=lexicon.name))
    roots = {'play':plays[0][1], 'exchange':best_exchange}
    (OUT/f'fixture-{index}-support.json').write_text(json.dumps({a:dataclasses.asdict(m) for a,m in roots.items()},indent=2)+'\n')
    for scenario in range(8):
        seed = int.from_bytes(hashlib.sha256(f"M929:{fixture['sha256']}:{scenario}".encode()).digest()[:8],'big')
        for arm in (('play','exchange') if (index+scenario)%2==0 else ('exchange','play')):
            cpu = time.process_time()
            result = simulate_public_action(view, roots[arm], world_seed=seed, max_turns=120, time_budget_s=1.0)
            row = {'fixture':index,'scenario':scenario,'arm':arm,'world_seed':seed,'cpu_s':time.process_time()-cpu,**dataclasses.asdict(result)}
            with (OUT/f'fixture-{index}.jsonl').open('a') as output:
                output.write(json.dumps(row)+'\n')


def main():
    if (OUT/'freeze.json').exists():
        raise RuntimeError('already frozen; preserve the existing invocation')
    import scrabble_native
    fixtures, seen, logs = [], set(), {}
    for path in sorted((REPO/'ai-vault-scrabble/AI_Vault/experiments/M-916/data').glob('*/*/turns.jsonl')):
        raw = path.read_bytes()
        logs[str(path.relative_to(REPO))] = sha(raw)
        for ordinal,line in enumerate(raw.splitlines()):
            v = json.loads(line).get('public_view_before')
            if not v or not v['rack'] or not v['opponent_rack_size'] or not 7<=v['bag_count']<=14:
                continue
            key = sha(json.dumps(v,sort_keys=True).encode())
            if key not in seen and len(fixtures)<4:
                seen.add(key)
                fixtures.append({'view':v,'sha256':key,'source':str(path.relative_to(REPO)),'ordinal':ordinal})
    (OUT/'fixtures.json').write_text(json.dumps(fixtures,indent=2)+'\n')
    sources = list((PACKAGE/'scrabble_engine').glob('*.py')) + [Path(__file__),LEXICON,KLV,OUT/'fixtures.json',OUT/'preregistration.md']
    freeze = {'sources':{str(p.relative_to(REPO)):sha(p.read_bytes()) for p in sources},'logs':logs,
              'native_binary':sha(Path(scrabble_native.__file__).read_bytes()), 'native_path':scrabble_native.__file__,
              'python':sys.version, 'fixture_count':len(fixtures)}
    (OUT/'freeze.json').write_text(json.dumps(freeze,indent=2)+'\n')
    processes = []
    for index in range(len(fixtures)):
        start = time.perf_counter()
        with (OUT/f'fixture-{index}-stdout.log').open('w') as stdout, (OUT/f'fixture-{index}-stderr.log').open('w') as stderr:
            try:
                completed = subprocess.run([sys.executable,__file__,'--worker',str(index)],cwd=REPO,stdout=stdout,stderr=stderr,timeout=120)
                status = {'fixture':index,'exit_code':completed.returncode}
            except subprocess.TimeoutExpired:
                status = {'fixture':index,'timeout':True}
        status['wall_s'] = time.perf_counter()-start
        processes.append(status)
        (OUT/'processes.json').write_text(json.dumps(processes,indent=2)+'\n')
    rows = [json.loads(s) for p in sorted(OUT.glob('fixture-*.jsonl')) for s in p.read_text().splitlines() if s]
    expected = 16*len(fixtures)
    terminal = [r for r in rows if r['complete']]
    complete_fixtures = []
    for i in range(len(fixtures)):
        subset = [r for r in rows if r['fixture']==i]
        if len(subset)==16 and all(r['complete'] for r in subset):
            differences = [next(r['final_spread'] for r in subset if r['scenario']==s and r['arm']=='exchange')-next(r['final_spread'] for r in subset if r['scenario']==s and r['arm']=='play') for s in range(8)]
            complete_fixtures.append({'fixture':i,'paired_differences':differences,'mean_exchange_minus_play':statistics.mean(differences)})
    rate = len(terminal)/expected if expected else 0
    median = statistics.median(r['elapsed_s'] for r in rows) if rows else None
    valid = len(processes)==len(fixtures) and all(p.get('exit_code')==0 for p in processes)
    result = {'fixtures':len(fixtures),'scheduled_trajectories':expected,'recorded':len(rows),'terminal':len(terminal),
              'completion_rate':rate,'median_simulation_s':median,'whole_worker_wall_s':sum(p['wall_s'] for p in processes),
              'simulation_cpu_s':sum(r['cpu_s'] for r in rows),'complete_fixture_results':complete_fixtures,
              'gate':bool(expected and valid and rate>=.95 and median is not None and median<=.05),
              'interpretation':'development feasibility only; fixed-policy simulation is not a strength oracle'}
    (OUT/'analysis.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result))


if __name__=='__main__':
    worker(int(sys.argv[2])) if '--worker' in sys.argv else main()
