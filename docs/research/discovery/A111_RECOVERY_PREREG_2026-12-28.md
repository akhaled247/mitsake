# A111 time-to-rack-recovery pricing: preregistration

**Tree node:** A111 (parent ROOT), exclusive experiment-tree queue.
**Stage:** ROOT H local development only; default-off; fresh local nonofficial
seeds; no official blocks, promotion, defaults, or strength claim. Frozen
before A111 outcomes.

## Mechanism (frozen)

Predict expected own turns until rack can support a competitive ordinary
score. Fresh 300 static-equity self-play games `9270000001-9270000300`; at
each own turn with history>=2, bag>=8 record 13 public/own-rack post-reply
features and target `recovery_turns = min d in {1,2,3} such that next own
legal maximum score >=25`, censored at 4 when no such next-3 turn exists;
rows require three future own turns. Ridge (alpha=10, no intercept) freezes
the recovery predictor. At a root, candidate action value averages over 12
common coherent public worlds after candidate play/refill/max-score reply:
`static_equity(action) - 3.0 * predicted_recovery_turns(post-reply state)`;
select guard-feasible frozen top-six action maximizing value. Frozen control
selects guard-feasible static-equity top (no recovery penalty); native
champion also compared. Original floor/support fixed.

## Holdout screen

60 fresh roots from `9270200001-9270200240` (first60 valid; static-equity
prefix plies 3,5,7,9,11,13; bag>=20, >=2 guard-feasible support actions),
native seeds `9270500001-9270500060`; selection worlds 12/root
`9270300001+root*12+w`, disjoint evaluation worlds 16/root
`9270400001+root*16+w` under static continuation. Per eval world also record
whether actor's two subsequent static-policy plays include a low score <20
(recovery outcome). Gate: candidate evaluation spread > native champion and
static control in mean with paired root-cluster bootstrap 95% CI lower >0 for
candidate-minus-native; and candidate mean count of low subsequent scores is
no greater than static control (fewer/equal). Report spread/MP, low counts,
switches, predictor error, timing; if gates pass add default-off
`SearchAgent(a111_rack_recovery=True)` with parity/clock tests; else close.

Seed bands exact-boundary checked before prereg: train
`9270000001-9270000300`; roots `9270200001-9270200240`; selection
`9270300001-9270300720`; eval `9270400001-9270400960`; native
`9270500001-9270500060`; bootstrap `9270600001`.
