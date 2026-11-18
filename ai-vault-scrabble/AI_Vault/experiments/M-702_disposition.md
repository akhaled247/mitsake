# M702 disposition: context-specialized symbolic endgame rankers

**Date:** 2026-11-17. **Primary family:** Evaluation, utility, and learned value/policy models (streak 1 after switching from M701 Compute). **Status:** integrity pass; preregistered advancement gate failed. No strength or production inference.

## Integrity and execution

The fresh local source frames 7020201-7020260 (development) and 7021001-7021060 (heldout) were each used once. Collection produced 51/60 development and 57/60 heldout eligible bag-empty positions. Context counts were development small 10 / large 41 and heldout small 12 / large 45; all preregistered floors passed. Exact labeling completed in 73.35s development and 190.32s heldout. Ten seed-ordered development roots passed independent recursive exact-oracle and native/Python legal-action checks. The full integrity audit passed, including disjoint seeds, complete action IDs, label maxima, position hashes, heldout/program provenance, and exact equality of global/contextual candidate-action evaluation budgets: 4,145,152 each.

The global GP and both context experts each evaluated 2,048 unique programs. The selected models were frozen before heldout labels were created. No heldout labels were used for training or selection. The context specialist package and feature extraction remain offline research code only.

## Heldout result

Global GP mean exact regret: **1.474 points/game**. Context-specialized GP: **2.684 points/game**. Registered primary difference `global regret - contextual regret` was **-1.211 points** (negative favors the global model), with game-bootstrap 95% interval **[-3.158, +0.193]**. The required treatment improvement of at least 0.5 with lower endpoint above zero was not met. Context deltas were +0.333 small-rack and **-1.622 large-rack**, so the large context exceeded the registered 1.5-point harm guardrail. Static equity mean regret was 3.684.

The numerical result does not establish that the global GP is generally superior; the primary interval crosses zero and the small context has only 12 heldout groups. It does show that this frozen hard-switch specialist package does not advance. Do not tune these heldout states or widen the context rule within M702.

## Disposition

Reject the frozen hard-context specialist package for a strength follow-up. Preserve both context programs as archived candidates, including the large-context regression. Retire all source seeds 7020201-7020260 and 7021001-7021060; no replacements, pooling, or rerun. No Macondo seeds, default/champion/EX-182 changes, or promotion claims.

## Reproduction and artifacts

- Preregistration: `M-702_context_specialized_symbolic_rankers_preregistration.md`.
- Source/native/environment freeze: `M-702_implementation_freeze.json` (embedded SHA-256 `c5cb91c8a7b5ce7950d159433575b835d059896897e68d5b4a17aaa2f616df0a`).
- Tier 1: `M-702_tier1_results.json` (8 focused tests and Python compilation pass); feature probe `M-702_feature_probe.json` checked 20 legal actions on fixture seed 7029001.
- Cohort, exact labels, and selected programs: `M-702_data/collection_manifest.json`, `development_positions.json`, `heldout_positions.json`, `development_labels.json`, `heldout_labels.json`, and `program_freeze.json`.
- Result and audit: `M-702_data/heldout_results.json`, `M-702_integrity_audit.json`.
- Frozen runner: from `mitsake/`, set `SCRABBLE_ENGINE=rust`; `python scripts/m702_contextual.py collect`, `label-development`, `evolve`, `label-heldout`, `score` in that order. The seed frames and output paths are retired; these commands are historical reproduction instructions, not authorization to rerun.
- Heldout label SHA-256: `7d813c2544eb9254193c50abba375bbe68da338319ba2bd3dcde07fcabac07b5`.

## Research update

M702 found opposite regime directions: a small-rack expert was modestly better on 12 heldout groups, while the large-rack expert was worse on 45. The hard-switch model's lack of support pooling is a plausible cause, but this is a post-result hypothesis, not a validated explanation. The next slate evaluates a partial-pooling ranker against fresh global and hard-switch baselines; M702 heldout states and labels remain excluded. Evaluation family streak is 1; if the next experiment stays in Evaluation, the following experiment must switch families under the diversity policy.
