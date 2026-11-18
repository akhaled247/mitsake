# M721 disposition / M722 continuation checkpoint

**Current initiative:** NWL23-MACONDO-ELITE. **Active experiment:** M722. **No production defaults, champion, or EX-182 changes.**

## Verified M721 state

- Frozen M719 pairwise ranker transfer tested once on 20 fresh SearchAgent roots, collected from 30 games.
- Tier1, full 1,536-call seed-free runtime, source/native freeze, cohort integrity, all 30,720 target calls, and 10,000-resample root bootstrap completed.
- Pairwise minus equity regret +0.765/root (95% CI [-0.088,+1.824]); pairwise minus frozen M714 ridge +0.093 ([-0.273,+0.504]). Result INCONCLUSIVE; no strength claim.
- Retired used seeds 7210201-7210230 and unused 7210231-7210500. Do not reuse M721 roots, values, or fixtures.
- Main artifacts: `experiments/M-721_disposition.md`, `M-721_target_analysis.json`, `M-721_target_results.json`, `M-721_target_rows.jsonl`, `M-721_target_cohort.json`, `M-721_implementation_freeze.json`, `M-721_seed_disposition.json`.

## Active M722 preregistration

M722 asks whether a fixed discovery-call budget is better spent broadly across all legal moves or deeply on the top-12 equity shortlist. Both arms get 4,800 discovery calls/root; each picks its move using discovery worlds only. Independent common 128-world validation evaluates the two chosen moves. Target frame 7220201-7220500 is not reserved.

## Exact next actions

M722 has started: `m722_equal_call_screen.py` implements exact 4,800-call per-arm allocation, stable finite-value selection, paired 128-world summary, and a pre-call result shell. `pytest tests/test_m722_equal_call_screen.py -q` passes 9/9. This is a helper/schema gate only; native parity and runtime are not yet validated.

1. Add M722 Tier1 tests for Python/native full-legal ordering and top-12 prefix parity, shared discovery worlds, disjoint validation streams, and actual evaluator call counts.
2. Implement public-only SearchAgent fixture and target collectors with frozen M721 Rust config; no private rack or ordered bag in artifacts.
3. Validate complete result serialization before the first native value call. Test the 4,800-call screen plus 256-call validation path on one deterministic synthetic root.
4. Run the fixed seed-free fixture pool 7220001-7220020. Stop on no eligible root or any registered cap/integrity failure; no replacement.
5. If the full one-root runtime is under 180s and all gates pass, freeze every source/config/environment/native input, then reserve the target frame and collect once.

The source research notes in `experiments/M-721_post_disposition_three_family_slate.md` record official Macondo mechanics/changelog links, the transferred mechanism, evaluation limits, and no-code-copy provenance.
