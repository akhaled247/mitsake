# M1451 isolated test-discrimination probes

Baseline in a temporary copy of `mitsake/scrabble_engine`, lexicons, and
`test_m1451_opponent_leave_utility.py` (active checkout untouched):
`PYTHONPATH=<temp>/mitsake` with `MITSAKE_NWL23_KLV2_PATH` pointing at the local
NWL23 KLV2:
`pytest tests/test_m1451_opponent_leave_utility.py -q` -> **6 passed** (exit 0).

Applied mutants in that disposable copy only (restored between probes):

1. Sign mutation in `scrabble_engine/agents.py` `_rollout_trial_value`:
   changed `- opp_leave` to `+ opp_leave` in the new branch. Result: **4 failed,
   2 passed** (exit 1); failures included both explicit no-reply table tests,
   reply-present oracle, and fixture candidate-change test.
2. Accelerator mutation in `scrabble_engine/m1451_opponent_leave.py`:
   replaced native ranker return with empty candidate list. Result: **1 failed,
   5 passed** (exit 1); fixture patched-candidate test failed with IndexError
   when candidate support was emptied.

Both mutations are deterministic and isolated; no active checkout files were
edited. Recorded 2026-12-26 with M1451 pre-freeze source.
