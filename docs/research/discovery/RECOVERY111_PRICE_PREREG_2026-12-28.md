# RECOVERY-111 time-to-normal-score pricing: preregistration

**Tree node:** RECOVERY-111 (parent A111), exclusive experiment-tree queue.
**Stage:** ROOT H local development screen only; default-off; fresh local
nonofficial seeds; no official blocks, promotion, defaults, or strength claim.
Frozen before RECOVERY-111 outcomes.

## Mechanism and frozen control

Trigger roots at bag>=20 where legal maximum play score <=20 and top-six
guard-feasible play support has >=2 actions. Fixed early board cohort:
static-equity prefix plies cycling `(1,3,5)`; frozen support floor is static
rank-one support score. Record initial rack leave value (KLV) bands
`<0`, `[0,15)`, `>=15` descriptively. No hidden rack, future state, or
realized next rack enters choice.

For each guard-feasible support action `a`, estimate restricted mean time to a
legal 25-point play under that disposal over 12 common public worlds
`1325350001 + root_index*12 + w`: apply `a`, include intervening deterministic
static-equity opponent replies, then follow up to three own turns using
static-equity disposal. On each own turn compute legal maximum via
`native_max_play_score`; stop at first turn with legal maximum >=25 (`T` in
1..3, censored 4). On each failed/missed turn before recovery accumulate
foregone points `max(0, 25 - own_actual_play_score)`, including zero-score
misses. Average foregone points over worlds. **Candidate value** replaces only
the leave component: `static_equity(a) - expected_foregone(a)` (immediate
score and KLV leave are unchanged except for the recovery deduction).
**Frozen control** chooses the guard-feasible action maximizing one-turn
static-equity forecast `static_equity(a)` (no recovery deduction); a separate
immediate-max-score one-turn control is reported as contrast. Candidate and
controls use the same fixed support; native champion seeds
`1325365001-1325365060` are also compared.

## Holdout screen

Fresh roots `1325326001-1325330000` (first 60 valid trigger roots; scanning in
seed order), evaluation worlds 16/root `1325360001 + root_index*16 + w`
disjoint from selection worlds. For each evaluated action on each world:
terminal actor-minus-opponent spread under static-equity continuation and
follow-up low-play metrics over root action plus the next three own turns with
intervening static-equity replies. `consecutive_sub20` is the initial run
length of actor play scores `<20` starting at the root action; `sub20_count`
counts all actor play scores `<20` among those up to four actor turns.

Gates: candidate mean `consecutive_sub20` at least **10% lower** than frozen
static-equity control; transfer F (control/candidate `consecutive_sub20` ratio)
>1.0; retained A111 gates: candidate evaluation spread > native and > static
control in mean, paired root-bootstrap 95% CI lower >0 for
candidate-minus-native, candidate mean `sub20_count` <= control, and all 60
roots complete. Bootstrap seed `1325366001` (20,000 resamples). Report
foregone/time estimates, spreads/MP, low metrics, initial-rack-leave bands,
switches, selection timing, and the immediate-score-control contrast. If all
gates pass add default-off opt-in SearchAgent option with parity/clock tests;
otherwise close without integration.

Seed bands exact-boundary checked before prereg (all in collision-free gap
`1325325571-1325372100`): roots `1325326001-1325330000`; selection worlds
`1325350001-1325350720`; evaluation worlds `1325360001-1325360960`; native
`1325365001-1325365060`; bootstrap `1325366001`.
