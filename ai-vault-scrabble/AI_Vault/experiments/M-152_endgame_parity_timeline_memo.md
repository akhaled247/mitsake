# M-152 — endgame parity (timeline-informed)

**Extends:** `M-98_endgame_negamax_parity_note.md`  
**Timeline source:** `M-146_game_timeline_results.md` / `M-146-ex196-batch.jsonl`

## Late-game tags from replay

On EX-196 confirm seeds `20263571`–`20263578`, terminal timeline rows use phase **`late`** (bag ≤10 or playout). Largest **single-turn spread drops** on winning seeds often land at **ply 18–19** (e.g. `20263575` drop 86 at ply 19; `20263576` drop 77 at ply 18) — consistent with rack / playout pressure rather than opening movegen failure.

## EG-eligible vs Macondo simming path

| Observation | Implication for M-98 |
| --- | --- |
| Loss seeds `20263572`, `20263577`, `20263578` show mid/late swings ≥150 | Not explained by `solve_exact` alone — opponent simming + EG in Macondo may diverge before our exact solver arms |
| M-147 dual-replay **FAIL** on `20263571` | Late-game turn tags from one replay cannot be validated by rerunning the same seed for parity |
| M-98 scope | Keep **negamax / `solve_exact`** parity work **decoupled** from ladder spread until single-seed replay is stable or opponent is frozen stub |

## Tier B hook

**B3 endgame-parity:** prioritize positions with `phase=late` and `search_diagnostics.depth2_cap_hit=true` in future trace v2 harvest (M-149/150), not panel spread alone.
