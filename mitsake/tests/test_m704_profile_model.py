from __future__ import annotations
import json
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import m704_score
import m704_collect


def test_normalize_profile_actor_without_touching_rack_or_search_rows(tmp_path):
    source=tmp_path/"raw.jsonl";destination=tmp_path/"normalized.jsonl"
    rows=[{"agent_id":"macondo-hasty","acting_rack_before":"ABCDE??"},{"agent_id":"search","turn_index":3}]
    source.write_text("".join(json.dumps(x)+"\n" for x in rows),encoding="utf-8")
    m704_score.normalize(source,destination,"macondo-hasty")
    out=[json.loads(x) for x in destination.read_text(encoding="utf-8").splitlines()]
    assert out[0]["agent_id"]=="macondo-simming" and out[0]["acting_rack_before"]=="ABCDE??"
    assert out[1]==rows[1]


def test_phase_temperature_ties_choose_t4_with_registered_support():
    mod=m704_score.scorer_module();rows=[]
    for game in range(10):
        for phase in ("high_bag","low_bag"):
            for _ in range(3):
                rows.append({"game_index":game,"phase":phase,"equities":np.asarray([1.0,1.0]),"chosen":0})
    selected,record=m704_score.fit_map(rows,mod)
    assert selected==(4,4)
    assert record["phase_fit_eligible"]=={"high_bag":True,"low_bag":True}


def test_profile_phase_without_support_falls_back_to_shared_map():
    mod=m704_score.scorer_module()
    rows=[{"game_index":0,"phase":"high_bag","equities":np.asarray([2.0,0.0]),"chosen":0}]
    selected,record=m704_score.fit_map(rows,mod,fallback=(6,3))
    assert selected==(6,3)
    assert not record["phase_fit_eligible"]["high_bag"]
    assert not record["phase_fit_eligible"]["low_bag"]


def test_stratified_bootstrap_is_deterministic_and_equal_profile_weighted():
    groups={"macondo-hasty":[1.0,3.0],"macondo-simming":[2.0,4.0]}
    assert m704_score.equal_profile_mean(groups)==2.5
    assert m704_score.equal_profile_mean({"macondo-hasty":[0.0],"macondo-simming":[10.0,10.0,10.0]})==5.0
    assert m704_score._bootstrap(groups)==m704_score._bootstrap(groups)
    lo,hi=m704_score._bootstrap(groups)
    assert lo<=2.5<=hi


def test_stage_seed_mapping_matches_preregistered_frames():
    actual={stage:{profile:[base,base+19] for profile,base in entries} for stage,entries in m704_collect.STAGES.items()}
    assert actual=={"development":{"macondo-hasty":[20296458,20296477],"macondo-simming":[20296478,20296497]},"confirmation":{"macondo-hasty":[20296498,20296517],"macondo-simming":[20296518,20296537]}}
