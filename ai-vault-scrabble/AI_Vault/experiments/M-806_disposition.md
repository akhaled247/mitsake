# M806 disposition: native result arity mismatch

**Status:** invalid harness run; no mechanism or strength inference. No official seed was reserved.

## What happened

M806 captured the preregistered eight reachable bag-empty positions (four in each rack-total band) and passed preflight, public rack multiset checks, and the Rust common-depth parity/interruption unit test. On the first paired position, the default control returned and the treatment called the native evaluator, but the runner expected seven return values from `evaluate_bounded_peg_endgame_root_candidates_broad_screen`; the bound API returns six. Python raised during tuple unpacking, before persisting the treatment record. The run stopped immediately. Do not recover or rerun the first treatment from its exposed position.

This is a harness/API schema defect. The source freeze, position cohort, partial progress journal, and error artifact are preserved. No usable treatment outcomes were persisted and none were analyzed.

## Follow-up and reproduction

M807 repairs the tuple arity and uses a fresh local seed block. M806 local seeds 8060101-8060116 are retired; no position from its frozen cohort will be reused. Reproduce the preflight with `mitsake/.venv/Scripts/python.exe mitsake/scripts/m806_bagless_horizon_endgame.py --preflight`. The invalid collection command was `mitsake/.venv/Scripts/python.exe mitsake/scripts/m806_bagless_horizon_endgame.py`.
