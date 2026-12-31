# RECOVERY-115 leave expiry at partner exhaustion: local screen (gate failed, closed)

**Tree node:** RECOVERY-115 (parent A115); local development only;
default-off; no official seeds, promotion, defaults, or strength claim.
**Low-supply regret, high-supply no-reversal, overall regret, transfer, and
spread point gates passed, but the paired candidate-minus-native CI lower
bound failed; route closed without integration.**

Mechanistic estimator: need classes `need_vowel` (vowels<=1, consonants>=3)
and `need_sblank` (S+blank<=1, vowels>=3); candidate value
`static_equity(a) - 3.0 * E[uncompleted_need_turns]` over the next three own
turns in common public worlds; timeless comparator charges 3.0 once if the
kept rack has a need.

Transfer (40 fresh static games `1321842001-1321842040`, 120 snapshots):
mechanistic MSE **0.4787** / MAE **0.5806** vs timeless-persistence MSE
**1.3250** / MAE **0.8083**; F **2.7679** → PASS >1.

Holdout: 80 fresh roots `1321840001-1321841200` (observed valid seed range
`1321840013-1321840923`; prefixes `(3,5,7,9,11,13)`, bag>=20, initial need with
kept need/no-need variation), 12 selection worlds/root
`1321850001-1321850960`, 16 evaluation worlds/root `1321860001-1321861280`,
native seeds `1321870001-1321870080`; all support actions evaluated for regret.
Supply strata are class-median splits (V median 0.4606, SB median 0.0571;
low 38 roots, high 42).

- Regret low-supply: candidate **22.4342** vs static control **24.1316**
  (reduction **7.03%**, gate >=5% PASS); timeless 22.8388; native 22.8816.
- Regret high-supply: candidate **15.0402** vs control **16.5060** (no
  reversal PASS). Overall regret candidate **18.5523** vs control **20.1281**
  (delta -1.5758, PASS); timeless 19.2578; native 20.0797. By class: V roots
  22 (candidate = control 20.8892), SB roots 58 (candidate 17.6659 vs control
  19.8394).
- Eval spread: candidate **-11.2977**, control **-12.8734**, timeless
  **-12.0031**, native **-12.8250**. Candidate − native **+1.5273**, CI
  **[-2.8016,+5.8915]** (lower>0 FAIL). MP candidate 0.4555 vs control 0.4543
  vs native 0.4551.
- Uncompleted need turns: candidate **0.1898** vs control **0.7078** vs
  timeless 0.2320 vs native 0.7930. Switches vs control 21/80, vs timeless
  4/80, vs native 42/80; leave bands roots low/mid/high = 8/65/7; all 80 roots
  complete; select mean 10.76 s / max 22.18 s (8 workers); no integration,
  parity/clock claim, or default change.

Evidence: `RECOVERY115_EXPIRE_PREREG_2026-12-28.md`,
`RECOVERY115_HOLDOUT_RESULTS_2026-12-28.json`,
`docs/research/discovery/tools/recovery115_expire.py`.
