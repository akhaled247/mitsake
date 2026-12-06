"""Frozen M930 source-game collection and independent decision-value screen."""
import dataclasses
import hashlib
import json
import os
from pathlib import Path
import statistics
import subprocess
import sys
import time

REPO=Path(__file__).resolve().parents[2]
OUT=REPO/'ai-vault-scrabble/AI_Vault/experiments/M-930'
LEX=REPO/'mitsake/lexicons/nwl23.txt'
KLV=REPO/'.tools/macondo-v0.13.9/data/lexica/gaddag/NWL23.klv2'
sys.path.insert(0,str(REPO/'mitsake'))
os.environ.update(MITSAKE_NWL23_KLV2_PATH=str(KLV),SCRABBLE_ENGINE='rust',SCRABBLE_NATIVE='1')
sha=lambda b:hashlib.sha256(b).hexdigest()


def roots(view):
    from scrabble_engine.agents import _exchange_keep_letters
    from scrabble_engine.evaluate import leave_value
    from scrabble_engine.moves import generate_exchanges
    from scrabble_engine.native_bridge import native_topk_static_equity
    plays=native_topk_static_equity(view.board,view.rack,view.lexicon,1)
    exchanges=generate_exchanges(view.rack,view.bag_count)
    if not plays or not exchanges:
        return None
    value=lambda m:leave_value(_exchange_keep_letters(view.rack,m.exchange),lexicon_name=view.lexicon.name)
    exchange=max(exchanges,key=value)
    return {'play':plays[0][1],'exchange':exchange},{'play':plays[0][0],'exchange':value(exchange)}


def verify():
    import scrabble_native
    f=json.loads((OUT/'source_freeze.json').read_text())
    for p,h in f['sources'].items():
        assert sha((REPO/p).read_bytes())==h,p
    assert sha(Path(scrabble_native.__file__).read_bytes())==f['native']


def worker(index):
    from scrabble_engine.lexicon import get_cached_lexicon
    from scrabble_engine.m692_public_data import deserialize_view
    from scrabble_engine.exchange_simulation import simulate_public_action
    verify()
    fixtures=json.loads((OUT/'fixtures.json').read_text())
    assert sha((OUT/'fixtures.json').read_bytes())==json.loads((OUT/'fixture_freeze.json').read_text())['sha256']
    fixture=fixtures[index]
    view=deserialize_view(fixture['view'],get_cached_lexicon(str(LEX)))
    support,static=roots(view)
    assert {a:dataclasses.asdict(m) for a,m in support.items()}==fixture['support'] or json.dumps({a:dataclasses.asdict(m) for a,m in support.items()},sort_keys=True)==json.dumps(fixture['support'],sort_keys=True)
    choices={'baseline':'exchange' if static['exchange']>static['play'] else 'play'}
    stage_rows={}
    for stage,count in [('selection',8),('reference',64)]:
        rows=[]
        for scenario in range(count):
            seed=int.from_bytes(hashlib.sha256(f"M930:{stage}:{fixture['sha256']}:{scenario}".encode()).digest()[:8],'big')
            for arm in (('play','exchange') if (scenario+index)%2==0 else ('exchange','play')):
                cpu=time.process_time()
                result=simulate_public_action(view,support[arm],world_seed=seed)
                row={'stage':stage,'scenario':scenario,'arm':arm,'world_seed':seed,'cpu_s':time.process_time()-cpu,**dataclasses.asdict(result)}
                rows.append(row)
                with (OUT/f'fixture-{index}.jsonl').open('a') as out:
                    out.write(json.dumps(row)+'\n')
        stage_rows[stage]=rows
        if stage=='selection':
            if all(r['complete'] for r in rows):
                means={a:statistics.mean(r['final_spread'] for r in rows if r['arm']==a) for a in support}
                choices['treatment']=max(support,key=lambda a:(means[a],a==choices['baseline']))
            else:
                choices['treatment']=None
            (OUT/f'fixture-{index}-choices.json').write_text(json.dumps(choices)+'\n')
    valid=all(r['complete'] for rows in stage_rows.values() for r in rows)
    result={'fixture':index,'source_seed':fixture['source_seed'],'valid':valid,'choices':choices}
    if valid:
        ref=stage_rows['reference']
        means={a:statistics.mean(r['final_spread'] for r in ref if r['arm']==a) for a in support}
        result['reference_means']=means
        result['treatment_minus_baseline']=means[choices['treatment']]-means[choices['baseline']]
    (OUT/f'fixture-{index}-result.json').write_text(json.dumps(result,indent=2)+'\n')


