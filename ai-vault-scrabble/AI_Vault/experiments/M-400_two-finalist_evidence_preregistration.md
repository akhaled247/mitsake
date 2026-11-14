# M-400 ? fresh two-finalist paired evidence test

## Hypothesis

M-398's six-world, three-challenger gate selected no challenger on 34 completed reused roots. M-400 tests on independent fresh roots whether spending the same 96 discovery calls on one screened challenger and 12 shared finalist worlds yields a useful displacement decision. Prediction: gated protected regret improves by at least 2 points over unconditional selection, with a root-bootstrap 95% upper endpoint below zero.

## Design

Use the verified `mitsake/.venv` interpreter and reserve fresh M-357 `macondo-simming` seeds `20267020?20267059` for 40 balanced-seat public-position observations. Use the validated process-tree watchdog: 1,200s/game, 5s kill/reap, 14,400s total; no retries or replacements. M-310 must pass all 40 before root extraction.

Each policy has exactly 96 discovery evaluations: 12 core moves ? 4 worlds (48), eight challengers ? 3 worlds (24), then the incumbent and top scout challenger ? 12 common worlds each (24). Static choice selects the higher final mean. Gated choice retains the incumbent unless the challenger-minus-incumbent paired lower bound `mean ? 3.106 ? sd/?12` is positive. Both selectors share all observations. Compare with narrow12 paired sequential on the same 64-world holdout over 48 candidates.

Primary: gated minus static holdout regret; signal requires mean ? ?2 and root-bootstrap 95% upper endpoint < 0 (10,000 resamples, seed 4000001). Require 30 complete roots. Root timeout 120s, kill/reap ?5s, aggregate 7,200s, no retries. Gated versus narrow12 is descriptive.

## Falsification and limits

The signal rule fails, fewer than 30 roots complete, or any correctness, exact-budget, source-integrity, RNG-separation or privacy check fails. The t threshold assumes approximate normality and independent paired differences across 12 worlds; it is a heuristic, not a formal Scrabble guarantee. This experiment is move-regret evidence, not strength or promotion evidence. Use new roots and the unchanged Macondo court for strength claims.

## Data boundary and freeze

The method may read only the public M-400 trace and M-310 integrity audit. Panel outcomes, scores, winners, hidden racks, future draws and prior M-397/M-398 per-root returns are excluded. Freeze collection and algorithm artifacts before collection; freeze the trace/audit and analysis hashes before evaluator calls.
