# A184 leave table projection: preregistration

**Tree node:** A184 (parent ROOT), exclusive experiment-tree queue.
**Stage:** ROOT H local development only; default-off; fresh local nonofficial
seeds; no official blocks, promotion, defaults, or strength claim. Frozen
before A184 outcomes.

## Mechanism (frozen)

Projection of sparse long leaves onto consistent subset marginals. Precompute
singleton leave values `s(t) = leave_value([t])` and pair interaction marginals
`p(a,b) = leave_value([a,b]) - s(a) - s(b)` for all 27 tiles including blank
under the frozen lexicon. For a remaining leave of length >=4, projected leave
= sum(s(t)) + mean(p(a,b) over every unordered pair of leaf positions);
lengths <4 use exact leave_value. Candidate action value = `move.score +
projected_leave(remaining)` for guard-feasible top-six support plays; static
control uses `equity` (exact leave); native uses champion seeds
`1150500001-1150500060`.

60 fresh roots `1150200001-1150200240` (first60 valid; static prefix plies
3,5,7,9,11,13; bag>=20; >=2 guard-feasible support actions); evaluation worlds
16/root `1150400001+root*16+w` under static continuation. Oracle spread per
root = max terminal eval spread among guard-feasible support actions; sparse-
leave regret = oracle spread - selected-action spread. Gate: candidate sparse-
leave regret < static control regret; candidate eval MP > static control with
paired root-cluster bootstrap 95% CI lower>0 (seed `1150600001`). Report
regret, spread/MP, switches, timing; if gates pass add default-off
`SearchAgent(a184_leave_projection=True)` parity/clock tests; else close.

Seed bands exact-boundary checked before prereg: roots
`1150200001-1150200240`; eval `1150400001-1150400960`; native
`1150500001-1150500060`; bootstrap `1150600001`.
