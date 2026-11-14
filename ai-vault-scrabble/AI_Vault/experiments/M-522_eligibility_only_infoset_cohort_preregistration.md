# M522 preregistration: larger eligibility-only information-set cohort

**Date:** 2026-11-13. **Class:** deterministic mechanism diagnostic; no strength or promotion claim.

## Motivation and hypothesis

M521 matched native/Python values on 41,760 worlds, but only 6/12 fixtures had at least two legal root moves; its registered eligibility gate failed. M522 tests the same mechanism on a larger, fresh deterministic cohort. The only fixture acceptance criterion is legal root-action count, observable without evaluating any hidden-world response values. Every attempted fixture, including rejected low-action fixtures, will be saved. Hypothesis: with at least 20 sensitive eligible fixtures, the information-set constraint changes the best root action in at least one fixture.

## Frozen fixture procedure

- Fresh PRNG: `random.Random(520_522)`; same fixed 15-word lexicon and 12-board-word cycle as M521; standard 100-tile English distribution.
- Generate candidate board/rack/opponent-rack/residual-bag fixtures sequentially. An attempt is accepted iff the root has at least two legal moves. Stop after 30 accepted fixtures or 120 attempts, whichever comes first. Record all attempted fixture inputs, their legal-move count, and acceptance status. No filtering on response values, world variation, regret, or policy reversal; no replacements after 120 attempts.
- For each accepted fixture, retain the top four legal root moves by score/placement key; enumerate all 720 ordered residual-bag draws (including duplicate physical-face multiplicity); use the native top-three score-reply slate. Compare native per-world counter values to independent Python generation at tolerance 1e-9.
- Select one response per observed opponent rack over all root-refill worlds for the legal policy. The clairvoyant comparator may choose separately per hidden refill world. Compare the maximizing root move over the same candidate slate.

## Frozen gates

- **Cohort feasibility:** 30 accepted fixtures within 120 attempts. Otherwise `INCOMPLETE_COHORT`, no root-policy conclusion.
- **Sensitivity:** at least 20/30 accepted fixtures show nonzero per-reply counter-value variance across worlds. Otherwise `SENSITIVITY_FAIL`, no root-policy conclusion.
- **Correctness:** all native/Python world values match within 1e-9, with no missing reply/world evaluations. Otherwise `CORRECTNESS_FAIL`.
- If all gates pass, report exact root-action reversals out of 30. At least one reversal supports a root-level information-set effect in this finite fixture family. Zero reversals is a valid finite-cohort null for this fixture distribution only; it does not establish general irrelevance.

Single run, 300-second wall cap. Freeze script, inputs/protocol, native extension and source before evaluation. No Macondo seeds, no M521 pooling, no fixture replacement after examining values, and no production/default/champion changes.
