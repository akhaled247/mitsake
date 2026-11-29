from scripts.m838_ismcts_toy import GameSpec, exact_shared_values, run_search


def test_exact_shared_policy_values_expose_strategy_fusion_witness():
    balanced = GameSpec("balanced", 0.5, False)
    skewed = GameSpec("skewed", 0.75, False)
    revealed = GameSpec("revealed", 0.5, True)
    assert exact_shared_values(balanced) == {"EXIT": 0.25, "CONTINUE": 0.0}
    assert exact_shared_values(skewed) == {"EXIT": 0.25, "CONTINUE": 0.5}
    assert exact_shared_values(revealed) == {"EXIT": 0.25, "CONTINUE": 1.0}


def test_ismcts_shares_ambiguous_guess_node_and_determinization_splits_it():
    spec = GameSpec("balanced", 0.5, False)
    shared = run_search(spec, seed=81701, simulations=2000)
    fused = run_search(spec, seed=81701, simulations=2000, determinize=True)
    assert shared["information_node_keys"] == [["guess", None]]
    assert len(fused["information_node_keys"]) == 2
    assert shared["finite"] and fused["finite"]


def test_search_seed_replays_exactly():
    spec = GameSpec("revealed", 0.5, True)
    assert run_search(spec, seed=81802, simulations=1000) == run_search(
        spec, seed=81802, simulations=1000
    )
