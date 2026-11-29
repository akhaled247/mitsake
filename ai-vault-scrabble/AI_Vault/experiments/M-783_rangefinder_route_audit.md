# M783 route audit: RangeFinder posterior screen not advanced

**Date:** 2026-11-20. **Classification:** source/evidence audit; no preregistration, implementation, seed reservation, or new performance result.

## Audit question

Does the proposed fresh full-rack posterior predictive diagnostic test a materially new mechanism, given the current owner directive and existing Mitsake/Macondo evidence?

## Findings

- M782 compared Mitsake M752 against `SIMMING_BOT`; its opponent did not run inference (`HasInfer` is false for that bot). Thus M782 cannot attribute the loss to, or against, RangeFinder.
- Mitsake already has full-rack and persistent posterior code in `opponent_belief.py`. `update_rack_posterior` reconstructs public action and draw transitions, samples candidate racks, and uses static-equity choice likelihoods or an opt-in hard support filter. This is an integration/evidence gap, not a missing implementation.
- Macondo's v0.13.9 RangeFinder is a distinct, much more expensive model: it ranks candidate-rack actions using 10-ply mini-simulation win probabilities, softmaxes their log-odds (default tau 0.05), and uses exact prior mass, imputation, and refinement. Defaults are 200 mini-sim iterations per candidate; fixed inference budgets count candidate leaves. GPL-3.0 provenance and source hashes are in `../references/M-782_macondo-rangefinder-source-audit.md`.
- This exact Macondo method was already exercised in history-backed studies. M539 found positive true-leave lift in 3/5 opened states at budget 10 but exceeded the 3-second decision context in every state. M545's 5/5 positive discovery result did not replicate: M548 had 5/9 positive and failed its registered 70% gate. M550 found increased inference improved paired lift in only 5/9 states; M551 found substantial seed instability and failed its ensemble gate.
- The downstream tactical value also failed twice: M552 and fresh M553 each favored the RangeFinder-guided move on only 2/9 states under the registered immediate-reply proxy (mean deltas -17.67 and -25.78). These are not whole-game strength results, but they make a predictive-only replication insufficient to address the known problem.
- Other relevant Mitsake studies: M402's action-conditioned posterior screen failed strength/compute gates; M528's rack-composition calibration worsened Brier by 7.12%; M629's one-tile cohort was infeasible; M739's pooled conditional-choice predictor failed held-out log score. None individually falsifies all Bayesian inference.

## Decision

**Do not preregister or run the proposed M783 fresh predictive screen unchanged.** It would repeat a known mechanism and stop before the unresolved decision-value and cost failure. This is a research-priority no-go, not a new scientific falsification of hidden-rack inference. No seed was consumed; next official seed remains **20297436**. Any future inference candidate must specify a causal change that addresses both the unstable posterior signal and the failed tactical-value evidence, and must fit the owner directive's strength-versus-total-thinking-time objective.

The M782 checkpoint's characterization of M739 and M629 as the only adjacent work was incomplete. The route is corrected to a fresh re-ranking of the remaining integration gaps against archived evidence before choosing the next substantive candidate. Champion and production defaults are unchanged.

## Reproduction / sources inspected

- Pinned module: `github.com/domino14/macondo@v0.13.9`, dependency commit `8a2a24b89445e52162b37ff850e2c1f944fca797`.
- Relevant Mitsake source: `mitsake/scrabble_engine/opponent_belief.py`, `_move_likelihood`, `_move_likelihood_batch`, `update_rack_posterior`.
- Prior experiments: M402, M528, M539-M553, M629, M739; exact results and limitations remain in their original immutable records.
- M782's one-shot aggregate was not rerun or modified.
