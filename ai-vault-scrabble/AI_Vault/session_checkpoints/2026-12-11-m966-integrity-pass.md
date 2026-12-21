---
title: M-966 outcome-blind integrity pass
audience: agent
agent_load: default
date: 2026-12-11
---

# M-966 integrity (outcome-blind)

**Verdict:** `INTEGRITY PASS`. `strength_analysis` `not_started`. No scores, spreads, win rates, or wall ratios.

**Audit:** `ai-vault-scrabble/AI_Vault/experiments/M-966_integrity_audit.json` SHA-256 `8dca03565ccbcea6cb8ddc5422dd62ec2c4bbd6f4f97466b7c812a9d671e29f8` (**7584** bytes). Runner `mitsake/scripts/m966_integrity_audit.py`.

**Protocol facts (non-outcome):** panel exit **0**; UTC `2026-12-12T02:46:29Z`–`2026-12-12T04:58:42Z`; **200** complete legal games; **100** seat-swap pairs; seeds **20299575–20299674** `INVOKED_RETIRED`; helper trace **3247** rows equal Macondo decision count; `games_detail` **200/200** required Macondo BestPlay/context/helper/CPU keys; context_error only `""` or `context deadline exceeded`; BestPlay elapsed nonnegative; positive per-game wall totals; both arm wall-sum caps pass (boolean); panel elapsed under **57600** s; freeze/pins including merge `3f67e695…`; M-963 helper unused.

**Not done:** inferential strength/efficiency analysis. Do not retune. Do not reopen M-965 for outcomes. Keep M-963/M-964 traces unopened. No commit. Champion defaults unchanged. LOOP **ACTIVE**.
