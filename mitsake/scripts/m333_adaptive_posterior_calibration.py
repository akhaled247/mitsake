"""Calibrate the preregistered M-333 ESS threshold on reused M-315 development data."""
from __future__ import annotations
import json, statistics
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
EXP=ROOT/'ai-vault-scrabble/AI_Vault/experiments'
a=json.loads((EXP/'M-332_wide_particle_curve_96.json').read_text(encoding='utf-8'))['positions']
b=json.loads((EXP/'M-332_wide_particle_curve_128.json').read_text(encoding='utf-8'))['positions']
lookup={(x['seed'],x['game_index'],x['reply_turn_index']):x for x in b}
rows=[]
for x in a:
    y=lookup[(x['seed'],x['game_index'],x['reply_turn_index'])]
    rows.append({
        'seed':x['seed'],'game_index':x['game_index'],'reply_turn_index':x['reply_turn_index'],
        'ess_64':x['ess_64'],
        'root_64_equals_128':x['root_action_64']==y['root_action_treatment'],
        'update64_ms':x['native_update_ms_64'],
        'update128_ms':y['native_update_ms_treatment'],
        'update96_ms':x['native_update_ms_treatment'],
    })
thresholds=[]
for threshold in (20,25,30,35,40,45,50,55,60,64,65):
    estimate=[]
    agree=0
    route_count=0
    for row in rows:
        stop64=row['ess_64']>=threshold
        route_count+=not stop64
        estimate.append(row['update64_ms'] if stop64 else row['update128_ms'])
        agree += row['root_64_equals_128'] if stop64 else True
    thresholds.append({
        'threshold':threshold,'routed_to_128':route_count,
        'root_agreements_vs_128':agree,
        'mean_update_ms_conservative_estimate':statistics.mean(estimate),
    })
result={
    'schema_version':1,'experiment_id':'M-333-development-calibration',
    'purpose':'threshold selection on reused M-315/M-332 development rows; not validation',
    'source_files':['M-332_wide_particle_curve_96.json','M-332_wide_particle_curve_128.json'],
    'selected_threshold_rule':'round up maximum ESS64 among 64-vs-128 root disagreements to next multiple of five',
    'selected_threshold':45,
    'development_positions':rows,'threshold_sweep':thresholds,
}
out=EXP/'M-333_adaptive_ess_development.json'
out.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'selected_threshold':45,'development_positions':len(rows),'threshold_sweep':thresholds},indent=2))
