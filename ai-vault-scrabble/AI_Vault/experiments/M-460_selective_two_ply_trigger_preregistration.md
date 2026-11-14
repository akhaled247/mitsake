# M460: Selective two-ply prefix trigger

## Hypothesis

M458 showed that K=8 two-ply ordering sometimes improves exact-search speed but can catastrophically worsen node count. M459 showed fixed rank-displacement caps protect the tail while erasing the average gain. M460 tests a different safeguard: first screen the baseline-first action and the top eight actor-favorable immediate-score actions at two plies; reorder the prefix only when its best screened utility is strictly better than the baseline-first action's screened utility. If not, preserve baseline order. This gate uses a small bounded screen and leaves the complete legal set in the exact search.

## Data and procedure

- Reuse the 36 audited M458 development positions across 18 game groups. This is in-sample mechanism diagnosis only, not confirmation.
- Compare baseline mode 0, ungated K=8 mode 5, and gated mode 10, alternating order by row and using fresh exact solver state.
- Require legal moves and baseline-identical exact utility for every row.
- Report runtime/node geometric means, group macro ratios, triggered positions/groups, and tail regressions.
- Development screen: gated wall GM <=0.90, at least 60% of groups improve, and no group macro wall ratio >2.0. A pass only justifies a new preregistered fresh-cohort confirmation.
- Analysis cap: 1,200 seconds. No production-default change.

## Falsification

If the shallow comparison triggers on harmful cases or does not improve the frozen runtime/group gate, reject this trigger as a general safeguard. Do not tune trigger threshold on these positions. Utility/legal mismatch invalidates the implementation.

## Reproduction

Freeze this registration, M458 audit/results/traces/manifests, analyzer, Rust/Python source, compiled extension, runtime, and NWL23. Verify hashes before analysis.
