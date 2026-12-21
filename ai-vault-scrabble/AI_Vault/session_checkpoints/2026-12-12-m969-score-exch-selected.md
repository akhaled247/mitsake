# Session checkpoint — M-969 `score_exch` selected

**Date:** 2026-12-12. **LOOP ACTIVE.** Champion defaults unchanged.

**Mechanism:** opt-in `depth2_inner_eval="score_exch"` on serial depth-2 `equity_score_union` 12×8. Inner max_score placement; if bag ≥ 7 and keep-leave strictly beats that play's static equity, apply exchange (Macondo v0.13.9 `GenBestStaticTurn` `exchAllowed`; no GPL copy). Not M-968 retune, not EX-206/207/208, not search-root-exchanges.

**Seeds:** **20299875–20299974** `RESERVED_NOT_INVOKED`. Next unused **20299975**. Never reuse M-968 **20299775–20299874**.

**Prereg:** `ai-vault-scrabble/AI_Vault/experiments/M-969_score_exch_macondo_preregistration.md`. Launcher: `…/M-969_launch.ps1` (not started in the reservation step).

**Next:** route-required correctness gates; freeze-path hash; set `INVOKED_RETIRED`; one hidden Start-Process. No strength peek this cycle.
