"""Independently reconstruct M1403 world matrices and audit stored aggregates."""
from __future__ import annotations
import hashlib, json, statistics, sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
EXP=ROOT/'ai-vault-scrabble/AI_Vault/experiments'
sys.path.insert(0,str(ROOT/'mitsake')); sys.path.insert(0,str(EXP))
import m1403_late_root_omission_recurrence as screen
import m1286_audited_game_loss_decision_diagnostic as prior
from scrabble_engine.lexicon import default_lexicon_path,get_cached_lexicon
from scrabble_engine.native_bridge import _ensure_trie

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def main():
    freeze_path=EXP/'M1403_source_freeze_analysis.json'
    freeze=json.loads(freeze_path.read_text(encoding='utf-8'))
    for rel,digest in freeze['files'].items():
        p=Path(rel) if Path(rel).is_absolute() else ROOT/rel
        if sha(p)!=digest: raise RuntimeError(f'frozen input changed: {rel}')
    stored=json.loads((EXP/'M1403_late_root_omission_recurrence.json').read_text(encoding='utf-8'))
    progress=[json.loads(line) for line in (EXP/'M1403_progress.jsonl').read_text(encoding='utf-8').splitlines() if line.strip()]
    smoke,items,excluded=screen.eligible_rows()
    if int(smoke['cluster'])!=int(stored['smoke_cluster']) or sorted(excluded)!=stored['excluded_m1286_clusters']:
        raise RuntimeError('M1403 exclusion frame mismatch')
    if len(items)!=len(progress) or len(items)!=int(stored['clusters']): raise RuntimeError('M1403 cohort size mismatch')
    lex=get_cached_lexicon(str(default_lexicon_path())); _ensure_trie(lex)
    pmap={int(r['cluster']):r for r in progress}; audit_rows=[]
    for i,item in enumerate(items,1):
        raw=prior.values_for_position(item,lex,screen.SEED_NAMESPACE,reps=1)
        ids=raw['root_ids']; eq_ids=raw['equity_root_ids']; vals=raw['d2_means']
        best_i=max(range(len(ids)),key=lambda j:(vals[j],-j))
        eq_i=max((ids.index(k) for k in eq_ids),key=lambda j:(vals[j],-ids.index(ids[j])))
        delta=float(vals[best_i]-vals[eq_i]); outside=ids[best_i] not in set(eq_ids)
        recorded=pmap[int(item['cluster'])]
        if (outside!=recorded['outside_equity6'] or abs(delta-recorded['omission_delta'])>1e-10
                or ids[best_i] != raw['root_ids'][raw['d2_best_union_index']]):
            raise RuntimeError(f'M1403 aggregate mismatch at cluster {item["cluster"]}')
        audit_rows.append({
            'cluster':int(item['cluster']),'outcome':item['outcome'],'bag_count':int(item['row']['bag_count_before']),
            'root_ids':ids,'equity_root_ids':eq_ids,'d1_values_by_world':raw['d1_values_by_world'],
            'd2_values_by_world':raw['d2_values_by_world'],'d1_means':raw['d1_means'],'d2_means':vals,
            'd2_best_union_index':best_i,'outside_equity6':outside,'omission_delta':delta,
            'common_world_count':32})
        print(f'M1403 audit {i}/{len(items)} cluster={item["cluster"]} aggregate_match=true',flush=True)
    audit={'experiment':'M1403','status':'MATRIX_RECOMPUTATION_AUDIT_PASS',
        'screen_source_freeze_sha256':sha(freeze_path),'screen_result_sha256':sha(EXP/'M1403_late_root_omission_recurrence.json'),
        'progress_sha256':sha(EXP/'M1403_progress.jsonl'),'audit_runner_sha256':sha(Path(__file__).resolve()),
        'clusters':len(audit_rows),'world_matrices_recomputed':len(audit_rows),
        'all_stored_omission_aggregates_match':True,'hidden_racks_or_draws_used':False,
        'rows':audit_rows}
    out=EXP/'M1403_matrix_recomputation_audit.json'
    if out.exists(): raise FileExistsError(out)
    out.write_text(json.dumps(audit,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    print(json.dumps({k:audit[k] for k in audit if k!='rows'},indent=2))

if __name__=='__main__': main()
