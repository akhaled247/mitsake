# M804 disposition: stop before any search on rack-order assertion

**Status:** invalid diagnostic run; no solver or strength result. **Seeds:** local capture seeds 8040001-8040016 are retired, including the three games used to freeze eight positions. No official seed was reserved.

## What happened

The frozen capture reached its preregistered target: eight bag-empty legal positions, four in each total-rack band (7-10 and 11-14). Before the first bounded or control search, the runner compared the opponent rack lists reconstructed from public tile conservation in their internal order. `game_from_public_view` sorts the reconstructed multiset, while the simulated game's rack retains draw order. The equality assertion therefore failed despite equal tile multisets.

The stop occurred in `public_state_check` before the zero-budget fallback probe and before any decision search. The failure is in the diagnostic's representation check, not in the endgame algorithm or public tile information. Do not read move outcomes from these positions; none were produced. Preserve the frozen M804 preregistration, source freeze and positions unchanged.

## Follow-up

M805 repairs the pre-search check to compare rack tile multisets, not rack ordering, and uses a fresh preregistered local seed block. M804's explicit no-substitution rule is preserved; none of 8040001-8040016 will be reused. Reproduction of the stop: `mitsake/.venv/Scripts/python.exe mitsake/scripts/m804_bagless_endgame_extension.py` from the repository root. The interrupted run left no M804 results artifact.
