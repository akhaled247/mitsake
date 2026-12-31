# RECOVERY-111 time-to-normal-score pricing: local screen (gate failed, closed)

**Tree node:** RECOVERY-111 (parent A111); local development only; default-off;
no official seeds, promotion, defaults, or strength claim. **Consecutive
sub-20 reduction and paired-spread CI gates failed; route closed without
integration.**

60 fresh trigger roots from `1325326001-1325330000` (observed valid seed range
`1325326005-1325327258`; static-equity prefixes `(1,3,5)`, bag>=20, legal
maximum <=20, >=2 guard-feasible support plays), 12 common selection worlds
`1325350001-1325350720`, 16 common evaluation worlds/root `1325360001-1325360960`.
Candidate replaced only the leave component with
`static_equity(a) - expected_foregone(a)` over three own turns with intervening
replies/misses; frozen control = one-turn static-equity top; immediate-max-score
control reported as contrast; native champion seeds `1325365001-1325365060`.

- Consecutive sub-20 turns: candidate **1.0906**, static control **1.1510**
  (reduction **5.25%**; gate >=10%; FAIL); immediate-score control **1.0208**;
  native **1.1542**. Transfer F **1.055** (PASS >1); sub-20 count candidate
  **1.3344** vs control **1.3958** (PASS).
- Eval spread: candidate **-34.4104**, control **-35.2552**, immediate-score
  control **-34.4250**, native **-34.4281**. Candidate − native **+0.0177**
  (CI **[-4.3615,+4.3781]**; lower>0 FAIL); candidate − control **+0.8448**
  (CI **[-2.8605,+4.5583]**). MP candidate 0.3698, control 0.3646, native
  0.3693.
- Candidate foregone mean **1.539** vs control **2.269**; recovery turns
  **1.197** vs **1.260**; switches vs native 23/60, vs control 17/60; all 60
  roots complete; select mean 5.50 s / max 9.88 s (8 workers); no integration,
  parity/clock claim, or default change.

Evidence: `RECOVERY111_PRICE_PREREG_2026-12-28.md`,
`RECOVERY111_HOLDOUT_RESULTS_2026-12-28.json`,
`docs/research/discovery/tools/recovery111_price.py`.
