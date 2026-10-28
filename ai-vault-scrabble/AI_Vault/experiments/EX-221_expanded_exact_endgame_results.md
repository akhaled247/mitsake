---
title: EX-221 expanded exact empty-bag endgame results
agent_load: optional
---

# EX-221 — expanded exact empty-bag endgame vs `macondo-simming`

**Date:** 2026-10-27  
**Git revision:** `a330ea3` plus working tree changes  
**Preregistration:** [`EX-221_expanded_exact_endgame_preregistration.md`](EX-221_expanded_exact_endgame_preregistration.md)

## Screen result

The preregistered five-game SC-RUN is **CRUSHED**. Mean spread was **−101.4** (95% CI **−161.9 to −40.9**), score rate **0.00**, and record **0–5**. This meets both crushed conditions (mean ≤ −40 and score rate ≤ 0.15). Per policy, no 20-game confirm was run and there is no rung promotion.

Panel JSON: [`bench-external/EX-221_scrun_20263881_5games.json`](bench-external/EX-221_scrun_20263881_5games.json)

### Exact command

```powershell
$env:SCRABBLE_ENGINE='rust'
$env:MACONDO_CGP_BOT_TIMEOUT_SIM='1200'
..\ai-vault-scrabble\.venv\Scripts\python.exe scripts\ex043_macondo_panel.py --experiment-id EX-221-SCRUN --macondo-opponent macondo-simming --base-seed 20263881 --games 5 --search-rollout-depth 2 --search-rollout-depth-ms-cap 1200 --search-candidates 12 --search-trials 8 --search-candidate-pool equity_score_union --search-exact-endgame-tile-threshold 10 --json-out ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\EX-221_scrun_20263881_5games.json --overwrite
```

## Diagnostics and loss patterns

- Search exact endgame activated in **4/5 games**, with 5 solves total: **669,717 nodes**, **42.134 seconds**. The fifth game ended before the empty-bag route became eligible.
- Aggregate cap-hit fraction was **0.2857** (16/56 decisions); the panel reported 6,152 full depth-2 trials and 1,192 depth-1 fallback trials. Total wall time was **1,060.8 seconds**.
- Seeds `20263881`, `20263883`, and `20263884` lost by **151**, **85**, and **189** points. Seed `20263882` was closest at **−15**; seed `20263885` lost by **67**.
- The largest exact solve was seed `20263883`: 517,227 nodes and 33.90 seconds. It still lost by 85. Seed `20263884` had the worst spread (−189) and no exact solve, so expanding the exact route cannot explain or address the dominant failures in this screen.
- Individual Macondo game wall times were 607.0, 73.1, 119.3, 211.5, and 50.0 seconds. These include substantial opponent-simulation variance.

## Timeline forensics

The required five-game timeline replay was attempted with matching settings. It was stopped when the replay process reached approximately **3.8 GB** resident memory inside exact search; the empty, incomplete output was discarded. Individual replays of seeds `20263885` and `20263884` completed and are preserved at [`traces/EX-221-seed85-timeline.jsonl`](traces/EX-221-seed85-timeline.jsonl) and [`traces/EX-221-seed84-timeline.jsonl`](traces/EX-221-seed84-timeline.jsonl).

Seed `20263885` replayed in 22 turns, opened at −31, reached a +39 final spread, and had an 89-point single-turn drop at turn 21. The panel’s same-seed result was −67. The bag emptied just before the final opponent play, so the expanded route never activated in this replay.

Seed `20263884` replayed in 26 turns and ended −71 with an 87-point opponent bingo (`WEASONS`) on turn 2; the replay opened at −68 and had a 154-point total spread swing. The panel result was −189. The search seat later exchanged `GJLLTV` at turn 10 with 46 tiles in the bag. Its exact solver activated only on the final search move, where it searched 146,691 nodes for 7.76 seconds; that solve occurred after the early bingo and could not repair the deficit. The repeated same-seed differences reinforce M-222's replay-divergence limitation. These two traces diagnose patterns only; they do not replace the missing five-game trace.

## Verification

- Rust extension rebuilt with `maturin develop --release`.
- Focused endgame/panel tests: **23 passed**.
- Full suite after engine changes: **420 passed, 1 skipped**.
- After correcting timeline threshold echo and adding exact-search trace counters: focused timeline tests **8 passed**; full suite **422 passed, 1 skipped**.

The registered 5-game hasty guardrail (`20263926`–`20263930`) was started but stopped during its first long exact solve at approximately **3.7 GB** resident memory. No valid panel JSON or guardrail classification was produced. The seed block remains consumed and will not be reused. This is an operational failure observation, not a strength result.

## Disposition

**Reject EX-221.** The expanded exact route is crushed and its cost can spike sharply in replay. Keep the default threshold at 6; do not use threshold 10 in the champion. The panel indicates that several severe losses happen before exact endgame becomes available. The next mechanism should address midgame rollout/belief quality or add a bounded pre-endgame route, with an explicit node/time budget and a fresh preregistered seed block.
