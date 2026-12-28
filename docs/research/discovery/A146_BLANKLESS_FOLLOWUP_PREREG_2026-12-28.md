# A146 blankless resilience follow-up: preregistration

**Trigger:** A146 census found 21/1000 blankless-bingo opportunities (>=20
trigger) in `9680200001-9680201000` (854 no blankless bingo, 119 <2 feasible,
6 bag<20).

## Follow-up (frozen before labels)

Fresh 300 static-equity train games `9680000001-9680000300`; post-reply states
history>=2, bag>=8 record 13 features and label any **blankless** 7-tile play
(7 placements with no blank) on actor's next two static moves; ridge alpha=10
linear probability vs margin+bag 3-feature control. 120 calibration games
`9680100001-9680100120`: Brier candidate lower than control; frozen weights.
21 fresh census roots evaluated: candidate value = mean predicted blankless
conversion probability over 12 coherent selection worlds after candidate/
refill/max-score reply, guard-feasible top-six selection vs static control
and native champion; selection worlds `9680300001+root*12+w`, eval worlds
`9680400001+root*16+w`, native seeds `9680500001-9680500021`. Gate: candidate
mean realized blankless conversions over next two actor static turns >=
static control; candidate eval spread > native/static control with paired
root-cluster CI lower>0 for candidate-minus-native. Report spread/MP,
conversions, Brier, switches, timing; if gates pass add default-off
`SearchAgent(a146_blankless=True)` parity/clock tests; else close.
Bootstrap `9680600001`; no retuning/expansion/integration unless pass; no
official seeds/promotion/default change.
