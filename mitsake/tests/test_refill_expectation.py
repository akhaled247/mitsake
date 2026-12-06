from itertools import combinations
from math import fsum
import pytest
from scrabble_engine.refill_expectation import exact_refill_expectation


def test_matches_physical_tile_enumeration_with_duplicates_and_blanks():
    pool = ['A', 'A', 'E', 'S', '?']
    def value(rack):
        # Nonadditive rack value catches incorrect independent draws/weights.
        return 13 * rack.count('?') + 7 * (rack.count('A') == 2) - 3 * rack.count('E') ** 2
    physical = [value(tuple(sorted(('T',) + draw))) for draw in combinations(pool, 3)]
    result = exact_refill_expectation(('T',), {'A':2,'E':1,'S':1,'?':1}, 3, value)
    assert result.complete
    assert result.value == pytest.approx(fsum(physical) / len(physical))
    assert result.outcomes < len(physical)


def test_cap_returns_no_partial_value_and_never_calls_model():
    def forbidden(_):
        raise AssertionError('incomplete distribution must not be evaluated')
    result = exact_refill_expectation((), {'A':2,'E':2,'S':2}, 2, forbidden, max_outcomes=2)
    assert not result.complete
    assert result.value is None


def test_exchange_does_not_put_returned_tiles_in_draw_pool():
    # Exchanging a Q from QAAAAAA: Q stays unavailable until after the draw.
    result = exact_refill_expectation(('A',)*6, {'E':2,'S':1}, 1, lambda rack: rack.count('Q'))
    assert result.complete and result.value == 0


def test_zero_draw_and_entire_pool_have_one_outcome():
    for kept,pool,draw,expected in [(('T',),{},0,('T',)), ((),{'A':2,'?':1},3,('?','A','A'))]:
        seen = []
        result = exact_refill_expectation(kept,pool,draw,lambda rack: seen.append(rack) or 4)
        assert result.complete and result.outcomes == 1 and result.value == 4
        assert seen == [expected]


@pytest.mark.parametrize('pool,draw', [({'A':-1},0), ({'A':1},2), ({'a':1},1)])
def test_rejects_invalid_draw_distributions(pool, draw):
    with pytest.raises(ValueError):
        exact_refill_expectation((),pool,draw,lambda _:0)