def main():
    import scrabble_native
    from scrabble_engine.game import Game
    from scrabble_engine.lexicon import get_cached_lexicon
    from scrabble_engine.exchange_simulation import static_continuation
    from scrabble_engine.m692_public_data import serialize_view
    if (OUT/'source_freeze.json').exists():
        raise RuntimeError('already invoked; preserve existing run')
    start=time.perf_counter()
    sources=list((REPO/'mitsake/scrabble_engine').glob('*.py'))+[Path(__file__),LEX,KLV,OUT/'preregistration.md',OUT/'seed_reservation.json']
    freeze={'sources':{str(p.relative_to(REPO)):sha(p.read_bytes()) for p in sources},'native':sha(Path(scrabble_native.__file__).read_bytes()),'python':sys.version}
    (OUT/'source_freeze.json').write_text(json.dumps(freeze,indent=2)+'\n')
    lex=get_cached_lexicon(str(LEX));assert len(lex)==196601
    fixtures=[];generation=[]
    for seed in range(20298011,20298016):
        (OUT/f'seed-{seed}-invoked.json').write_text(json.dumps({'seed':seed,'status':'INVOKED'})+'\n')
        game=Game.new(lex,seed=seed)
        candidate=None
        turns=0
        while not game.over and turns<120:
            view=game.public_view()
            if candidate is None and 7<=view.bag_count<=14 and view.rack and view.opponent_rack_size:
                supported=roots(view)
                if supported:
                    support,static=supported
                    if abs(static['play']-static['exchange'])<=10:
                        v=serialize_view(view)
                        candidate={'source_seed':seed,'turn':turns,'view':v,'sha256':sha(json.dumps(v,sort_keys=True).encode()),'support':{a:dataclasses.asdict(m) for a,m in support.items()},'static':static}
            game.apply(static_continuation(view));turns+=1
        generation.append({'seed':seed,'complete':game.over,'turns':turns,'eligible':candidate is not None and game.over})
        if game.over and candidate is not None:
            fixtures.append(candidate)
        (OUT/'generation.json').write_text(json.dumps(generation,indent=2)+'\n')
    (OUT/'fixtures.json').write_text(json.dumps(fixtures,indent=2)+'\n')
    (OUT/'fixture_freeze.json').write_text(json.dumps({'sha256':sha((OUT/'fixtures.json').read_bytes()),'count':len(fixtures)})+'\n')
    processes=[]
    for i in range(len(fixtures)):
        if time.perf_counter()-start>=7200:
            break
        with (OUT/f'fixture-{i}-stdout.log').open('w') as stdout,(OUT/f'fixture-{i}-stderr.log').open('w') as stderr:
            t=time.perf_counter()
            try:
                p=subprocess.run([sys.executable,__file__,'--worker',str(i)],stdout=stdout,stderr=stderr,cwd=REPO,timeout=120)
                status={'fixture':i,'exit_code':p.returncode}
            except subprocess.TimeoutExpired:
                status={'fixture':i,'timeout':True}
            status['wall_s']=time.perf_counter()-t;processes.append(status)
        (OUT/'processes.json').write_text(json.dumps(processes,indent=2)+'\n')
    results=[json.loads(p.read_text()) for p in sorted(OUT.glob('fixture-*-result.json'))]
    effects=[r['treatment_minus_baseline'] for r in results if r['valid']]
    analysis={'source_games':generation,'eligible':len(fixtures),'valid':len(effects),'results':results,'study_wall_s':time.perf_counter()-start,'gate':False}
    if len(effects)>=3:
        import math
        from scipy.stats import t
        mean=statistics.mean(effects);se=statistics.stdev(effects)/math.sqrt(len(effects));df=len(effects)-1
        lower=mean-float(t.ppf(.95,df))*se
        analysis.update(mean=mean,ci95=[mean-float(t.ppf(.975,df))*se,mean+float(t.ppf(.975,df))*se],one_sided_lower=lower)
        analysis['gate']=len(effects)==len(fixtures) and all(p.get('exit_code')==0 for p in processes) and mean>=2 and lower>0
    (OUT/'analysis.json').write_text(json.dumps(analysis,indent=2)+'\n')
    print(json.dumps(analysis))


if __name__=='__main__':
    worker(int(sys.argv[2])) if '--worker' in sys.argv else main()
