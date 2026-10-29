---
title: EX-222 public-play rack posterior results
agent_load: optional
---

# EX-222 — public-play-conditioned rack posterior vs `macondo-simming`

**Date:** 2026-10-28  
**Panel git revision:** `a330ea3` (working tree later committed as `cdac583`; panels were not re-run)  
**Preregistration:** [`EX-222_observed_play_rack_posterior_preregistration.md`](EX-222_observed_play_rack_posterior_preregistration.md)

## Screen

SC-RUN 5 games, seeds `20263901`–`20263905`. **Not crushed.**

Mean spread **−7.6** (95% CI **−91.6 to +76.4**), score rate **0.40**, record **2–0–3**.

Artifact: [`bench-external/EX-222_scrun_20263901_5games.json`](bench-external/EX-222_scrun_20263901_5games.json)

## Confirm

20 games, seeds `20263901`–`20263920`. **Ambiguous.** No rung promotion.

Mean spread **+5.2** (95% CI **−28.5 to +38.9**), score rate **0.55**, record **11–0–9**.

The mean is below +8 and the CI lower bound is below 0, so this is not a significant win. The CI upper bound is above 0 and the mean is above −8, so this is not a significant loss.

Artifact: [`bench-external/EX-222_confirm_20263901_20games.json`](bench-external/EX-222_confirm_20263901_20games.json)

### Court

EX-182 kwargs plus `search_opponent_rack_model=observed_play_posterior`:

- depth 2, ms cap 1200, candidates 12, trials 8
- `equity_score_union`, `reply_eval=max_score`, `rollout_utility=legacy`
- exact endgame threshold 6
- `MACONDO_CGP_BOT_TIMEOUT_SIM=1200`
- `SCRABBLE_ENGINE=rust`

## Diagnostics (confirm JSON)

- Cap-hit fraction **0.2457** (57/232 decisions). Full depth-2 trials 28,904; depth-1 fallbacks 2,304. Mean search wall **4,513 ms/decision** (includes posterior sampling, which is backed out of the rollout timer in `SearchAgent.choose`).
- Posterior updates **209**, particles **53,504**, ESS sum **29,194** (mean ESS **139.7 / 256**), fallbacks **23**, sampling time **846.4 s**. The likelihood stays diffuse.
- Exact endgame: **8** solves, **117,373** nodes, **4.93 s**. Not the EX-221 blow-up.
- Wall time **5,437.7 s**.

SC-RUN diagnostics: cap-hit **0.1667**, posterior updates 52, fallbacks 8, ESS sum 8,067, sampling 203.6 s, exact solves 2 / 173 nodes / 0.03 s, wall 1,448 s.

### Same-seed screen vs confirm

The first five confirm games do not reproduce the screen. Spreads (screen → confirm): `20263901` −118 → −121, `20263902` −46 → +26, `20263903` +54 → +119, `20263904` +124 → +35, `20263905` −52 → +59. This is the documented simming-clock divergence (both seats are time-budgeted). Seed-level stories are pattern evidence only.

## Loss patterns

Panel JSON:

1. The worst confirm losses are not the cap-hit games. `20263901` lost **121** with cap-hit **0.09**. `20263919` lost **73** with cap-hit **0.00**. `20263908` lost **138** with cap-hit **0.42**.
2. Posterior fallbacks are about one per game (no prior on the opening, or an unsupported transition). Mean ESS near 140 of 256 means most particles stay alive. The belief update rarely concentrates.
3. Exact search does not explain the losses. Several large losses (`20263908`, `20263901`, `20263915`, `20263919`) recorded **zero** exact solves.
4. Three games spent most of the wall inside Macondo (`20263901` 905 s, `20263915` 765 s, `20263914` 875 s). `20263914` still won by 14 with cap-hit **0.90**.
5. Screen and confirm disagree on four of five shared seeds, so a single replay cannot be treated as the panel game.

Same-court timeline: [`traces/EX-222-SCRUN-timeline.jsonl`](traces/EX-222-SCRUN-timeline.jsonl), 119 turns across the five screen seeds. The largest one-ply spread drops are opponent bingos:

- `20263901` replay final **−121** (matches the confirm). Opponent bingos `11A COLLAGES` 72, `B2 ASsEGAI` 76, `13F sNOWIER` 72.
- `20263902` replay final **+27** (screen −46, confirm +26). Opening opponent bingo `6C SCARFED` 88.
- `20263903` replay final **+50**. Opponent `O8 GROSZ` 81 and late `A1 CANOPIES` 89.
- `20263904` replay final **−9** (screen +124, confirm +35). Final-ply `12H ZErOING` 127 swung the spread by 131.
- `20263905` replay final **−39**. Opponent `6C NETROOTS` 62, `9F ACIERATE` 65, `4H ROILIEST` 70.

Those bingo plies are opponent turns, so they are not cap-hits or exact solves. The posterior did not stop the bingo.

## Guardrail

5 games vs `macondo-hasty-cgp`, seeds `20263931`–`20263935`. Diagnostic only.

Mean spread **−32.0** (95% CI **−124.5 to +60.5**), score rate **0.40**, record **2–0–3**. Not a rung result. Artifact: [`bench-external/EX-222_guardrail_20263931_5games.json`](bench-external/EX-222_guardrail_20263931_5games.json).

## Disposition

**Do not promote.** Rung 13 stays **BLOCKED**. Keep `search_opponent_rack_model=observed_play_posterior` available and default-off. The posterior is legal and public-only, and the confirm is a small positive ambiguous result, not a clear. Reply inside the rollout is still `max_score`. The next package is a different mechanism (EX-223 win-probability objective), not a temperature retune of this likelihood.
