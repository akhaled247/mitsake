# VALUE-104 delayed returns across own decisions: preregistration

**Tree node:** VALUE-104 (parent A104), exclusive experiment-tree queue.
**Stage:** ROOT H local development only; default-off; fresh local nonofficial
seeds; no official blocks, promotion, defaults, or strength claim. Frozen
before VALUE-104 outcomes.

## Mechanism (frozen)

Delayed-return attribution on 300 fresh randomized guarded-policy development
games `1250000001-1250000300` (legal top-six guard-feasible alternatives
randomized at bag>=20 with logged propensities; action support held fixed;
static-equity continuation below bag 20). At actor states (history>=2,
bag>=8), features are the 13 A104 post-reply public/own-rack features. Fit a
frozen bootstrap afterstate value `V_boot(s)=phi(s).w_td` under the A104
fixed-point transition/terminal equations with ridge alpha=1.0.

Candidate model predicts same-seat net reward to the next own state plus
next-state bootstrap value: target for nonterminal state k is
`(margin_{k+1}-margin_k) + V_boot(s_{k+1})`; terminal state settles once with
`final_margin`. Control fits the same 13 features to one-step realized reward
`margin_{k+1}-margin_k` (terminal final margin minus current margin) and
extrapolates three turns by `3 * predicted_one_step`. Both fitted with ridge
alpha=1.0 and intercept. Evaluation target = actual three-turn net marginal
change (actor margin at next third own decision minus current margin; final
margin if fewer decisions) under two continuation policies: static-equity
both seats on 120 fresh games `1250100001-1250100120`, and native-best-play
both seats on disjoint 120 fresh games `1250100121-1250100240`.

Gates before policy: candidate three-turn RMSE reduction >=3% vs one-step
control under BOTH continuation policies; transfer F positive using partial F
`((SSE_control - SSE_candidate)/1)/(SSE_candidate/(n-14))` over both transfer
policy blocks; A104 retained gate: candidate TD final-spread MSE < frozen
current-margin control with paired (policy,game)-cluster bootstrap 95% CI
upper <0 (seed `1250600001`). If all prediction gates pass, run 80 fresh roots
`1250200001-1250200240` (first80 valid; static prefix plies 3,5,7,9,11,13;
bag>=20; >=2 guard-feasible support actions), selection worlds 12/root
`1250300001+root*12+w` averaging unknown refills before choice, evaluation
worlds 16/root `1250400001+root*16+w`, native seeds `1250500001-1250500080`;
policy gate candidate eval spread > native with paired root-bootstrap 95% CI
lower>0. If prediction gates fail, close fail without policy evaluation or
band extension. Report RMSE, F, TD MSE, spread/MP, switches, timing; if all
gates pass add default-off `SearchAgent(value104_option_value=True)`
parity/clock tests; else close.

Seed bands exact-boundary checked before prereg: train
`1250000001-1250000300`; static calibration `1250100001-1250100120`; native
calibration `1250100121-1250100240`; roots `1250200001-1250200240`; selection
`1250300001-1250300960`; evaluation `1250400001-1250401280`; native
`1250500001-1250500080`; bootstrap `1250600001`.
