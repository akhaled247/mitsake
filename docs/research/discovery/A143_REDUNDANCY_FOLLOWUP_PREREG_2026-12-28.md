# A143 bingo lane redundancy follow-up: preregistration

**Trigger:** A143 census found 39/1000 opportunity roots (>=20 trigger) in
`9650200001-9650201000` (888 no redundancy, 69 no two feasible, 4 bag<20).

## Follow-up (frozen before labels)

Fresh 300 static-equity train games `9650000001-9650000300`; post-reply states
history>=2, bag>=8 record 13 public/own-rack features and label = any bingo
(7 placements) on either of actor's next two static-policy moves; ridge
alpha=10 linear probability vs margin+bag 3-feature control. 120 calibration
games `9650100001-9650100120`: Brier candidate vs control; gate lower Brier.
If calibration passes, evaluate the 39 redundancy-census roots as fresh roots
using policy value = mean predicted next-two-turn bingo probability over 12
coherent public worlds after candidate/refill/max-score reply; guard-feasible
top-six selection vs static-equity and native champion; selection worlds
`9650300001+root*12+w`, evaluation worlds `9650400001+root*16+w`, native seeds
`9650500001-9650500039`. Gate: candidate eval spread > native/static control
with paired root-cluster CI lower>0 for candidate-minus-native. Report
spread/MP, Brier, switches, timing; if gates pass add default-off
`SearchAgent(a143_lane_redundancy=True)` parity/clock tests; else close.
Bootstrap seed `9650600001`; no retuning/expansion/integration unless pass;
no official seeds/promotion/default change.
