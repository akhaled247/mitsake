---
title: EX-220 paired complete rollout worlds screen results
agent_load: optional
---

# EX-220 — paired complete rollout worlds, 5-game screen

**Artifact:** `bench-external/EX-220_scrun_20263871_5games.json`  
**Timeline:** `traces/EX-220-SCRUN-timeline.jsonl`  
**Date:** 2026-10-27  
**Git HEAD:** `a330ea3` with the uncommitted EX-220 working tree.

## Result

Mean spread was **−56.0** (95% CI **−120.0 to +8.0**), score rate **0.20**, with 1 win and 4 losses. This is **crushed** under the preregistered screen rule (mean ≤ −40); the 5-game screen is not a rung classification and does not clear the confirm gate. Per policy, no 10-game confirm was run.

## Diagnostics

- Cap-hit fraction: **0.45** (27/60 decisions); average search elapsed **1,199 ms/decision** in the panel aggregate.
- Completed depth-2 trials: **6,308**; depth-1 fallback trials: **1,700**.
- Game-level cap-hit fractions ranged from 0.20 to 0.67. Search wall time frequently exceeded the nominal 1,200 ms because move generation and trial setup are outside parts of the timed loop.
- Same-seed timeline replay wrote 117 turns. It matched panel spreads for seeds `20263871` and `20263873`; replay diverged on seeds `20263872` (−67 vs −106), `20263874` (+5 vs −15), and `20263875` (+56 vs +38), consistent with M-222 Macondo run nondeterminism.

## Loss patterns

- Seed `20263871`: panel spread −50; timeline opened at +3, then dropped **104 points by turn 3** to Macondo’s `OUTGAZEd` bingo; final replay spread −50.
- Seed `20263872`: panel spread −106; timeline opened at +22, lost **84 points at turn 14** to `THOUING`, and ended −67. Macondo also scored `STRAITLY` for 74 on turn 2.
- Seed `20263873`: panel spread −147; timeline opened at −44 and dropped another **76 points by turn 3** to `BEASTIE`; `JAVELINS` scored 76 at turn 11. Final replay spread matched at −147.
- Seed `20263874`: panel spread −15; timeline’s largest drop was **76 points at turn 8** to `RELEvES`, but replay ended +5.
- Seed `20263875`: panel spread +38; timeline’s largest drop was **63 points at turn 15** to `dINITRO`, then recovered to +56.

These traces show the candidate chooser remains unstable under large tactical swings, while the pair-world treatment did not reduce cap pressure. The screen is sufficiently bad to reject this treatment as an EX-182 promotion.

## Reproduction

```powershell
$env:SCRABBLE_ENGINE='rust'
$env:MACONDO_CGP_BOT_TIMEOUT_SIM='1200'
..\ai-vault-scrabble\.venv\Scripts\python.exe scripts\ex043_macondo_panel.py --experiment-id EX-220-SCRUN --macondo-opponent macondo-simming --base-seed 20263871 --games 5 --search-rollout-depth 2 --search-rollout-depth-ms-cap 1200 --search-candidates 12 --search-trials 8 --search-candidate-pool equity_score_union --search-pair-trial-samples --json-out ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\EX-220_scrun_20263871_5games.json --overwrite
```

The 95% CI is descriptive only at five games. No strength claim or ladder promotion is made from this screen.

## Solved-rung guardrail

The registered 5-game `macondo-hasty-cgp` guardrail used `20263921`–`20263925` and the same paired-world court. Mean spread was **+8.2** (95% CI **−57.8 to +74.2**), score rate **0.40**, 2–0–3. This is a non-collapse guardrail only; it is not a strength classification.

Artifact: [`bench-external/EX-220_guardrail_20263921_5games.json`](bench-external/EX-220_guardrail_20263921_5games.json)
