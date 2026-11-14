# M461: Preserve the baseline-first root action

## Hypothesis

M458 showed that two-ply root ordering can reduce nodes but create severe regressions. M459's fixed displacement and M460's shallow trigger failed to retain gains while controlling the tail. M461 tests whether those regressions arise partly from displacing the baseline-first action, which establishes the initial root alpha/beta bound. Keep that action fixed in slot one, then two-ply-order only the next K actor-favorable immediate-score actions; append every other legal action in baseline order. Compare K=8 and K=32.

## Data and procedure

- Use the same 36 audited M458 development positions across 18 groups, explicitly as development diagnosis only.
- Compare baseline mode 0 and baseline-first-preserving modes 11 (K=8) and 12 (K=32), alternating arm order by row with fresh solver state.
- Require legal moves and exact utility parity on every position.
- Report node/time geometric ratios, group macro ratios, and worst position/group regression.
- Development gate per candidate: wall GM <=0.90, at least 60% of groups faster, and no group macro wall ratio >2.0. A pass only justifies a fresh, preregistered confirmation cohort.
- Analysis cap: 1,200 seconds. No promotion/default change.

## Falsification

If preserving the first action does not reduce the adverse tail while retaining overall runtime gains, reject this recombination. Do not tune K or ordering thresholds on these positions. Any legality or utility mismatch invalidates the implementation.

## Reproduction

Freeze this registration, M458 public audit/results/traces/manifests, analyzer, Rust/Python source, compiled native extension, runtime, and NWL23. Verify frozen hashes before analysis.
