# M-409 preregistration: deadline-saturating root search

## Motivation and hypothesis

M-408 found that M-407 treatment used 32.10s less native search time overall despite adding 11.84s posterior work. The treatment made slightly more full depth-2 trials in three additional decisions, while depth-1 fallbacks and cap hits were lower. Public low-bag turns account descriptively for most of the wall-time gap; arm trajectories differ, so no causal claim follows.

**H1:** the fixed 48-trial ceiling can terminate root search before its available decision-clock budget is used. Raising only the maximum requested trials to 4,096 while retaining the existing six-second search/deadline caps will increase work on uncapped positions and stop on the same native deadline without material overrun. If true, a later candidate can allocate equal wall-clock budgets to posterior inference and search more consistently.

## Frozen diagnostic

- Use five eligible `search` public states, one from each M-407 control game, selected by the earliest turn index >=2 with a reconstructable public view. Use only M-407 control trace and its passing M-310 audit; no panel outcomes, hidden racks or scores. If fewer than five valid public states exist, stop without substitution.
- **Control:** `SearchAgent` with 48 requested trials.
- **Treatment:** identical search configuration and state with only `SearchAgent(trials=4096)` instead of 48; the existing 6,000ms decision deadline, 250ms reserve and 6,000ms rollout cap remain active. The engine's native deadline must stop work. This is a diagnostic constructor setting, not a new production feature flag.
- Both arms use uniform rack sampling and the same seed per paired state/repetition. Five repetitions/state; alternate arm order. Two excluded warm-ups. No new game seeds; all five states are development-only.
- Same remaining M-403/M-406 search settings: 12 equity-score-union candidates, depth 2, spread objective, max-score reply, legacy transition/utility, uniform allocator, exact threshold 6.

## Correctness and measurements

Before timing, verify the diagnostic runner constructs paired agents with identical settings except for the preregistered `trials` value. For every decision, require a returned legal move, finite nonnegative timings, deterministic root-candidate count/hash parity, and no exceptions. Do not persist move identities, scores or evaluations.

Record full-decision/native/root-movegen time, requested/effective trial ceiling, completed full and depth-1 fallback calls, depth-2 cap hit, effective cap, and deadline overrun. Require 25 complete pairs, no retries/replacements, and public audit provenance.

**Mechanism gate:** on at least 3/5 states, saturation must increase median full depth-2 work by >=20% over fixed-48; treatment must hit its time cap in >=80% of all decisions; p90 decision overrun must be <=250ms; no correctness failures. Report state-level results and descriptive bootstrap only. Failure indicates this path does not usefully saturate the current clock under these settings; do not proceed to strength testing or retune the ceiling on these positions.

M-409 is compute/search-control feasibility only. It makes no move-quality, strength, opponent or promotion claim. If it passes, preregister a separate fresh-seed screen in which control and treatment use the same six-second maximum and identical deadline-saturation policy, and the native-budgeted posterior remains opt-in. Preserve M-407's no-go and the unchanged +/-5% screen gate.

## Provenance

Freeze preregistration, runner, Python implementation/tests, M-407 public control trace/audit and M-408 report before timing. Preserve pair progress, raw numeric results and hashes. Do not alter M-407 seed use, gates, defaults or EX-182.

## Runner correction before measured pairs

The first runner invocation completed state selection and wrote its manifest, then stalled while independently regenerating the complete Python legal-play list after an excluded control warm-up. It produced no measured pairs. That warm-up is excluded and preserved in the failed-attempt note. The runner now checks the returned move against the already preflighted native-ranked legal root set; it does not run a second unbounded Python move generation. This changes validation cost only, not either search arm. The original partial progress file is retained.

A second pre-measurement invocation exposed a JSON-manifest serialization error for the in-memory legal root objects. It failed before any warm-up or measured search. The runner now excludes those objects from persisted metadata; a second partial manifest is retained, and the corrected run uses a new output path.

## Native deadline defect and bounded fix

The corrected runner's excluded 4,096-trial warm-up remained inside the native call for over 20 seconds. Rust source inspection identified the cause: the legacy `depth2_allocator="uniform"`, `trial_rebalance_top_k=0` loop did not check `cap_reached` before or after candidate evaluations, unlike neighboring allocator branches. Thus the original ceiling-only hypothesis is not testable as registered on the current implementation. M-409 now tests a minimal guard in that loop: check the existing cap before each candidate trial and exit the labeled loop if reached. This changes no default trial ceiling or candidate/evaluation policy; it restores the configured deadline for this branch. The pre-fix attempt and timed-out treatment are retained, and post-fix measurement uses a new output path and a rebuilt native extension.
