# VALUE-107 ranking distillation on agreeing teacher pairs: local screen (gate failed, closed)

**Tree node:** VALUE-107 (parent A107); local development only; default-off;
no official seeds, promotion, defaults, or strength claim. **Pair-accuracy gain
gate failed (0.46 pp < 5 pp); route closed.**

40 fresh roots from `1290200001-1290200160` (first40 valid; static prefix
plies cycling through 3,5,7,9,11,13), 20 train / 20 held-out transfer roots,
8 common worlds/root (`1290300001-1290300320`), 3 static vs reply-aware
teacher pairs. Held-out agreeing-pair coverage **0.730** (219 pairs; PASS
>=30%); candidate accuracy **0.56621** vs indiscriminate control **0.56164**
(gain **+0.46 pp**; gate >=5 pp; FAIL); transfer F **1.01874** (PASS >1);
candidate >0.5 (PASS). No policy stage, integration, parity/clock claim, or
default change.

Evidence: `VALUE107_DISTILL_PREREG_2026-12-28.md`,
`VALUE107_HOLDOUT_RESULTS_2026-12-28.json`,
`docs/research/discovery/tools/value107_distill.py`.
