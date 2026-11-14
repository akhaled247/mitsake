# M-335 preregistration: native depth-2 stage timing

## Question and hypothesis

Which major portion of the ordinary serial depth-2 decision dominates runtime on live midgame states: root legal-play enumeration, candidate ranking, or the remaining search? The prior `root_gen_seconds` label is a Python timer around the entire PyO3 call, and M-334's isolated move enumeration was tens of milliseconds. Hypothesis H335a: legal-play enumeration and candidate ranking together account for less than 20% of full native-call time on most positions; the residual search is the dominant cost. This is a diagnostic hypothesis, not a strength claim.

## Treatment and baseline

Treatment: add two low-overhead `Instant` measurements inside Rust `search_choose_depth2`: (1) legal-play enumeration, including existing parallel-vs-serial branch as configured; (2) candidate ranking through completion of root ordering/truncation. No decisions, ordering, random draws, caps, defaults, or score values may change. Existing external full-call timer is the total. Residual is total minus these non-overlapping measured intervals. Control is the same executable path with diagnostics unconsumed; benchmark repeats use identical inputs and RNG states to establish timing stability.

## Data and budget

Use 20 fresh locally generated NWL23 model-matched midgame states, not any promotion seeds, with 5 repeated calls per state and fixed RNG state. Bound run to 10 minutes. Keep the 6000ms search cap and ordinary serial EX-182 settings; no panel or strength seeds. Report per-state medians and pooled p50/p90 fractions, plus absolute milliseconds. Randomized run order across states; warm-up once and exclude warm-up.

## Metrics and decision

Primary: per-state fraction of complete native-call time spent in move generation and ranking. Secondary: absolute stage time, residual time, repeated-call CV, chosen action parity, and runtime overhead against the pre-instrumentation binary on the same state/RNG corpus.

H335a is supported if residual exceeds 80% of total on at least 16/20 states and instrumentation changes median full-call time by <=2%. Falsify if movegen+ranking exceed 35% on at least 10/20 states. Otherwise classify as mixed/inconclusive. Correctness gate: exact action identity parity on every state/RNG; diagnostics finite, nonnegative, and stage sum <= total plus 2ms measurement tolerance. If timing overhead exceeds 2%, report but do not use stage fractions as representative until instrumentation is reduced.

## Confounds and safeguards

Compilation mode, trie warm-up, OS scheduling, and cap-triggered early exits affect timings. Use release builds, same process and state order randomization, warmup, five repeats, and preserve raw rows. A 6000ms cap may stop work after variable amount; the instrumented stage boundaries still partition actual time. No benchmark threshold or champion default changes. No seed ledger entries are required because no competitive games are run.

## Status

Registered before implementation/results on 2026-11-07. Implementation and artifacts will be linked in the result memo. If this rejects H335a, follow up by instrumenting the dominant substage rather than changing the search algorithm based on guesses.

## Preregistered feasibility amendment (before full measurements)

A one-position feasibility run at nominal cap 250ms took 3.85s for the measured decision (10 full trials); the search cap is checked coarsely and does not bound per-trial latency. At nominal 6000ms the preregistered calls could exceed the 10-minute wall budget substantially. Use the same court/settings and 20 fresh positions but set nominal cap to 250ms. The pilot is feasibility data and excluded from the 20-state result. The previous pre-instrumentation binary is unavailable for a same-corpus baseline; report overhead comparison as unavailable.

The first full run using one warm-up plus five measured repeats was stopped after six positions because observed runtime projected beyond the ten-minute ceiling. No complete-sample outcome was evaluated. Reduce measured repeats to three (plus one warmup) across all 20 states, keeping state/RNG controls, decision logic, metrics, thresholds, and wall ceiling. The harness checkpoints each completed state to the output JSON. This resource-only amendment was recorded before resuming analysis.
