---
title: EX-223 depth-2 win-probability results
agent_load: optional
---

# EX-223 — win-probability objective vs `macondo-simming`

**Date:** 2026-10-28  
**Code:** `cdac583` plus uncommitted `search_depth2_objective=win_prob`. Panel JSON records `cdac583` because the change is not committed.  
**Preregistration:** [`EX-223_depth2_win_prob_preregistration.md`](EX-223_depth2_win_prob_preregistration.md)

## Screen

Replacement SC-RUN, seeds `20263961`–`20263965`. **Not crushed.** Not a rung clear.

Mean spread **+93.4** (95% CI **+32.1 to +154.7**), score rate **1.00**, record **5–0**.

Per game: +119, +122, +46, +1, +179.

Artifact: [`bench-external/EX-223_scrun_20263961_5games.json`](bench-external/EX-223_scrun_20263961_5games.json)

The first block `20263936`–`20263940` was aborted with no JSON when Macondo hit a 1200s timeout during a concurrent pytest. Not a strength result.

## Confirm

20 games, seeds `20263961`–`20263980`. **Ambiguous.** No promotion.

Mean spread **−10.5** (95% CI **−48.9 to +27.9**), score rate **0.35**, record **7–13**.

Mean is below −8, but the CI upper bound is above 0, so this is not a significant loss. The CI lower bound is below 0 and the mean is below +8, so this is not a significant win.

Artifact: [`bench-external/EX-223_confirm_20263961_20games.json`](bench-external/EX-223_confirm_20263961_20games.json)

The first five confirm games, on the screen seeds, were still strong (+104, +163, +47, +85, −9; mean **+78.0**) and were not the same games as the screen. Seeds `20263966`–`20263980` carried the panel negative. A 5–0 screen did not survive the preregistered confirm.

### Diagnostics (confirm)

- Cap-hit fraction **0.388** (92/237). Full trials 27,456; depth-1 fallbacks 5,104. Mean search wall **1,084 ms/decision**.
- Exact solves **5**, **29,486** nodes, **1.49 s**.
- `search_depth2_objective: win_prob` echoed. Opponent rack model stayed uniform.
- Wall **5,768 s**.

Worst confirm games: `20263975` **−192** (cap-hit 0.70, no exact solve), `20263980` **−149** (cap-hit 0.10, no exact solve), `20263968` **−101** (cap-hit 0.27, no exact solve). Large losses happen both with and without the time cap.

Replay of `20263980` ([`traces/EX-223-seed80-timeline.jsonl`](traces/EX-223-seed80-timeline.jsonl), 21 turns) finished at **−117**, not the panel's −149. The spread drops are opponent bingos: `H8 OUTLOVES` 86, `1H ABRADERs` 86, and `4A GUNMETAL` 89. Same opening/midgame bingo pattern as the EX-222 timelines.

### Command

```powershell
$env:SCRABBLE_ENGINE='rust'
$env:MACONDO_CGP_BOT_TIMEOUT_SIM='1200'
..\ai-vault-scrabble\.venv\Scripts\python.exe scripts\ex043_macondo_panel.py --experiment-id EX-223 --macondo-opponent macondo-simming --base-seed 20263961 --games 20 --search-rollout-depth 2 --search-rollout-depth-ms-cap 1200 --search-candidates 12 --search-trials 8 --search-candidate-pool equity_score_union --search-depth2-objective win_prob --json-out ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\EX-223_confirm_20263961_20games.json --overwrite
```

## Gates

Full pytest after the objective: **427 passed, 1 skipped**. Rust `paired_world_tests` passed. `maturin develop --release` succeeded. The full suite shared a machine with the aborted first screen and the wall time is not a performance claim.

## Disposition

**Do not promote.** Keep `search_depth2_objective` default `spread`. Rung 13 stays **BLOCKED**. Do not retune sigma, tempo, or the saturation cutoff after this panel. The 5-game screen was a lucky block, the same pattern EX-209 already documented for this ladder.
