# A183 face value double counting: preregistration

**Tree node:** A183 (parent ROOT), exclusive experiment-tree queue.
**Stage:** ROOT H local development only; default-off; fresh local nonofficial
seeds; no official blocks, promotion, defaults, or strength claim. Frozen
before A183 outcomes.

## Mechanism (frozen)

Residual-potential accounting trace: when a move is valued as realized
`move.score` plus `leave_value(remaining)`, any face value of remaining tiles
already embedded in the residual potential overlaps future realized scoring;
candidate removes it explicitly:
`candidate_value = equity - sum(face_value(t) for t in remaining)`.
Control uses raw static equity. Synthetic accounting probe: deterministic
random seed `1110000001`, 512 draws of 7 tiles without replacement from the
standard distribution, random placement subset 1..7, random bonus; define
clean residual `leave_value(remaining) - face_sum(remaining)` and synthetic
accounting error as absolute difference from `earned + clean_residual`. Gate
synthetic accounting error candidate exactly 0.

Root selection on 60 fresh roots `1110200001-1110200240` (first60 valid; static
prefix plies 3,5,7,9,11,13; bag>=20; >=2 guard-feasible support actions):
guard-feasible top-six actions compared by candidate double-count-corrected
value; controls static-equity top and native champion seeds
`1110500001-1110500060`; evaluation worlds 16/root
`1110400001+root*16+w` under static continuation. Gate: synthetic accounting
error exactly zero; candidate eval spread > native champion with paired
root-cluster bootstrap 95% CI lower>0 (seed `1110600001`). Report synthetic
errors, double-count removed, spread/MP, switches, timing; if gates pass add
default-off `SearchAgent(a183_accounting_clean=True)` parity/clock tests; else
close.

Seed bands exact-boundary checked before prereg: synthetic `1110000001`; roots
`1110200001-1110200240`; eval `1110400001-1110400960`; native
`1110500001-1110500060`; bootstrap `1110600001`.
