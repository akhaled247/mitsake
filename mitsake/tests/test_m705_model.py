from __future__ import annotations
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scrabble_engine"))
from m705_model import TILE_TYPES,actual_rack_counts,arm_temperatures,brier,expected_search_seat,rack_distribution,uniform_distribution

MODELS={"shared_map":{"bag_count_before_ge_10":4,"bag_count_before_lt_10":4},"profile_models":{"macondo-hasty":{"temperatures":{"bag_count_before_ge_10":2,"bag_count_before_lt_10":2}},"macondo-simming":{"temperatures":{"bag_count_before_ge_10":6,"bag_count_before_lt_10":6}}}}

def test_profile_and_phase_temperature_maps_are_fixed_and_distinct():
    assert arm_temperatures("macondo-hasty",12,MODELS)=={"profile":2.0,"shared":4.0,"phase_schedule":6.0}
    assert arm_temperatures("macondo-simming",5,MODELS)=={"profile":6.0,"shared":4.0,"phase_schedule":3.0}

def test_rack_distribution_is_weighted_and_normalized():
    result=rack_distribution([(("A","?"),.25),(("B","?"),.75)],2)
    assert abs(sum(result)-1.0)<1e-12
    assert result[TILE_TYPES.index("A")]==.125
    assert result[TILE_TYPES.index("B")]==.375
    assert result[TILE_TYPES.index("?")]==.5
    try:rack_distribution([(("A","A","?"),.25)],2)
    except ValueError as exc:assert "rack size" in str(exc)
    else:raise AssertionError("inconsistent particle rack size accepted")

def test_public_unseen_composition_and_brier_match_m638_convention():
    unseen={"A":3,"B":1}
    probs=uniform_distribution(unseen)
    assert probs[TILE_TYPES.index("A")] == .75
    assert probs[TILE_TYPES.index("B")] == .25
    actual={"A":1,"B":1}
    expected=sum((probs[i]-actual.get(token,0)/2)**2 for i,token in enumerate(TILE_TYPES))/27
    assert brier(probs,actual,2)==expected

def test_actual_rack_target_counts_blank_as_wildcard_tile():
    class T:
        def __init__(self,letter,is_blank=False):self.letter=letter;self.is_blank=is_blank
    assert actual_rack_counts([T("A"),T("Z",True),T("?",True)])=={"A":1,"?":2}

def test_search_seat_alternates_by_game_index():
    assert [expected_search_seat(i) for i in range(6)]==[0,1,0,1,0,1]
