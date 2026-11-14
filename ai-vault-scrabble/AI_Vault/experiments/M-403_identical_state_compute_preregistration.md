# M-403 preregistration: identical-state posterior compute diagnosis

## Purpose and hypothesis

M-402's five-game screen passed M-310 but missed the non-crushing and +/-5% compute-match gates. Its arm-level mean decision time was lower for treatment despite an added posterior update, so distinct game trajectories and runtime variation prevent a clean estimate of the posterior's incremental cost.

M-403 is a mechanism/timing diagnostic only. **H1:** on identical held public Scrabble states, the batched normalized rack posterior adds a measurable amount of full-decision wall time and/or displaces depth-2 work within the same 6,000ms deadline. This run can establish paired cost decomposition, not strength, action quality, or promotion eligibility.

## Frozen input and state selection

Use only the M-402 control-arm public trace `M-402_control_screen_20267100.jsonl` and its passing M-310 audit. Do not use panel outcomes, treatment trace/state, scores as evaluation outcomes, hidden racks, future draws, or any Macondo-private fields. Group trace rows by game and turn. Select the earliest valid `search → macondo-simming play → search` transition from each of the five audited games, one state/game. Reconstruct the previous public view and Mitsake's played move from the prior search event, and reconstruct the current public view and acting rack from the following search event. Require exact public unseen-tile accounting and a legal replay of the observed opponent action through the posterior update; if fewer than five valid states remain, stop and report infeasible without substituting positions.

Input provenance must verify the trace/audit SHA-256 and `integrity_pass=true`, 5/5 valid games, zero exclusions/privacy violations. The public trace itself is the selected source; no panel outcome fields are accessed by the runner.

## Arms and repeated procedure

For each state run five paired repetitions of:

- **Control:** `opponent_rack_model="uniform"`.
- **Treatment:** `opponent_rack_model="observed_play_softmax_posterior"`, 64 public-consistent particles, normalized all-legal-action softmax, tau=3, batched native likelihood.

Both use the same NWL23 release extension, candidate pool `equity_score_union`, 12 candidates, 48 requested trials, depth 2, spread objective, max-score reply, legacy transition/utility, uniform allocator, 6,000ms decision deadline, 250ms reserve, 6,000ms rollout cap, exact threshold 6, and identical derived search seed per state/repetition. Set the treatment's prior view and own previous move from the selected trace transition. Alternate arm order across state/repetition pairs. Use one warm-up per arm on state 1, repetition 0 and exclude those two runs from analysis.

This produces 25 paired repetitions (50 measured full decisions), plus two warm-ups. Apply a 10-minute whole-process cap, no retries, no replacements, and terminate/reap child processes on cap. Freeze script, preregistration, source, native extension, lexicon, input trace/audit hashes before the first timing call.

## Measurements and validity

Persist numeric timings/counters only; no move identity or evaluated return. Per run record full decision wall time, posterior sampling seconds/update/fallback/ESS/particle count, root move-generation time, native search-call time, full depth-2 calls, depth-1 fallback calls, cap hit, deadline overrun, and legal root count/hash equality across arms. Require all five selected states, all 25 paired repetitions, finite nonnegative timing, same ordered root IDs within each pair, correct model configuration, no runtime errors, and posterior update success on each selected transition. A failed pair is an analysis error; no replacement/retry. If any validity gate fails, report descriptive timing only and do not compute the primary summary.

**Primary:** per-state median of the five paired treatment-minus-control full-decision times; report all five state medians, their mean/median, and a descriptive game-cluster bootstrap 95% interval (10,000 resamples, seed `4030001`). **Secondary:** paired differences for posterior time, native search time, full/fallback calls, cap hits and deadline overruns. This interval is diagnostic, not a confirmatory strength claim.

## Falsification and decision

H1's added-cost component is falsified if the paired treatment full-decision difference is nonpositive on all five states and treatment does not reduce completed search work or increase deadline overruns. If posterior overhead is positive but small relative to between-state/runtime spread, M-402's compute mismatch is not attributable to posterior cost alone. If treatment cost or displaced search work is substantial, retain the model as opt-in and investigate a different compute/decision integration before any new panel. M-403 cannot authorize a confirm, change the +/-5% gate, change the 6,000ms budget, or change defaults.

## Reproduction lineage

M-402's fresh screen and non-go are documented in `M-402_batched_softmax_fresh_screen_results.md`; the source-transfer hypotheses and Macondo v0.13.8 notes are in `M-402_paradigm_shift_notes.md`. The selection/reconstruction procedure follows the public-state helpers used by M-316/M-312; no source code is copied from Macondo.

## Preregistered execution amendment (before measured pairs)

The first runner invocation failed immediately after its excluded control warm-up because it expected `SearchStats.depth2_candidate_root_ids` to be populated with the uniform allocator. That telemetry field is not populated in this allocator mode. The attempt contains only a manifest and the consumed warm-up; it has zero `pair_complete` records and no measured decision data. This is a runner/telemetry failure, not an algorithm result.

The runner will now create the ordered legal-root count and ID hash from `native_rank_search_candidates` during state selection, before any timed calls. Both arms use the same frozen state, candidate pool and native ranker; the metadata is recorded once per paired state, and the runner no longer relies on the allocator-specific optional stats field. The preregistered candidate pool is `equity_score_union` with request `candidates=12`; returned candidate count may exceed 12, as permitted by the existing pool implementation. No move IDs are persisted. No evaluator/search calls occur during this metadata preflight.

The consumed control warm-up remains excluded. Resume using a new output filename and pass the original failed output through `--failed-attempt`; the runner validates that its progress file has exactly one manifest matching the frozen trace/audit hashes and skips repeating the control warm-up. It will run the still-unconsumed treatment warm-up, then all 25 original paired measurements with no retries or substitutions. The two warm-ups are therefore one prior excluded control warm-up plus one resumed excluded treatment warm-up. The five states, repetitions, seed derivation, primary metric, decision limits and all gates are unchanged. This amendment was made before any measured pair and before any treatment warm-up.
