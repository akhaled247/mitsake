# EX-281: wide-GADDAG observed-play posterior screen

**Registered:** 2026-11-07, after M-331's exact parity and speed gates and EX-280's compute mismatch; before EX-281 implementation or panel. **Lane:** exploration only. The EX-182 promotion court remains unchanged.

## Hypothesis

EX-280's 64-particle public-only posterior showed a directionally positive but inconclusive paired spread (+17.6) and failed compute match at +9.90%. M-331 subsequently demonstrated exact all-action/posterior parity and 34.4% faster median native likelihood generation on M-315's frozen states. EX-281 tests whether replacing only the treatment's posterior likelihood generator with the wide-pointer GADDAG moves the same 64-particle posterior within the existing +/-5% decision-compute band, preserving or improving the observed competitive signal.

This does not change the posterior target, temperature, particles, evaluator, search, or opponent. If strength or compute does not improve, the result falsifies the claim that this generator speedup repairs EX-280's ineligible compute comparison on live games.

## Arms and court

- **Treatment:** EX-280 public-only normalized all-legal-action posterior; tau=3; 64 rack particles; M-331 wide-GADDAG native move generator.
- **Control:** EX-280 uniform opponent-rack sampling.
- **Both:** NWL23, Rust, `macondo-simming`, depth 2, 12 root candidates, 48 requested trials, 6,000ms end-to-end deadline, 250ms reserve, `equity_score_union`, spread objective, max-score reply, legacy utility/transition, exact endgame threshold 6, score-sacrifice guard on. All remaining configuration stays at EX-280 values.

The only implementation difference from EX-280 treatment is which exact move generator evaluates rack likelihoods. M-331's full action/score/word parity and probability parity are the correctness oracle. The wide index is opt-in and is initialized from the same filtered NWL23 lexicon used by the native trie.

## Seeds and procedure

Run both five-game arms serially on the paired seed block `20266249-20266253`, following EX-280's seat schedule and runner settings. Each arm has a 2-hour cap. These seeds were reserved in `docs/plan/benchmark-seeds.md` after EX-280 disposition and before this preregistration and code changes. Macondo CGP helper RNG is not explicitly seeded per reply; pairing is by initial Mitsake seed/seat schedule and does not guarantee common opponent randomness.

Report arm and paired mean spread, game-level approximate 95% interval, W-D-L, score rate, mean and per-game search ms/decision (timer includes posterior inference), cap-hit/overrun fractions, completed rollout trials, posterior update count/ESS/fallbacks, inference wall time, and panel wall time. Preserve actual JSON and turn traces for both arms.

## Frozen gates

Correctness/release gates before panel: release maturin build; focused M-331 full-action and exact-likelihood checks; Python/Rust parity; verify treatment loads the wide GADDAG while control does not; preserve default-off behavior. Do not run a strength panel if any gate fails.

Eligible to consider a fresh-seed exploration confirm only if both screens complete, treatment is not crushed under EX-280's rule (mean spread > -40 and score rate > .15), and mean search compute differs from control by no more than +/-5%. A favorable five-game score alone is not evidence of strength. If any gate fails, do not confirm and retire any unused EX-281 seeds; no confirm/guardrail seeds are pre-reserved. No promotion or champion-default change can follow from this screen.

## Falsification and limitations

The compute hypothesis fails if live mean search compute remains outside +/-5%, even if the paired spread is favorable. The strategic hypothesis is not confirmed by five games; a crushed screen is sufficient to stop. If complete and compute-matched but uncertain, decide whether a fresh exploration confirm is worthwhile from per-game outcomes and diagnostics. Do not tune against EX-281 seeds. Formal promotion still requires a separately frozen EX-182 `significant_win` confirm (mean spread >= +8 and 95% CI lower bound >0).

The 34.4% M-331 result was a fixed-position likelihood-generation comparison. It does not guarantee the same percentage reduction in full live decisions, where opponent behavior, posterior fallbacks, and deadline allocation vary. EX-280 is reused only as design/history; its seeds are retired and will not be replayed as evidence.

## Sources

- [M-331 wide-GADDAG results](M-331_wide-gaddag_results.md) and [frozen screen JSON](M-331_wide_gaddag_screen.json).
- [EX-280 screen results](EX-280_batched_normalized_posterior_results.md), which establish the compute mismatch this experiment targets.
- Gordon (1994), [A Faster Scrabble Move Generation Algorithm](https://users.cs.northwestern.edu/~robby/uc-courses/22001-2008-winter/faster-scrabble-gordon.pdf); M-331 independently implemented and measured the relevant representation.
