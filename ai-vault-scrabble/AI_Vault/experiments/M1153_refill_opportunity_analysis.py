"""Bootstrap analysis for completed M1153 per-decision output."""
import json, random, statistics
from collections import defaultdict
from pathlib import Path
EXP=Path(__file__).resolve().parent
SRC=EXP/'M1153_refill_opportunity_results.json'
OUT=EXP/'M1153_refill_opportunity_analysis.json'

def mean(rows,key): return sum(r[key] for r in rows)/len(rows) if rows else None
def main():
    d=json.loads(SRC.read_text(encoding='utf-8')); rows=[r for r in d['results'] if r['phase'] in ('early','middle')]
    groups=defaultdict(list)
    for r in rows: groups[r['cluster']].append(r)
    clusters=sorted(groups); rng=random.Random(1153); gaps=[]; residuals=[]
    for _ in range(10000):
        draw=[rng.choice(clusters) for __ in clusters]
        sample=[r for c in draw for r in groups[c]]
        m=[r for r in sample if r['actor']=='Mitsake']; q=[r for r in sample if r['actor']=='Quackle Toronto']
        gaps.append(mean(m,'expected_bingo_opportunity')-mean(q,'expected_bingo_opportunity'))
        residuals.append(mean(m,'realized_minus_expected'))
    def ci(x):
        x=sorted(x); return [x[int(.025*len(x))],x[int(.975*len(x))-1]]
    stats={}
    for actor in ('Mitsake','Quackle Toronto'):
        for phase in ('early','middle'):
            for outcome in ('win','loss'):
                sub=[r for r in rows if r['actor']==actor and r['phase']==phase and r['outcome']==outcome]
                if sub: stats[f'{actor}|{phase}|{outcome}']={'n':len(sub),'expected':mean(sub,'expected_bingo_opportunity'),
                    'realized':mean(sub,'realized_bingo_opportunity'),'residual':mean(sub,'realized_minus_expected')}
    result={'experiment':'M1153','status':'ANALYSIS_COMPLETE','bootstrap_replicates':10000,
        'early_middle_records':len(rows),'clusters':len(clusters),
        'expected_opportunity_gap_mitsake_minus_quackle':mean([r for r in rows if r['actor']=='Mitsake'],'expected_bingo_opportunity')-
            mean([r for r in rows if r['actor']=='Quackle Toronto'],'expected_bingo_opportunity'),
        'expected_opportunity_gap_95_ci':ci(gaps),
        'mitsake_realized_minus_expected':mean([r for r in rows if r['actor']=='Mitsake'],'realized_minus_expected'),
        'mitsake_realized_minus_expected_95_ci':ci(residuals),'strata':stats,
        'limitations':d.get('limitations',[])}
    OUT.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8'); print(json.dumps(result,indent=2))
if __name__=='__main__': main()
