# M-404 preregistration: bounded softmax posterior updates

## Motivation and hypothesis

M-403 found a treatment posterior update taking 9.69–10.51s on the same public transition in all five repetitions, consuming the 6s decision budget before search began. Four other states had posterior medians of 105–234ms. The current normalized all-legal softmax path evaluates all 64 particles in one native batch and has no wall-clock cutoff.

**H1:** splitting the same 64-particle update into one-particle batches and enforcing a 500ms inference budget prevents catastrophic posterior work. If all 64 particles finish, the returned distribution must equal the unbounded fixed-64 result for the same seed. If time expires before all particles finish, discard the incomplete posterior and return the existing uniform fallback. The algorithm trades posterior use on hard states for a bounded compute cost, without changing the unbounded model or defaults.

This is a development feasibility diagnostic on M-403 positions only. It makes no strength claim and cannot authorize a fresh strength panel or promotion.

## Frozen treatment and comparison

- **Control:** existing `observed_play_softmax_posterior`, 64 particles, tau=3, normalized all-legal action likelihood, one 64-rack native batch.
- **Treatment:** new opt-in `observed_play_softmax_budgeted_posterior`, same particle budget, tau, likelihood, RNG derivation and public transition; one-rack batches; stop before starting another batch once elapsed posterior work reaches 0.500s; if any particles remain, discard the partial weights and return uniform fallback with reason `inference_budget_exhausted`.
- Search settings are identical to M-403: NWL23 release extension, equity-score union, 12 requested candidates, 48 trials, depth 2, spread objective, max-score reply, legacy transition/utility, uniform allocator, 6,000ms decision deadline, 250ms reserve, exact threshold 6.
- Use the same five M-403 public transitions, five paired repetitions per state, alternating arm order, common derived search seed, and two excluded warm-ups. No new game seeds; no M-403 pair is reused as a prior treatment result.

## Correctness and validity gates

Before timing:

1. On a deterministic existing posterior fixture and fixed RNG, a sufficiently large budget must return exactly the same posterior rack weights, ESS, processed count, and successful status as the unbounded 64-particle call.
2. A zero budget must return promptly as a fallback with no posterior and an explicit budget-exhausted reason.
3. Every returned posterior rack must match the current opponent rack size and be a sub-multiset of public unseen tiles. Incomplete updates must never expose partial weights.
4. The new mode is opt-in and the existing posterior's output/defaults remain unchanged.

Require all five states and 25 pairs, no retries/replacements, finite nonnegative timings, and no posterior validity/privacy errors. Record full-decision time, posterior time/update/fallback/ESS/particle count, native search time, depth-2 full/fallback calls, cap hits, and deadline overruns. Do not store move identities or scores.

## Analysis and falsification

Primary: treatment posterior time and full-decision time by state, plus treatment-control per-state median delta. Report the share of treatment decisions that completed 64 particles versus fell back. Descriptive state bootstrap (10,000 draws, seed `4040001`); no inferential strength claim.

H1's bounded-compute mechanism fails if any treatment posterior update exceeds 1,000ms, if the update violates the frozen 500ms budget by more than one single-rack batch duration, or if incomplete weights escape fallback. H1's practical value is not supported if the high-cost state does not produce an explicit fallback, if ordinary-state median posterior cost rises by more than 100ms versus the existing fixed-64 path, or if full-decision median time is not lower on the high-cost state. Any validity failure stops interpretation.

If correctness and compute feasibility pass, preregister a separate fresh-cohort M-310 audited paired screen with held-out seeds before making any strength claim. M-403 states remain development-only. No production default, champion, evaluation threshold, or EX-182 court change is allowed here.

## Reproduction and provenance

Freeze this preregistration, new model implementation, focused tests, native extension, lexicon, M-403 selected public trace/audit and baseline artifacts before timing. Source/input hashes and all 25 incremental pair records belong in the M-404 analysis manifest. M-403's report and source list the derivation and original trace/audit hashes. No Macondo source is copied.
