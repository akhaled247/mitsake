# M809 preregistration: include pass in bagless root search

**Status:** registered before M809 implementation. **Class:** action-space correctness and controlled algorithm diagnostic; no strength claim. **Seeds:** none reserved; no competitive panel.

## Motivation

M808 integrated the M807 common-horizon bag-empty root evaluator, but its candidate generator only sends placements. Pass is legal even when plays exist, and can be preferable when tempo, rack penalties, or a forced consecutive-zero ending outweigh immediate score. The Rust continuation already models pass in recursive legal-action generation, yet the restricted root API currently matches plays only. The candidate action space is therefore inconsistent between root and continuation.

## Hypothesis

Encoding pass as the unique empty root key `(horizontal=false, placements=[])` and preserving it through broad-screen pruning will make the opt-in bagless route evaluate pass under the same common completed horizons as placement candidates. For full-width search, returned root values/actions should match independently evaluated candidate continuations. Existing play-only callers and action encodings must remain unchanged.

## Preregistered implementation

- Extend native candidate matching to map the unique empty/non-horizontal key to `Action::Pass`; reject other empty keys.
- Keep root candidates as actions through iteration so pass is applied through the normal transition/invariant path.
- Preserve pass in broad-screen shortlists as a protected action, without protecting arbitrary extra candidates.
- Add pass to the Python bagless candidate list, map the returned key back to `pass_move()`, and retain the current legal-play fallback if no complete horizon is available.
- Do not alter search budget, depth, root-play ranking, config guard, or production defaults.

## Verification and falsification

1. Native correctness test: on a fixed legal bag-empty state, include all legal plays in the candidate vector plus pass; check every candidate validates, full-width root value/action agrees with independent continuation evaluation, and broad-screen treatment retains/evaluates pass at the completed horizon.
2. Python bridge test: verify the encoded pass key is sent and a native-selected pass is returned; verify static fallback still returns a legal placement when search completes no horizon.
3. Run focused Rust/Python tests and release extension build.

The hypothesis fails if pass is rejected, dropped from the shortlist, mapped to the wrong Python action, or changes values/actions for the prior play-only vector. Stop on any tile/state invariant failure. No match outcomes or seed data will be used. This tests action-space support and parity, not whether pass improves competitive outcomes.

## Interpretation and continuation

If correctness passes, retain the route opt-in and preregister a separate equal-compute competitive screen only after a suitable host is available. If parity fails, classify the defect before any strength evaluation. Existing M808 default behavior, champion, seed accounting, and promotion criteria remain unchanged.
