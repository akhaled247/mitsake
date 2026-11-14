# M509 preregistration: late-board response-evaluator cost scaling

**Date:** 2026-11-13. **Class:** bounded runtime diagnostic; no value/strength analysis.

## Question

Is M508's late-board timeout caused by the production eight-world evaluator itself, or by the much larger reference workload? Measure native response-evaluation cost on the exact registered M508 public state where its 512-world worker exceeded 203 seconds.

## Frozen state and information boundary

- Reconstruct the public state from deterministic NWL23 Greedy-vs-Greedy game seed **5071004**, player 0, ply 18. This is a public state already identified by M508's runtime failure; the M508 worker produced no estimator values for it.
- Use only the public board, player-0 rack, and combined unseen-tile multiset. Draw one hypothetical opponent rack uniformly from unseen with fixed PRNG seed 5090009 and subtract it to form the residual bag. Never access or serialize the actual opponent rack or bag.
- Construct 256 fixed residual-bag permutations from PRNG seed 5090109. Each workload uses a prefix of the same order list.

## Procedure and metrics

Run the same native fixed-world evaluator on the common 3-reply candidate set at K = 8, 16, 32, 64, 128, 256 worlds, in that order. Each K runs in a separate child process; the supervisor enforces a **240-second total cap**, kills a timed-out worker tree, records completed K values and continues only after successful return. Stop at the first timeout or integrity failure. A successful worker reports only elapsed time, candidate count, selected-index availability, and finite-value status; per-reply values and selected action are discarded and not analyzed.

## Criteria and limits

- Correctness/feasibility: each completed K uses the same candidate identities and the corresponding prefix of the fixed worlds; every returned value is finite and a selected reply exists.
- Production-feasibility signal: K=8 completes within 1 second on this fixed state. This is a single late-board diagnostic, not a general latency guarantee.
- Report runtime scaling and the first failed/timeout K. Do not compute or disclose move values, action quality, or strength. No state substitutions, retries, default changes, champion changes, or promotion claims.
- A pass only shows runtime feasibility on this position. It does not resolve M508's estimator accuracy question; that requires a separate preregistered cohort and a reference budget that completes.

## Reproduction and freeze

Runner: `mitsake/scripts/m509_late_board_cost.py`. Run from `mitsake/` with `PYTHONPATH=.` and the frozen native extension. The output path must not already exist. Freeze the runner and native sources before execution. Keep M508's partial result intact.
