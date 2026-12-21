from scripts import m960_m752_16vs4_broader_cohort_profile as m960


def test_fixture_seeds_are_twenty_and_disjoint_from_m752():
    assert len(m960.FIXTURE_SEEDS) == 20
    assert m960.FIXTURE_SEEDS == tuple(range(96000101, 96000121))
    assert set(m960.FIXTURE_SEEDS).isdisjoint(range(7520001, 7520005))
    assert set(m960.FIXTURE_SEEDS).isdisjoint(range(91700101, 91700113))
    assert 20299175 not in m960.FIXTURE_SEEDS
    assert m960.seed_exclusion_errors() == []


def test_cli_refuses_without_flags():
    assert m960.main([]) == 2


def test_cli_refuses_execute_when_validate_only_also_set():
    assert m960.main(["--validate-only", "--execute"]) == 2


def test_validate_only_does_not_call_choose(monkeypatch):
    calls: list[str] = []

    def boom(*_args, **_kwargs):
        calls.append("choose")
        raise AssertionError("choose must not run during validate-only")

    monkeypatch.setattr("scrabble_engine.agents.SearchAgent.choose", boom)
    monkeypatch.setattr("scrabble_engine.agents.GreedyAgent.choose", boom)
    payload = m960.validate_only()
    assert calls == []
    assert payload["validate_only"] is True
    assert payload["choose_invoked"] is False
    assert payload["wrote_artifacts"] is False
    assert payload["official_seed_20299175_used"] is False
    assert not m960.JSONL_OUT.exists() or payload["wrote_artifacts"] is False
