"""M932 native default-path parity and retained-leave mechanism check."""
import hashlib
import json
import math
import os
from pathlib import Path
import statistics
import subprocess
import sys
import time

REPO=Path(__file__).resolve().parents[2]
OUT=REPO/'ai-vault-scrabble/AI_Vault/experiments/M-932'
LEX=REPO/'mitsake/lexicons/nwl23.txt'
KLV=REPO/'.tools/macondo-v0.13.9/data/lexica/gaddag/NWL23.klv2'
sys.path.insert(0,str(REPO/'mitsake'))
os.environ.update(MITSAKE_NWL23_KLV2_PATH=str(KLV),SCRABBLE_ENGINE='rust',SCRABBLE_NATIVE='1')
sha=lambda b:hashlib.sha256(b).hexdigest()


def worker():
    import scrabble_native
    from scrabble_engine.agents import SearchAgent
    from scrabble_engine.lexicon import get_cached_lexicon
    from scrabble_engine.m692_public_data import deserialize_view
    freeze=json.loads((OUT/'freeze.json').read_text())
    for p,h in freeze['sources'].items():
        assert sha((REPO/p).read_bytes())==h,p
    lex=get_cached_lexicon(str(LEX));assert len(lex)==196601
    rows=[]
    for fixture in json.loads((OUT/'fixtures.json').read_text()):
        view=deserialize_view(fixture['view'],lex)
        for mode in ['score','equity_charge']:
            agent=SearchAgent(seed=932,candidates=12,trials=8,exact_endgame=False,rollout_depth=2,rollout_depth_ms_cap=6000,candidate_pool='equity_score_union',depth2_inner_eval=mode,decision_trace=True)
            start=time.perf_counter();cpu=time.process_time()
            agent.choose(view)
            diag=agent.last_decision_diagnostics
            assert diag and not diag['cap_hit'] and diag['candidate_count']>0
            assert agent.last_stats.depth2_trials_fallback_depth1==0
            candidates=[(c['root_id'],c['observed_trials'],c['mean_utility']) for c in diag['candidates']]
            assert all(v==8 and u is not None and math.isfinite(u) for _,v,u in candidates)
            rows.append({'fixture':fixture['seed'],'mode':mode,'selected':diag['selected_root_id'],'candidates':candidates,'wall_s':time.perf_counter()-start,'cpu_s':time.process_time()-cpu})
    print(json.dumps({'binary':sha(Path(scrabble_native.__file__).read_bytes()),'rows':rows}))


def main():
    if (OUT/'freeze.json').exists():
        raise RuntimeError('already frozen; preserve existing invocation')
    fixtures=[];seen=set();inputs={}
    for p in sorted((REPO/'ai-vault-scrabble/AI_Vault/experiments/M-916/data').glob('*/*/turns.jsonl')):
        seed=int(p.parent.parent.name)
        raw=p.read_bytes();inputs[str(p.relative_to(REPO))]=sha(raw)
        if seed in seen:
            continue
        for ordinal,line in enumerate(raw.splitlines()):
            view=json.loads(line).get('public_view_before')
            if view and view['bag_count']>=14 and view['rack'] and view['opponent_rack_size']:
                fixtures.append({'seed':seed,'source':str(p.relative_to(REPO)),'ordinal':ordinal,'view':view});seen.add(seed);break
    assert len(fixtures)==5
    (OUT/'fixtures.json').write_text(json.dumps(fixtures,indent=2)+'\n')
    binaries={a:Path('/tmp/mitsake-m932')/a/'scrabble_native.cpython-312-x86_64-linux-gnu.so' for a in ['baseline','corrected']}
    assert len({sha(p.read_bytes()) for p in binaries.values()})==2, 'binary pair must differ'
    sources=list((REPO/'mitsake/scrabble_engine').glob('*.py'))+[Path(__file__),OUT/'preregistration.md',OUT/'fixtures.json',LEX,KLV]
    native_sources={a:{str(p.relative_to(Path('/tmp/mitsake-m932')/a)):sha(p.read_bytes()) for p in list((Path('/tmp/mitsake-m932')/a/'src').rglob('*.rs'))+[Path('/tmp/mitsake-m932')/a/'Cargo.toml',Path('/tmp/mitsake-m932')/a/'Cargo.lock']} for a in binaries}
    freeze={'sources':{str(p.relative_to(REPO)):sha(p.read_bytes()) for p in sources},'inputs':inputs,'native_sources':native_sources,'binaries':{a:sha(p.read_bytes()) for a,p in binaries.items()},'python':sys.version}
    (OUT/'freeze.json').write_text(json.dumps(freeze,indent=2)+'\n')
    records=[]
    for rep in range(3):
        for arm in (['baseline','corrected'] if rep%2==0 else ['corrected','baseline']):
            env=dict(os.environ,PYTHONPATH=str(binaries[arm].parent))
            p=subprocess.run([sys.executable,__file__,'--worker'],env=env,capture_output=True,text=True,timeout=120)
            (OUT/f'{rep}-{arm}-stderr.log').write_text(p.stderr)
            if p.returncode:
                raise RuntimeError(f'{rep}-{arm} failed: see stderr log')
            result=json.loads(p.stdout);assert result['binary']==freeze['binaries'][arm]
            records.append({'repetition':rep,'arm':arm,**result})
            (OUT/'raw.json').write_text(json.dumps(records,indent=2)+'\n')
    comparisons=[]
    for rep in range(3):
        b=next(r for r in records if r['repetition']==rep and r['arm']=='baseline')
        c=next(r for r in records if r['repetition']==rep and r['arm']=='corrected')
        for left,right in zip(b['rows'],c['rows'],strict=True):
            assert (left['fixture'],left['mode'])==(right['fixture'],right['mode'])
            assert [(r,v) for r,v,u in left['candidates']]==[(r,v) for r,v,u in right['candidates']]
            delta=[r[2]-l[2] for l,r in zip(left['candidates'],right['candidates'],strict=True)]
            if left['mode']=='score':
                assert all(x==0 for x in delta) and left['selected']==right['selected']
            comparisons.append({'rep':rep,'seed':left['fixture'],'mode':left['mode'],'changed_candidates':sum(x!=0 for x in delta),'max_abs_delta':max(abs(x) for x in delta),'selection_changed':left['selected']!=right['selected']})
    result={'comparisons':comparisons,'gate':any(c['changed_candidates'] for c in comparisons if c['mode']=='equity_charge'),'score_path_exact_parity':True,'wall_medians':{a:statistics.median(row['wall_s'] for r in records if r['arm']==a for row in r['rows']) for a in binaries}}
    (OUT/'analysis.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result))


if __name__=='__main__':
    worker() if '--worker' in sys.argv else main()
