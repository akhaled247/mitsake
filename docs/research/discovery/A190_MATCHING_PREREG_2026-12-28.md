# A190 short-word disposal network: preregistration

**Tree node:** A190 (parent ROOT), exclusive experiment-tree queue.
**Stage:** ROOT H local development only; default-off; fresh local nonofficial
seeds; no official blocks, promotion, defaults, or strength claim. Frozen
before A190 outcomes.

## Mechanism (frozen)

Maximum matching of leave tiles to compatible 2-letter partners. Build the
27-token compatibility graph from the frozen lexicon: two nonblank letters are
compatible if either ordering is a legal 2-letter word; blank is compatible
with a partner if some legal 2-letter word contains that partner (and two
blanks compatible if any legal 2-letter word exists). For each guard-feasible
top-six support play, compute maximum matching size on the remaining leave by
exact subset DP; isolated tiles = leave length - 2*matching. Candidate action
value = `static_equity(action) + 1.5 * matching_size`; control uses exact
`equity`; native uses champion seeds `1210500001-1210500060`.

60 fresh roots `1210200001-1210200240` (first60 valid; static prefix plies
3,5,7,9,11,13; bag>=20; >=2 guard-feasible support actions); evaluation worlds
16/root `1210400001+root*16+w`. After selected action, opponent max-score reply
and actor next static play, compute isolated tiles in that next play's leave;
average over 16 worlds. Gate: candidate mean isolated tiles < static control;
candidate eval spread > native champion with paired root-cluster bootstrap 95%
CI lower>0 (seed `1210600001`). Report matching/isolated metrics, spread/MP,
switches, timing; if gates pass add default-off
`SearchAgent(a190_disposal_matching=True)` parity/clock tests; else close.

Seed bands exact-boundary checked before prereg: roots
`1210200001-1210200240`; eval `1210400001-1210400960`; native
`1210500001-1210500060`; bootstrap `1210600001`.
