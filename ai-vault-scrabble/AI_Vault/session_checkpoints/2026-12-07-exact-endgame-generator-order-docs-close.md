---
title: Exact-endgame generator-order screen — docs closeout
audience: agent
agent_load: default
date: 2026-12-07
---

# Docs closeout (no engine/tests/game/benchmark)

LOOP remains **ACTIVE**. M-958 `20299095–20299134` and M-959 `20299135–20299174` remain **RETIRED_STOP**. Next unused official seed **20299175**. No champion/default change. No NWL23 transfer. No commit.

## Generator-order (prereg before arms)

Eight same M951 bag-empty public states; `native_solve_exact_bounded_diagnostic` only; control `internal_order=0` vs treatment **4**; `root_order=0`; `streaming=False`; `tt_action_ordering=False`; `fallback_policy=0`; `preserve_completed_root_action=False`; 5 paired AB/BA; 5s; RNG **0**. 80/80 complete; fallback 0; exact score/action parity 100%. Elapsed geomean **1.461737**, paired bootstrap 95% CI **[0.963093, 3.064314]**, worst-position **17.760092**. Gates: geomean FAIL, CI FAIL, worst FAIL. Nodes geomean **1.670984**, CI **[0.996253, 4.134087]**; `alpha_beta_cutoffs` geomean **1.623050**, CI **[1.031747, 3.566016]**. **NO_CANDIDATE**. Do not retune.

Bounded diagnostic only; not production or strength evidence.

Artifacts: `2026-12-07-exact-endgame-generator-order-preregistration.md`, `...-generator-order-profile.md` / `.jsonl`.

## Next

Do not retune generator-order, streaming, MTD(f), TT action-order, or PVS. Compact-key and clone/GIL remain closed. Next distinct work is a **source audit** of a remaining integration gap after these exact-search screens, not another retune of these knobs and not a game or Macondo panel. Wire the census helper only when creating a distinct new runner (do not start a game for that helper).
