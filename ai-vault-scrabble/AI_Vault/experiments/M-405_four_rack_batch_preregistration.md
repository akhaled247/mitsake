# M-405 preregistration: four-rack bounded posterior batches

## Motivation and hypothesis

M-404's one-rack batches obeyed the 500ms cutoff to within one batch (maximum 663ms) and prevented the M-403 state-3 10s failure. But repeated native calls made every treatment fall back; ordinary-state treatment updates cost ~504–509ms while the fixed 64-rack batch cost 106–232ms.

**H1:** using four-rack native batches under the same 500ms cutoff reduces call overhead enough for ordinary states to complete all 64 particles and retain posterior information, while a high-cost state stops within 1,000ms and discards incomplete weights. This is a batching-granularity feasibility test, not a strength experiment.

## Frozen comparison

- **Control:** existing unbounded `observed_play_softmax_posterior`, 64 particles, tau=3, one native batch.
- **Treatment:** new opt-in four-rack-batch model, same likelihood, public transition, 64-particle ceiling, RNG derivation, 500ms cutoff; stop before another batch once cutoff is reached; discard incomplete posterior to uniform.
- Search settings, states, interleaving, 25 paired repetitions, seeds, deadline, reserve, and excluded warm-ups are exactly M-404. No new game seeds. M-403/M-404 states are reused for development only; their outputs are not independent confirmation.

## Correctness and decision gates

Before timing, focused tests must verify exact fixed-64 posterior output parity with sufficient budget using four-rack batches, public rack consistency, and zero-budget fallback. Keep the one-rack M-404 mode and unbounded model unchanged; no default change.

Require 25 complete pairs, no retries/replacements, finite timings, and each treatment either completing all 64 particles or returning an explicit `inference_budget_exhausted` fallback with no partial weights. Record the same numeric-only timing and search counters as M-404.

H1's efficiency prediction passes only if at least 4/5 repetitions complete all 64 particles on each of states 0, 1, 2, and 4, with ordinary-state median posterior time no more than 100ms above the fixed control. Its containment prediction passes only if state 3 has no update above 1,000ms and all incomplete results fall back. Report all per-state values and a descriptive five-state bootstrap (10,000, seed `4050001`). No strength inference.

If the efficiency prediction fails, stop this line; investigate a non-enumerative/approximate likelihood or abandon the posterior path. If both gates pass, preregister a separate fresh M-310 audited paired screen before any strength claim. Do not test strength on these development states or promote a candidate here.

## Reproduction and provenance

Freeze this preregistration, runner, production implementation, tests, native extension, lexicon, M-403 public trace/audit, and M-404/M-403 baseline artifacts before timing. Save incremental pair progress and a SHA-256 analysis manifest. No Macondo source is copied.
