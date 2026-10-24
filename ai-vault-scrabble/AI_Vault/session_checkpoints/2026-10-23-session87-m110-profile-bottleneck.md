# Session 87 — M-110 EX-182 profile bottleneck

**Date:** 2026-10-23  
**Slice:** M-110 (S-ENGINE-CORE-V2 session 1)  
**Git:** `4a22c28` (dirty)

## Done

- Retargeted `profile_union_court_cap_hits.py` to frozen **EX-182** court (k=12).
- Extended `profile_search_three_positions.py` CLI for court kwargs + NWL23 lexicon.
- Ran rust profiles; wrote `AI_Vault/experiments/M-110_profile_bottleneck_memo.md` + JSON artifacts.
- **Binding (in-process):** depth-2 **rollout / cap-hit** (self-play cap-hit **71%**). **Binding (panels):** **Macondo wall** (~94% of EX-182 10g bench wall).
- `pytest` exit **0** (profile script touch).

## Next

- **M-111:** GADDAG go/no-go memo vs D-003/D-008 using M-110 evidence.

## Packets

```text
STAT|id=M-110|status=PASS|bottleneck=rollout_cap_hit;macondo_wall_panels|memo=M-110_profile_bottleneck_memo.md|rev=4a22c28|dirty=1
DONE|id=M-110|status=PASS|next=M-111|pytest=0|artifacts=M-110_profile_bottleneck_memo.md
```
