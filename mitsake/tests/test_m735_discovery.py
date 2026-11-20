import pytest
from unittest.mock import MagicMock, patch
from scrabble_engine.agents import SearchAgent
from scripts import m735_discovery as m

def root(seed,bag,legal,gap):return {"seed":seed,"game_index":0,"bag_count":bag,"legal_move_count":legal,"disagreement":gap}
def test_support_appends_champion_only_when_needed():
 actions=list("abcdefghijkl"); assert m.support_with_champion_action(actions,"a")==actions
 assert m.support_with_champion_action(actions,"z")==actions+["z"]
def test_support_rejects_duplicate_ranked_moves():
 with pytest.raises(ValueError):m.support_with_champion_action(list("abcdefghijkk"),"x")
def test_pilot_and_holdout_use_actual_champion_index():
 assert m.pilot_disagreement([[0.]*8,[1.]*8,[2.]*8],0)["disagreement"]==2.0
 assert m.holdout_regret([[0.]*128,[1.]*128,[2.]*128],0)["champion_regret"]==2.0
def test_match_roots_separates_bands_and_enforces_caliper():
 rows=[root(1,2,100,1),root(2,3,108,2),root(3,15,200,3),root(4,16,220,4)]
 pairs=m.match_roots(rows); assert len(pairs)==2
 assert all((a["bag_count"]<=10)==(b["bag_count"]<=10) for a,b in pairs)
 assert m.match_roots([root(1,4,100,0),root(2,4,200,1)])==[]
def test_select_mined_pairs_is_deterministic_and_stratified():
 rows=[root(100*band+i,bag,100+i,20-i) for band,bag in enumerate((4,15)) for i in range(20)]
 selected=m.select_mined_pairs(m.match_roots(rows),per_band=5); assert len(selected)==10
 assert sum(x["mined"]["bag_count"]<=10 for x in selected)==5
 assert all(x["mined"]["disagreement"]>=x["control"]["disagreement"] for x in selected)
def test_paired_bootstrap_and_world_streams_are_reproducible_and_disjoint():
 a=m.paired_bootstrap([1,2,3],resamples=200,seed=19); assert a==m.paired_bootstrap([1,2,3],resamples=200,seed=19)
 p={m.derive_world_seed(7,2,i,"pilot") for i in range(8)}; h={m.derive_world_seed(7,2,i,"holdout") for i in range(128)}
 assert len(p)==8 and len(h)==128 and p.isdisjoint(h)
def test_nonfinite_world_values_are_rejected():
 with pytest.raises(ValueError):m.pilot_disagreement([[float("nan")]*8],0)


def test_champion_adapter_freezes_registry_settings_and_seed():
 view=object(); move=object(); captured={}
 class FakeSearch:
  def __init__(self,**kwargs): captured.update(kwargs)
  def choose(self,got): assert got is view; return move
 with patch("scrabble_engine.agents.SearchAgent",FakeSearch):
  assert m.champion_selected_action(view,7350017) is move
 assert captured=={"seed":7350017,"candidates":6,"trials":4,"exact_endgame":True,
  "opponent_rack_model":"uniform","reply_eval":"max_score","rollout_utility":"legacy",
  "pair_trial_samples":False,"isolated_trial_sampling":False,"rollout_depth":1,
  "rollout_depth_ms_cap":2500.0,"reject_score_sacrifice_override":True,"candidate_pool":"equity"}


def test_sample_common_worlds_are_reproducible_inventory_safe_and_stream_separated():
 unseen=list("AABCDEEFGHIJ")
 pilot=m.sample_common_worlds(unseen,3,root_seed=234,game_index=7,stream="pilot")
 hold=m.sample_common_worlds(unseen,3,root_seed=234,game_index=7,stream="holdout")
 assert pilot==m.sample_common_worlds(unseen,3,root_seed=234,game_index=7,stream="pilot")
 assert len(pilot)==8 and len(hold)==128
 assert all(len(x["rack"])==3 and m.Counter(x["rack"])<=m.Counter(unseen) for x in pilot+hold)
 assert {x["evaluator_seed"] for x in pilot}.isdisjoint({x["evaluator_seed"] for x in hold})

def test_evaluate_support_worlds_uses_common_seeds_and_preserves_view():
 from collections import Counter
 from types import SimpleNamespace
 view=SimpleNamespace(opponent_rack_size=2,unseen=Counter({"A":2,"B":2}))
 worlds=[{"rack":["A","B"],"evaluator_seed":41+i} for i in range(8)]
 calls=[]
 def fake(view,move,rack,**kwargs):
  calls.append((move,tuple(rack),kwargs["seed"],kwargs["transition"],kwargs["reply_model"]))
  return float(move+kwargs["seed"])
 with patch("scrabble_engine.m692_public_data.serialize_view",side_effect=lambda _:"same"):
  with patch("scrabble_engine.native_bridge.native_diagnostic_depth2_trial_value",side_effect=fake):
   matrix=m.evaluate_support_worlds(view,[0,1],worlds)
 assert matrix==[[float(41+i) for i in range(8)],[float(42+i) for i in range(8)]]
 assert all(calls[2*i][1:]==calls[2*i+1][1:] for i in range(8))
 assert all(row[3:]==("legal_state","max_score") for row in calls)


def test_prepare_root_real_native_support_and_champion_action_parity():
 from scrabble_engine.lexicon import default_lexicon_path,get_cached_lexicon
 board=[["." for _ in range(15)] for _ in range(15)]; board[7][7]="A"
 row={"seed":0,"game_index":0,"turn_index":1,"player":0,"scores_before":[0,0],
  "consecutive_zeros_before":0,"board_before":["".join(line) for line in board],
  "acting_rack_before":list("AENORST"),"rack_sizes_before":[7,7],"bag_count_before":85}
 lex=get_cached_lexicon(default_lexicon_path())
 first=m.prepare_root(row,lex); second=m.prepare_root(row,lex)
 assert first["support_size"] in (12,13)
 assert first["champion_index"]<first["support_size"]
 assert m.move_identity(first["champion_action"])==m.move_identity(second["champion_action"])
 assert first["support_size"]==second["support_size"]
 assert sum(first["view"].unseen.values())==85+7
