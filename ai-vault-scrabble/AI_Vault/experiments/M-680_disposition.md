# M680 disposition: exact low-bag rack-composition prediction

**Date:** 2026-11-16. **Primary family:** Belief state, rack inference, hidden-information modeling (streak 2). **Disposition:** predictive question unadjudicated; Macondo cohort infeasible due to the preregistered helper-failure stop rule. No prediction file was produced and no rack labels were scored.

## Correctness audit and repair

The first M680 implementation inherited an incorrect residual-rack prior from M676. For a pre-play unseen pool `U`, observed played tiles `p`, and residual rack `r`, the prior mass of the complete hidden old rack `r+p` is proportional to `product_t C(U[t], r[t]+p[t])`. It is not the residual-pool multiset mass `product_t C(U[t]-p[t], r[t])`. M676's predictive treatment was therefore not exact despite its residual subset normalization tests. M676 collected no labels, so its predictive hypothesis remains untested and its data are not reused.

Before external collection, M680 amendment 01 corrected the prior and added an independent oracle enumerating complete old racks from the original physical tile pool and explicit refill subsets. Seven focused tests across M676 helper, M679 shared likelihood, and M680 exact composition passed after repair. The analytic refill expectation matched the full physical-subset oracle within 1e-12. The original pre-repair local runtime run (38 states; max 1,413ms) is preserved but invalid as feasibility evidence for the corrected candidate; its seeds 6800001-6800040 are retired.

## Corrected local feasibility

The corrected one-shot run used 40 fresh local NWL23 RandomAgent games, seeds 6800101-6800140. It obtained 35 valid label-blind bag-1-3 states; all 40 games completed and no rack contents/compositions or hidden labels were persisted. Complete exact update latency median 38.08ms, p95 138.00ms, max 1,554.22ms; 34/35 were <=1,200ms and all were <=2,000ms. The preregistered local sample-size and runtime gates pass. Native action likelihood uses M679's shared-super-rack path, whose per-rack parity is separately verified.

## Macondo collection disposition

After the complete corrected-source/native/Macondo/NWL23 freeze and seed validation, the one-shot collector started on 180 fresh NWL23 Macondo v0.13.9 `SIMMING_BOT` seeds 20296238-20296417 with the 7,200-second wall cap. It terminated after **927.87 seconds** when the pinned CGP helper exited with the previously observed panic `index out of range [0] with length 0` in `eliteBestPlay`. The fail-closed preregistration rule invalidates and retires the entire reserved block. The run produced no completed panel JSON, no M680 replay, no predictions, and no scoring artifact. The partial event stream contains captured opponent rack labels; it is sealed, hash-recorded, and must not be opened, repaired, scored, or reused. No candidate outputs or game outcomes were analyzed.

Partial artifact inventory:

- Collection manifest: status `INCOMPLETE`, elapsed 927.87s, SHA-256 `47e206fa24e44bc56e597f4b9eed1880e026320b1e22f5e95a3b4235aad6202d`, 371 bytes.
- Partial turn stream: 861,774 bytes, SHA-256 `884bad0702c570584b37bfd20b84ac64845e3c52f575676250a8cc4fcdaa423e`.
- Collector log: 4,774 bytes, SHA-256 `0b71c77509889fb798ee301a4b345e04dd88cabad722ee2fbd6ad318e3af4613`.
- No panel JSON, prediction JSON, prediction freeze, or scored result exists.

Retire all external seeds **20296238-20296417** without replacements or pooling. The next fresh Macondo seed is **20296418**. No prediction or strength inference, production/default/champion/EX-182 change, or promotion follows. Do not retry M680's registered cohort: no labels may be reused, and the registered one-attempt rule is final.

## Research-diversity route

M680 is the second consecutive substantive Belief-state experiment after M676; M677-M679 were infrastructure-only. Under `docs/spec/RESEARCH-DIVERSITY-POLICY.md`, the next new hypothesis must use a different primary family. M680's failed collection does not falsify exact posterior prediction; it identifies an external helper reliability constraint. See `M-680_post_disposition_three_family_slate.md` for the next route. No same-family rerun is selected here.
