---
title: Exact-endgame MTD(f) and streaming screens — docs closeout
audience: agent
agent_load: default
date: 2026-12-07
---

# Docs closeout (no engine/tests/game/benchmark)

LOOP remains **ACTIVE**. M-958 `20299095–20299134` and M-959 `20299135–20299174` remain **RETIRED_STOP**. Next unused official seed **20299175**. No champion/default change. No NWL23 transfer. No commit.

## MTD(f) (prereg before arms)

Eight same M951 bag-empty public states; bounded diagnostic; control `root_order=0` vs treatment **14**; `internal_order=0`; `streaming=false`; `tt_action_ordering=false`; `fallback_policy=0`; 5 paired AB/BA; 5s; RNG **0**. 80/80 complete; fallback 0; exact score/action parity 100%. Elapsed geomean **0.745165**, paired bootstrap 95% CI **[0.417883, 1.161526]**, worst-position **1.687382**. Gates: geomean PASS, CI FAIL, worst FAIL. Nodes geomean **0.970321**, CI **[0.450662, 1.785578]**. **NO_CANDIDATE**. Do not retune.

## Streaming (prereg before arms)

Same eight states; `root_order=0`; `internal_order=0`; control `streaming=false` vs **true**; `tt_action_ordering=false`; `fallback_policy=0`; 5 paired AB/BA; 5s; RNG **0**. 80/80 complete; fallback 0; score/action parity 100%. Elapsed geomean **0.976530**, CI **[0.645075, 2.013240]**, worst-position **10.986793**. All elapsed gates FAIL. Nodes geomean **1.670984**, CI **[0.996253, 4.134087]**; generated-actions geomean **0.333618**, CI **[0.203315, 0.653780]**; cutoff/interruption ratios undefined. **NO_CANDIDATE**. Do not retune.

Bounded diagnostic only; not production or strength evidence.

Artifacts: `2026-12-07-exact-endgame-mtdf-preregistration.md`, `...-mtdf-profile.md` / `.jsonl`; `2026-12-07-exact-endgame-streaming-preregistration.md`, `...-streaming-profile.md` / `.jsonl`.

## Next

Remaining distinct exact-search knob: bounded `internal_order=4` (preserve generator order instead of sorting history); screen separately. Do not retune MTD(f), streaming, TT action-order, or PVS.
