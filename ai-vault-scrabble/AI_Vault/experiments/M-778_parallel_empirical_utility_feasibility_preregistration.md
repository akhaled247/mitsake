# M778 preregistration: parallel empirical-utility feasibility

**Status:** registered before code edits or validation. **Type:** implementation feasibility, no strength claim. **Primary mechanism:** evaluation/utility integration; **secondary:** correctness/runtime.

## Trigger and question

M777 stopped before comparative evaluation because the existing Python and Rust guards require spread utility with `search_parallel_rollouts`. Source inspection suggests the parallel worker results contain completed rollout values but do not retain per-candidate values for the empirical W/D/L selector. M623 exercised `empirical_win_prob` only in the serial EX-182 court and was inconclusive. M777 outcomes are not used.

Question: can the current fixed-allocation parallel depth-2 path retain exactly the completed per-root rollout returns and apply the same empirical W/D/L ranking and spread tie-break as the serial path, without changing rollout generation, candidate support, allocation, or defaults?

## Hypothesis

**H1:** For the legacy-fixed parallel root policy with uniform independent trials and no rack-point control variate, retaining each completed raw rollout return enables the existing empirical selector to make the same choice that the selector makes over the identical per-root return vectors in serial. Incomplete/fallback trials are excluded from the empirical samples in both modes.

## Minimal implementation

1. Audit the Python constructor guard, native search eligibility checks, parallel worker result, completed-trial aggregation, and final chooser.
2. Add a narrowly scoped opt-in compatibility path for `depth2_objective=empirical_win_prob` with legacy-fixed parallel roots and uniform allocation only.
3. Record only completed raw rollout returns per candidate. Do not classify fallback estimates as empirical outcomes. Keep rack-point control variates and other root policies incompatible with this objective.
4. Reuse the existing `empirical_win_rate` and tie-break functions; do not change utility, sampling, or production defaults.

If the audit shows raw returns are not equivalent to serial returns, or any unsupported configuration leaks through, reject the implementation and retain the guards.

## Verification

- Focused Rust tests: completed versus incomplete sample recording; W/D/L boundary and draw treatment; equal empirical rate uses the same spread tie-break.
- Fixed-vector parity: feed identical candidate return vectors to serial and parallel accumulation and verify counts, empirical rates, and chosen candidate match exactly.
- Constructor/config validation: accept only legacy-fixed uniform parallel objective; reject incompatible allocators, board-bingo strata, CV, and root policies.
- Rebuild the local native extension and run focused tests. No Macondo seed, game panel, strength inference, or production promotion occurs in M778.

## Falsification and disposition

H1 is falsified if any identical return vector set yields different counts/rates/selected root, or if parallel completion/fallback accounting cannot match serial semantics. A passing feasibility result authorizes only a separately preregistered strength panel on fresh seeds starting at 20297364. Keep current production defaults unchanged.

## Provenance

Primary source references: pinned Macondo v0.13.9 commit `8a2a24b89445e52162b37ff850e2c1f944fca797` for comparison context; Mitsake implementation `agents.py` and `scrabble_native/src/search.rs`. Cross-domain candidates: Kaufmann & Koolen (NeurIPS 2017), *Monte-Carlo Tree Search by Best Arm Identification*, and Huang et al. (ALT 2017), *Structured Best Arm Identification with Fixed Confidence*. Neither source is evidence of Scrabble strength; M778 tests only the current utility implementation path.
