# M520 information-set root-action diagnostic results

**Status:** `NO_ROOT_ACTION_REVERSAL_IN_FROZEN_FIXTURE`. This reduced deterministic fixture is not a strength estimate.

- Legal root actions: 20; hidden root-refill worlds: 24 (uniform exact enumeration).
- Native/Python per-reply world-value comparisons: 1176, tolerance 1e-09.
- Information-set policy best root move: `8,9,A,0;9,9,R,0` (7.000000).
- Clairvoyant policy best root move: `8,9,A,0;9,9,R,0` (7.000000).
- Root-action ranking reversal: False. Runtime: 0.792s.

Full reply/world/action values are in `M-520_root_action_oracle.json`. The opponent response is fixed across the root's hidden refill worlds; the clairvoyant comparator is privileged and diagnostic only. No production behavior or benchmark criteria changed.

**M520 fixture-sensitivity note:** All 24 residual tile orders produced identical root counter values across every reply/action in this board. Thus the clairvoyant and information-set evaluators were mathematically identical here. The preregistered root-action reversal gate failed for lack of informative hidden-world variation. Do not generalize. Focused verification from `mitsake/`: `$env:PYTHONPATH='.'; .\.venv\Scripts\python.exe -m pytest tests\test_counter_search.py -q -k 'native_expected_reply_values_match_fixed_world_exhaustive_reference or expected_counter_search_agent_returns_legal_move'` (4 passed).
