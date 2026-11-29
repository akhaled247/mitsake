# M871 v01 pretest results: replay test invocation defect

**Status:** stopped before any registered game seed; no algorithm outcome.

- All 19 v01 source hashes matched before tests.
- Focused suite: **6 passed, 1 failed in 2.61s** (pytest invocation elapsed 8.66s). Failure: the deterministic replay test passed six arguments to `_play_program`, whose frozen signature accepts five. The error occurred before a game/replay call; no registered M871 game seed ran and no output directory was created.
- This is a focused-test harness defect, not a policy or source-coverage result. Preserve v01 source/test/failure. The preregistration requires retiring the full registered range on any focused-test failure; therefore retire **8711001-8711160**, including all unused labels. Do not rerun or repair v01 under those labels.
- Next continuation: record a pre-execution correctness amendment, correct only the test invocation, audit a wholly fresh seed block, freeze v02 and its source hashes, then run tests once. The playing hypothesis, programs, archive, gates, and 256-game cap remain unchanged. No strength claim/default/champion change.
