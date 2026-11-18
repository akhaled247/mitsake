# M701 disposition: per-action rollout-cost predictability

**Date:** 2026-11-17  
**Primary family:** Compute allocation, sampling, and metareasoning (streak 1; switched from M700 root candidate support).  
**Status:** Diagnostic completed with a collection protocol deviation; no strength inference.

## Collection and integrity

The first invocation (attempt 0) used seed 7010201 through a root decision, then failed while formatting candidate IDs. No cost row was persisted. Amendment 01 retired the original 7010201-0220 frame and registered fresh 7010301-0320 after a corrected encoder, Tier 1, and pre-data freeze.

Retry1 used all 20 fresh seeds once. All 20 roots completed 8 candidates × 8 full trials within the 6,000ms cap, with no fallback trials. Chosen actions were legal, Python/native candidate order matched on all roots, and cost vectors had the expected 8×8 shape. The output contains public candidate IDs and timing only; it does not contain rack or bag values. Result SHA-256: `63495a291198462018a0fa4ba177f1a2eff9a823409bae1486e34735ebb5fc72`.

## Result against preregistered criteria

First-half versus second-half per-action cost rank had median root Spearman **0.25**, mean **0.2524**, and root-bootstrap median 95% interval **[0.1071, 0.3810]**. Median maximum-to-median action cost ratio was **1.442**. Feasibility passed (20/20). The registered numerical evidence-against rule is met because median correlation is at most 0.30. The registered support rule (median at least 0.60 and interval lower bound above 0.30) is not met.

The collector warmed the lexicon/trie before the measured roots but did not execute a separate native warm-up decision before every root as the preregistration requested. Therefore the result is not fully confirmatory: treat the low repeatability as exploratory evidence against reliable early cost ranking at this resolution, with a disclosed warm-up deviation. Do not tune or train a scheduler on these rows. A new cost-predictability experiment would require a new preregistration, correctly warmed fresh roots, and a new seed frame.

## Disposition

Do not implement a scheduler based on first-half per-action elapsed time. M701 does not test action quality or general playing strength. The original seed frame 7010201-0220 is retired; 7010201 was invoked once, the remaining seeds were unused. Retry frame 7010301-0320 is retired after one collection. No replacements, Macondo seeds, default/champion/EX-182 changes, or promotion claims.

## Reproduction

- Frozen retry implementation: `M-701_retry1_implementation_freeze.json` (embedded freeze SHA-256 `cfebd52328dce6422e1d44efcfbe3a2dc512b47dedda4952771ac74a4f5f648a`).
- Retry Tier 1: `M-701_retry1_tier1_results.json` (6 focused tests passed; cargo check passed).
- Data: `M-701_per_action_cost_data.json`.
- Collector command: from `mitsake`, set `SCRABBLE_ENGINE=rust`, then run `.venv/Scripts/python.exe scripts/m701_collect_costs.py`. This command is for reproduction only; the frozen seeds are retired and the collector refuses to overwrite the existing output.
- Integrity audit: 20/20 complete; all 64 trials/root; zero fallback/cap; legal choice and native/Python order parity 20/20; public-only data audit passed.

## What the failure reveals

The M700 aggregate runtime gap did not imply that action-specific cost ordering persists across two independent trial blocks. Candidate costs were heterogeneous (median max/median ratio 1.44), but early measurements were weak predictors of later ranks. Candidate identity, rack-dependent move generation, and cache/order effects remain plausible causes; this study cannot separate them. Preserve that distinction. No same-data scheduler tuning is justified.
