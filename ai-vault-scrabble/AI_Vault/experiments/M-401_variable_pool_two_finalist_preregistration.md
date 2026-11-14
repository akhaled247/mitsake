# M-401 ? fresh two-finalist gate with variable candidate pool

## Hypothesis

M-400 was invalid because one eligible position had only 32 legal candidates while the protocol required exactly 48. A post-failure candidate-generation-only audit confirmed parity and the narrow12 prefix. M-401 tests the same registered two-finalist allocation on fresh roots while defining each finite candidate universe by the actual ranked pool size N, from 20 through 48.

The primary prediction is that paired-gated protected regret is at least 2 points lower than unconditional protected selection, with the root-bootstrap 95% upper endpoint below zero. The policy retains the 96-call discovery schedule: 12 core ? 4 worlds, eight challengers ? 3 worlds, and incumbent plus one screened challenger ? 12 shared worlds.

## Collection and integrity

Use the verified `mitsake/.venv` interpreter for collection, audit, and analysis. Reserve fresh balanced-seat M-357 `macondo-simming` seeds `20267060?20267099` for 40 public-position observations. The process-tree watchdog allows 1,200 seconds per game, 5 seconds to kill/reap, and 14,400 seconds total. No retries or replacements. M-310 must pass all 40 games before root extraction.

Select the earliest eligible bag-positive full-rack root per game by the frozen M-377 rule. Rank up to 48 legal candidates. If fewer than 20 exist, mark the root ineligible before evaluator calls and record the count; require at least 30 analyzed roots. For N in 20?48, all selectors and the finite oracle use the same N candidates and same 64 holdout worlds. Holdout cost is 64N calls per root.

## Arms and decision rule

Compare narrow12 paired sequential (96 discovery calls), unconditional protected final-mean selection, and a paired-gated protected selector sharing its observations. Protected discovery uses 12 core candidates ? 4 worlds (48), eight challengers ? 3 worlds (24), then incumbent and top scout challenger ? 12 common worlds each (24): 96 calls. Static choice selects the higher 12-world mean. Gated choice displaces the incumbent only when `mean(challenger?incumbent) ? 3.106 ? sd/?12 > 0`. The 3.106 threshold is the one-sided t11 0.995 quantile; approximate normality and independent world-level paired differences are assumed. This is a development heuristic.

Primary: gated minus unconditional protected holdout regret, averaged over roots; 10,000 root-bootstrap resamples, seed 4010001. Signal requires mean ? ?2 and 95% upper endpoint < 0. Gated versus narrow12 is descriptive. Per-root timeout 120 seconds, reap ?5 seconds, total analysis cap 7,200 seconds, no retries.

## Falsification and limits

Any M-310 failure, native/Python parity or legality error, invalid RNG separation, incorrect `192 + 64N` accounting, nonfinite value, or worker-reaping failure invalidates the analysis. Fewer than 30 completed eligible roots is inconclusive. Results are move-regret evidence only; no strength, default, champion, or promotion claim.

The analysis may read only the public M-401 trace and M-310 integrity audit. Panel outcomes, scores, winners, hidden racks, future draws, and prior per-root returns are excluded. Freeze collection/code before panel execution and final trace/audit hashes before evaluator calls.
