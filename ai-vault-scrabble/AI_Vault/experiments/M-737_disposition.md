# M737 disposition: batched move policy failed local deadline feasibility

**Date:** 2026-11-19. **Status:** disposed before competitive evaluation.

## Result

The registered opt-in 12-action common-world diagnostic policy did not pass the local decision cap in three independently frozen, one-shot attempts. The first candidate (up to 32 worlds with adaptive batches) exceeded 1,200ms at 1,735.932ms on seed 7370001. Amendment 01 fixed exactly one 8-world batch; that exceeded the cap at 1,637.571ms on seed 7370101. Amendment 02 fixed one 4-world batch; it exceeded the cap at 1,550.650ms on seed 7370201. Each frame is fully retired; no retries.

An open-center synthetic performance probe measured the 12x4 native evaluation at 493.8ms and total candidate preparation plus evaluation at 687.7ms. It did not predict late-game fixture latency. The modest timing change between distinct 8-world and 4-world fixture roots shows that world count alone does not explain the overrun. State-dependent legal response generation, candidate costs, or other fixed work remain plausible contributors; no root timing decomposition was persisted, so this causal diagnosis is provisional.

All three workers reached an eligible decision and failed before persisting fixture result JSON. No game scores, action values, regret values, or strength outcomes were retained. The independent audit verifies reservation checksums and frozen-input preflight at worker launch; older source hashes differ now because later amendments superseded those implementations. v03 frozen inputs still match. See `M-737_integrity_audit.json`, three per-version disposition JSON files, worker logs, and `M-737_tier1_validation_v03.json`.

## Scientific conclusion

The operational feasibility premise for the tested 12-action batched implementation is falsified under the registered 1,200ms cap on this runtime. The strength hypothesis is **unadjudicated**: no Macondo comparison ran and there is no playing-strength inference. The 4-world synthetic probe is not representative evidence. The candidate remains opt-in; champion, defaults, official ladder, and Macondo rung criteria are unchanged. No Macondo seeds were used; next fresh target seed remains 20296938.

The mechanism should not be retried by reducing world count alone. A future search-family candidate would need bounded incremental evaluation or a materially cheaper state-dependent reply representation, followed by a new preregistration and frozen fixture. M737 Search-structure streak=2.

## Reproduction and seed disposition

- Tier 1: from `mitsake`, run `.venv\Scripts\python.exe -m pytest tests/test_m737_agent.py tests/test_m736_batch_evaluator.py -q` (5 passed); `py_compile` passed.
- v01/v02/v03 fixture invocations and worker state are preserved under `experiments/worker-state/`; each is one-shot and must not be rerun.
- Retired local frames: 7370001-7370016, 7370101-7370120, 7370201-7370220. No Macondo target frame was reserved.
- Current global champion remains `champion-guarded-legacy-depth1`.

## Next route

The post-disposition three-family slate selects M738 Belief-state inference: test a cached, action-conditioned rack-particle update that reuses public action features and avoids regenerating a complete response frontier for every hypothesis. M704 supplies held-out evidence that action likelihood can carry signal (+0.37708 nats/play); M729's joint rack/profile inference missed its warmed latency gate repeatedly (~2.93-3.00s), so M738 must preregister exact small-state parity and a hard warmed-runtime gate before any strength test. No M704/M729 outcomes or M735 roots are training data. M738 has no seeds reserved and is not yet in implementation.


## Route correction 01

The initial M738 Belief-state selection was withdrawn before preregistration or seed use after auditing M697, M705, and M727. The 2.93-3.00s posterior latency failures were M697, not M729; M705 found the profile-map rack-posterior package inconclusive and worse than its uniform guard; M727 independently missed its 500ms warmed gate. See `M-737_post_disposition_three_family_slate.md` Selection correction 01. M738 is now selected as quality-diversity adversarial root discovery in the Root candidate-generation family; exact finite-horizon observation-consistent regret will be compared with descriptor-matched controls on fresh legal states.
