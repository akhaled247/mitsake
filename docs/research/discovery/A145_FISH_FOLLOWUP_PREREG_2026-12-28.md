# A145 stem incubation follow-up: preregistration

**Trigger:** A145 census found 22/1000 one-tile fishing opportunities (>=20
trigger) in `9670200001-9670201000` (971 no one-tile, 2 <2 feasible, 5 bag<20).

## Follow-up (frozen before labels)

Fresh 300 static-equity train games `9670000001-9670000300`; post-reply states
history>=2, bag>=8 record 13 public/own-rack features and target next own
static-policy move score; ridge alpha=10 vs margin+bag 3-feature control.
120 calibration games `9670100001-9670100120`: next-score MAE candidate vs
control; gate lower MAE. Evaluate 22 fresh census roots (fresh outcomes):
candidate action value = `static_equity(action) + predicted_next_score` over
12 coherent selection worlds after candidate/refill/max-score reply;
guard-feasible top-six selection vs static-equity and native champion
(`9670500001-22`); selection worlds `9670300001+root*12+w`, evaluation worlds
`9670400001+root*16+w`. Gate: candidate mean next-two-turn fishing return >=
static control; candidate eval spread > native/static control with paired
root-cluster CI lower>0 for candidate-minus-native. Report spread/MP, fishing
return, MAE, switches, timing; if gates pass add default-off
`SearchAgent(a145_stem_incubation=True)` parity/clock tests; else close.
Bootstrap `9670600001`; no retuning/expansion/integration unless pass; no
official seeds/promotion/default change.
