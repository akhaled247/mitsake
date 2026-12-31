# A189 complementary draw covariance: preregistration

**Tree node:** A189 (parent ROOT), exclusive experiment-tree queue.
**Stage:** ROOT H local development only; default-off; fresh local nonofficial
seeds; no official blocks, promotion, defaults, or strength claim. Frozen
before A189 outcomes.

## Mechanism (frozen)

Joint draw-probability correction for complementary leave needs. For a
remaining leave, needed letter types are: `U` if Q is left without U; blank if
J/K/V/X/Z is left without blank; `E` if leave has <=1 vowel; `S` if leave has
no S. When at least 2 types are needed, draw `n = word_length` tiles from the
public unseen pool (standard distribution minus board minus own rack).
Candidate uses exact joint hypergeometric probability via inclusion-exclusion
that all needed types appear; control uses the independent product of
marginal hypergeometric probabilities. Candidate action value =
`static_equity(action) + 50.0 * (P_exact - P_independent)`. Static control
uses exact equity; native uses champion seeds `1200500001-1200500060`.

Calibration on 120 fresh static games `1200100001-1200100120`: at eligible
post-reply actor plays that leave >=2 needed types (history>=2, bag>=8),
predict whether the next own rack contains all needed types; Brier candidate
vs control; gate candidate Brier lower. 60 fresh roots
`1200200001-1200200240` (first60 valid; static prefix plies 3,5,7,9,11,13;
bag>=20; >=2 guard-feasible support actions); evaluation worlds 16/root
`1200400001+root*16+w` under static continuation. Gate: candidate joint-
completion Brier lower than control; candidate eval spread > native with
paired root-cluster bootstrap 95% CI lower>0 (seed `1200600001`). Report
Brier, spread/MP, switches, timing; if gates pass add default-off
`SearchAgent(a189_draw_covariance=True)` parity/clock tests; else close.

Seed bands exact-boundary checked before prereg: calib
`1200100001-1200100120`; roots `1200200001-1200200240`; eval
`1200400001-1200400960`; native `1200500001-1200500060`; bootstrap
`1200600001`.
