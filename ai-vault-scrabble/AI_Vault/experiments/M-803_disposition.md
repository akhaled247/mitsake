# M803 disposition: grouped common-horizon search did not improve fixed-budget completion

**Status:** correctness passed; registered practical mechanism gate failed. No strength inference or promotion.

## Correctness and execution

The focused Rust native fixture passed exact value parity for physical-world versus grouped weighted evaluation at common depth three, covering two legal candidates, duplicate+blank and all-distinct unseen pools. A deterministic interruption after common depth one returned exactly the same complete vector as a max-depth-one evaluation. Maturin release build and zero-search preflight passed. The fresh cohort captured 8/8 legal states; all 16 paired calls returned, candidate support matched 8/8, and legal apply/tile invariants passed.

## Frozen results

- Treatment completed common depth one across all four finalists and full physical-world mass on 4/8 positions, below the 6/8 gate.
- Control and treatment both completed full common depth one on the same four positions; treatment did not complete at least 25% more physical-equivalent mass on any pair.
- No pair completed depth three. Actions from incomplete/fallback states are descriptive only; there is no move-strength result.
- All arms hit the 6s cap. No Macondo or official seed was used.

## Interpretation

Exact grouping did not increase common-horizon feasibility over physical-world round-robin on this fresh cohort. On positions where depth one completed, treatment consumed similar node totals and sometimes used the saved branch overhead to begin an incomplete next horizon; that unfinished work could not produce a common candidate vector. The exact quotient remains correct but the recombined package did not demonstrate practical benefit. Do not rerun, extend, or tune M803 seeds or caps.

## Research routing

Close the tested PEG shared-TT, duplicate-face, and common-horizon grouping packages for this 6s four-finalist regime. Preserve exact weighted aggregation and round-robin as correctness-verified stepping stones, not selected algorithms. The remaining bottleneck is broader than duplicate-world expansion: a full four-finalist common horizon remains too expensive and any incomplete deeper round is unusable. Re-rank the current integration-gap matrix against recent evidence and inspect a substantively different structural family before preregistering another PEG variant. Continue independent research while competitive-host availability is unresolved.

Reproduction: from repository root, run `mitsake/.venv/Scripts/python.exe mitsake/scripts/m803_grouped_common_horizon_round_robin.py --preflight`, then the same command without `--preflight`. Frozen inputs/results are under the M803 experiment artifacts. Rust correctness test: `peg1_duplicate_draw_aggregation_preserves_exact_candidate_values`.
