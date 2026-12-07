---
title: Search-root-exchanges preregistration and seed reservation
audience: agent
agent_load: default
date: 2026-12-06
---

# Search-root-exchanges prereg (RESERVED_NOT_INVOKED)

Prereg created: `experiments/2026-12-06-search-root-exchanges-preregistration.md`. Status **PREREGISTERED**, not FAIL. Implementation checkpoint `2026-12-06-search-root-exchanges.md` left unchanged.

## Reservation

Two lifecycle rows appended, both **RESERVED_NOT_INVOKED**. No status change on prior CONSUMED/RETIRED rows. Next unused official seed **20298975** (absent from the lifecycle table).

## Overlap check (read-only, before rows)

Harness `ledger_overlap_error` + `artifacts_already_use_seeds` (skip 0-byte; BOM-aware; no JSON rewrite): no lifecycle-row collision and no experiment-JSON seed-field hit for 20298895–20298974. Last existing row was 20298855/40/CONSUMED. `TASK.md` then named **20298895** as the unique next unused official seed.

## Hybrid baseline plan

Same current Python snapshot + frozen pre-exchange `.pyd` (fused KEEP zip `BENCH-fused-word-score-candidate.zip` SHA-256 `88bf1b05e0cca275e8f53189afb380cb4ce7cd5bf1b18c3641a074e3c27424ce` may supply that native). Candidate: new `.pyd` + `--candidate-search-root-exchanges`. Opening-2LS not a baseline. Identity caveat: current tested correctness-gate snapshot; baseline match identity unproven vs 20298311–20298314.

## Gates (fixed)

Keep only if all hold: paired `score_rate_delta` mean>0 and 95% CI lower>0; wall geomean≤1; legal_plays/sec ratio point ≥1; tests pass; Python members byte-identical and native differs; opt-in/default off. Missing metric = fail. No Macondo/promotion. **EX-218 not repeated.**

## This session

No pytest, cargo, maturin, match, or seed invocation. No consume. No git add/commit/reset. Unrelated dirty tree preserved.
