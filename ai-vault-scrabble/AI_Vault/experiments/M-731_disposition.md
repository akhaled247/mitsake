# M731 disposition: bag-one fixture cohort infeasibility

**Primary family:** Search structure and endgame solving (streak 1).  
**Status:** stopped at the preregistered fixture gate; action-regret hypothesis untested.

## Result

M731 Tier 1 passed four focused tests, compilation, and collector/scorer/analyzer CLI checks. Its implementation/runtime freeze was created before collection at SHA-256 `e26816ecdaeb2ec1b82b44a7b8ceb4caa9320c3b9e37cf4a753cf41e147046c9`. The local Greedy-vs-Random fixture completed all 20 games but produced only 2 eligible bag-one roots, below the frozen minimum of 3. The scorer did not run; no exact action values or independent-oracle outputs exist.

Classify this as source-cohort feasibility only. It does not support or reject whether the current champion has regret under an observation-consistent two-decision value model. Do not score the two roots, widen the fixture, or use the unreserved development/heldout frames as replacement fixtures.

## Data and seed disposition

- Retain `M-731_fixture_roots.json`, file SHA-256 `ff64b843bd24a6e12a21a82cc3355ac0dd92229cd5bc16ef97559054660113dd`, cohort SHA `225389e8675d76da41ac6ee6367bb0da87a66f564ef49c48a6285d384b543568`.
- Retire local fixture seeds 7310001-7310020.
- Development seeds 73101001-73101200 and heldout seeds 73102001-73102200 remain unreserved and unused.
- No Macondo or official benchmark seeds were used. No engine-strength or promotion result exists.

## Reusable work and next direction

The exact belief-DAG evaluator, independent physical-index oracle, one-shot collector/scorer/analyzer, and source freeze remain archived in `mitsake/` and `experiments/`. They are not evidence of a strategic result. The new three-family slate selects a fresh-seed competitive reproduction of the M729 profile-conditioned reply-policy hypothesis: M729 stopped during collection before all treatment blocks completed, while the corrected race probe now identifies concurrent manifest readers as a reproducible failure class. The new experiment must use new seeds and a no-live-manifest-read run protocol. No M729 seed or panel output may be reused or analyzed.
