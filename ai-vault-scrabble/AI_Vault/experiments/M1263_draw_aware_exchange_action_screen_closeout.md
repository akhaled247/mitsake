# M1263 closeout: draw-aware exchange action screen

## Result

The complete frozen cohort contained 59 public M1126 Quackle exchange states
and 472 paired choice replicates. The draw-aware candidate selected an
exchange in 74/472 decisions (15.68%). On 32 held-out joint opponent-rack and
replacement-draw worlds, its mean treatment-minus-control value was +0.302
points per replicate. The source-game-cluster bootstrap 95% CI was
[-0.318, +0.954], so the preregistered lower-bound gate failed. No advance.

All 59 contexts and eight replicates/context completed, selected actions were
legal, and native baseline completed-trial counts were 16 or 24 (four trials
for four or six available roots). Mean baseline decision time was 66.84 ms;
mean candidate exchange evaluation time was 135.35 ms. These timings are
development measurements, not game-total clock evidence.

## Interpretation and limits

The point estimate is mildly positive but too uncertain to support the
implementation gate. On this exchange-conditioned retrospective cohort, the
candidate spends about twice the baseline decision time and changes the
selected action in about one decision out of six, without demonstrated value
gain. This does not estimate false positives on ordinary states, game outcomes,
or performance against an opponent. Do not integrate or promote the rule from
this result.

## Protocol and reproducibility

- Preregistration and amendments: `M1263_draw_aware_exchange_action_screen_preregistration.md`, `M1263_draw_aware_exchange_action_screen_protocol_amendment_01.md`, `M1263_draw_aware_exchange_action_screen_protocol_amendment_02.md`, and `M1263_draw_aware_exchange_action_screen_protocol_amendment_03.md`.
- Frozen cohort: `M1263_exchange_context_freeze.json`; all source trace hashes matched at run start.
- Result: `M1263_draw_aware_exchange_action_screen.json`.
- Runner: `../../../mitsake/scripts/m1263_draw_aware_exchange_action_screen.py`.
- Final seed block: 126306021 / 126306121 / 126306221. Earlier failed blocks 126303, 126304, and 126305 remain retired and were not reused.
- Runtime: 106.60 s wall / 105.08 s process CPU.
- No games, Macondo calls, official seeds, or champion changes.
