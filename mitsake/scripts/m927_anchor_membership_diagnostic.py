"""Full move-generation paired development diagnostic; see M-927 registration."""
import dataclasses
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / 'ai-vault-scrabble/AI_Vault/experiments/M-927'
LEX = REPO / 'mitsake/lexicons/nwl23.txt'
sha = lambda data: hashlib.sha256(data).hexdigest()


def worker():
    sys.path.insert(0, str(REPO / 'mitsake'))
    from scrabble_engine.lexicon import get_cached_lexicon
    from scrabble_engine.m692_public_data import deserialize_view
    from scrabble_engine.native_bridge import native_list_plays
    import scrabble_native
    lexicon = get_cached_lexicon(str(LEX))
    rows = []
    for fixture in json.loads((OUT / 'fixtures.json').read_text()):
        view = deserialize_view(fixture, lexicon)
        def call():
            return native_list_plays(view.board, view.rack, lexicon)
        expected = sha(json.dumps([dataclasses.asdict(m) for m in call()], sort_keys=True).encode())
        times = []
        for _ in range(3):
            start = time.perf_counter_ns()
            moves = call()
            times.append(time.perf_counter_ns() - start)
            assert sha(json.dumps([dataclasses.asdict(m) for m in moves], sort_keys=True).encode()) == expected
        rows.append({'moves': expected, 'ns': times})
    print(json.dumps({'binary': sha(Path(scrabble_native.__file__).read_bytes()), 'rows': rows}))


def main():
    if (OUT / 'freeze.json').exists():
        raise RuntimeError('already frozen; preserve prior run')
    fixtures, seen, inputs = [], set(), {}
    for path in sorted((REPO / 'ai-vault-scrabble/AI_Vault/experiments/M-916/data').glob('*/*/turns.jsonl')):
        raw = path.read_bytes()
        inputs[str(path.relative_to(REPO))] = sha(raw)
        for line in raw.splitlines():
            v = json.loads(line).get('public_view_before')
            if v and v['rack']:
                key = sha(json.dumps(v, sort_keys=True).encode())
                if key not in seen and len(fixtures) < 16:
                    seen.add(key)
                    fixtures.append(v)
    assert len(fixtures) == 16
    (OUT / 'fixtures.json').write_text(json.dumps(fixtures, indent=2) + '\n')
    sources = list((REPO / 'mitsake/scrabble_native/src').glob('*.rs'))
    sources += list((REPO / 'mitsake/scrabble_engine').glob('*.py'))
    sources += [LEX, Path(__file__), OUT/'preregistration.md', OUT/'fixtures.json', REPO/'mitsake/scrabble_native/Cargo.toml', REPO/'mitsake/scrabble_native/Cargo.lock']
    binaries = {arm: Path('/tmp/mitsake-m927')/arm/'scrabble_native.cpython-312-x86_64-linux-gnu.so' for arm in ('baseline', 'treatment')}
    freeze = {'sources': {str(p.relative_to(REPO)): sha(p.read_bytes()) for p in sources}, 'inputs': inputs, 'binaries': {a:sha(p.read_bytes()) for a,p in binaries.items()}, 'baseline_movegen': sha(Path('/tmp/mitsake-m927/baseline_movegen.rs').read_bytes())}
    (OUT/'freeze.json').write_text(json.dumps(freeze, indent=2)+'\n')
    records = []
    for block in range(3):
        for arm in (('baseline','treatment') if block % 2 == 0 else ('treatment','baseline')):
            env = dict(os.environ, PYTHONPATH=str(binaries[arm].parent), SCRABBLE_ENGINE='rust', SCRABBLE_NATIVE='1')
            completed = subprocess.run([sys.executable, __file__, '--worker'], env=env, capture_output=True, text=True, timeout=120, check=True)
            result = json.loads(completed.stdout)
            assert result['binary'] == freeze['binaries'][arm]
            records.append({'block':block, 'arm':arm, **result})
            (OUT/'raw.json').write_text(json.dumps(records, indent=2)+'\n')
    import numpy as np
    ratios = []
    for i in range(16):
        assert len({r['rows'][i]['moves'] for r in records}) == 1
        medians = {a: np.median([n for r in records if r['arm']==a for n in r['rows'][i]['ns']]) for a in binaries}
        ratios.append(medians['treatment']/medians['baseline'])
    logs = np.log(ratios)
    rng = np.random.default_rng(927)
    ci = np.quantile(np.exp(np.mean(rng.choice(logs, (10000,16)),axis=1)), [.025,.975])
    ratio = float(np.exp(np.mean(logs)))
    analysis = {'parity':True, 'fixtures':16, 'ratio':ratio, 'cluster_bootstrap_95':ci.tolist(), 'development_gate':bool(ratio<=.95 and ci[1]<1), 'fixture_ratios':ratios}
    (OUT/'analysis.json').write_text(json.dumps(analysis, indent=2)+'\n')
    print(json.dumps(analysis))


if __name__ == '__main__':
    worker() if '--worker' in sys.argv else main()
