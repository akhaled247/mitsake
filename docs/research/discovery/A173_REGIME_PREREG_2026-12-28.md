# A173 mixture of game regimes: preregistration

**Tree node:** A173 (parent ROOT), exclusive experiment-tree queue.
**Stage:** ROOT H local development only; default-off; fresh local nonofficial
seeds; no official blocks, promotion, defaults, or strength claim. Frozen
before A173 outcomes.

## Mechanism (frozen)

Public-history regime inference: exponentially weighted average move score
with decay 0.85 over all prior public moves; open-race regime = 1 when
(EMA >= 38 or at least one of last 6 moves scores >=50) and no EXCH in last 6
moves; otherwise attrition regime = 0. On 300 fresh static-equity training
games `9960000001-9960000300`, record post-reply actor states (history>=2,
bag>=8), current margin, regime, and final outcome 1/0.5/0; store future net
scoring increment `final_margin - current_margin` separately for global
control and for each regime. Candidate win curve at margin `m`: mean logistic
kernel `sigmoid((m + delta)/15.0)` over regime-specific training increments.
Control: same kernel over global increments. Calibration on 120 fresh games
`9960100001-9960100120` in the same state filter: Bernoulli log loss candidate
vs control; gate candidate log loss lower. Root selection on 60 fresh roots
`9960200001-9960200240` (first60 valid; static prefix plies 3,5,7,9,11,13;
bag>=20, >=2 guard-feasible support actions): guard-feasible top-six actions
evaluated by mean candidate predicted win probability over 12 coherent
selection worlds after candidate, refill and opponent max-score reply
(`9960300001+root*12+w`), with regime inferred from public history at that
post-reply state. Controls static-equity top and native champion seeds
`9960500001-9960500060`; evaluation worlds 16/root `9960400001+root*16+w`
under static continuation. Gate: candidate log loss lower than control;
candidate eval MP > native with paired root-cluster bootstrap 95% CI lower>0
(seed `9960600001`). Report log loss, spread/MP, switches, timing; if gates
pass add default-off `SearchAgent(a173_regime_mixture=True)` parity/clock
tests; else close.

Seed bands exact-boundary checked before prereg: train
`9960000001-9960000300`; calib `9960100001-9960100120`; roots
`9960200001-9960200240`; selection `9960300001-9960300720`; eval
`9960400001-9960400960`; native `9960500001-9960500060`; bootstrap
`9960600001`.
