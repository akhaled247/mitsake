---
title: M-957 POST_HOC_DEVELOPMENT 8x12 budget reshape
audience: agent
agent_load: default
date: 2026-12-06
---

# M-957 budget reshape close

POST_HOC_DEVELOPMENT on consumed M-957 public positions 20298795–20298814. No new games, no seed reservation, no official benchmark, no engine/default edit, no commit. Did not overwrite M-957 freeze/raw/analysis/completion.

Reporting-only rewrite: binary `support_contains_union_48_best` summaries now use two-sided 95% Wilson (M948), not unbounded Student-t. Point estimates unchanged (20/20 = 1.0; 19/20 = 0.95). Production Wilson **[0.838875, 1.0]**; candidate Wilson **[0.763869, 0.991119]**. Limitations no longer claim engine mismatch: recorded `engine_matches_m957_freeze=true` and empty mismatch map. Other summary numbers unchanged; verdict still not plausible (`support_loss`, `extra_work`); no adoption.

Artifacts: `mitsake/scripts/m957_budget_reshape.py` SHA-256 `868215d6e1675b45d2f986a6f30103682083eca2024267d3e511d178b31702e3`; `experiments/M-957/budget_reshape.json` `f37f46df699f8fdcb6d9c2b609b1b0007e75789eb106d1989a8773a810ac3d91`; `budget_reshape.md` `7569799a04cf34e2574d6ade6f7e5c19e92179689fa1c050ed2774d9d12bfc26`. Focused `--self-test` PASS. Next unused official seed still **20298715**.
