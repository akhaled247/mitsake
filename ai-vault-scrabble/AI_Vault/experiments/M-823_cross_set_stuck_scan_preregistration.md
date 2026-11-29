# M823 preregistration: exact cross-set early exit for stuck-tile scoring

**Status:** preregistered before M823 implementation or state capture. Default-off research path. No champion/panel changes.

## Motivation and source transfer

M822's registered conservation-aware leaf did not improve Macondo action agreement (6/8 in both arms) and cost a paired geometric 1.468x process CPU at width24. Post-run diagnosis found zero root stuck face value on all eight M822 states and identical root actions. The independent Macondo v0.13.9 source at commit `8a2a24b89445e52162b37ff850e2c1f944fca797`, `endgame/negamax/heuristics.go`, supplies a useful efficiency mechanism: scan legal one-tile cross sets first; when every positive-score opponent rack face can play singly, stuck fraction is exactly zero and full-rack move generation can be skipped. If any face cannot play singly, fall back to complete move generation because a face may be playable only as part of a longer word.

Reimplement the cross-set scan from Mitsake's board anchors and packed cross masks. Do not copy Macondo code. Preserve M822's full-move-generation implementation as the control.

## Hypothesis and falsification

The fast scan returns the same stuck fraction as exhaustive full-rack legal-placement coverage for every state, while reducing geometric paired process CPU by at least 10% on a fresh bagless cohort. It must not lower median completed depth or increase fallbacks under equal 6,000ms decision caps. A fraction mismatch is a correctness failure. Failure of the CPU/depth/fallback conditions rejects this optimization at the tested settings. This is a mechanism/runtime diagnostic, not a strength claim.

## Frozen implementation

- Add a separate `bagless_horizon_conservation_fast_scan` flag, false by default. It is legal only when `bagless_horizon_conservation` is enabled on the existing Rust bagless route with width24, one worker, exact threshold6, depth2, `equity_score_union`, and 6,000ms cap.
- For an opponent rack with zero total face score, return fraction zero without move generation. Otherwise scan empty anchor squares (center on an empty board) and intersect both packed cross masks. For each positive-score rack face, record whether an allowed letter permits a legal single-tile placement. If every positive-score face is found, return exact zero. If any is absent, use the existing full-rack legal-action scan, which captures tiles playable only in longer words. Cache score pairs by existing decision-scoped StateKey with the 65,536-entry cap.
- Correctness fixtures compare the optimized fraction to exhaustive legal-placement face coverage across horizontal/vertical cross constraints, blank placements, duplicate faces, isolated single-tile plays, and a multi-tile-only playable face. Also verify zero-score racks, cache parity, and score/action invariance when fractions are identical.
- Build the release extension; run focused native/Python tests and M823 preflight before capture.

## Cohort and evaluation

- Capture exactly eight legal bag-empty 7-10 total-rack-tile positions from fresh local seeds `8230101-8230120`; no M822/M816/M819/M821 states or retired seed blocks. Capture cap 300s, total runner cap 600s, no replacements.
- Both arms use width24, conservation enabled, one worker, identical per-pair SearchAgent seeds, candidate pool, and 6,000ms decision caps; control uses full-move-generation fraction, treatment enables exact cross-set early exit. Alternate arm order.
- Record moves, legality/tile invariants, completed depth, nodes, fallbacks, wall, process CPU, capture seed provenance, and control/treatment action/value parity where same-depth results are available. No Macondo calls are needed for this implementation-equivalence experiment.
- Require eight complete legal pairs. CPU gate is geometric paired treatment/control process-CPU ratio <=0.90; median treatment depth must be no lower and fallbacks no higher. Report all per-state timings regardless of gate. No p-value, strength inference, tuning, or cohort reuse.

## Scope, source, and reproduction

Local Windows only; at most 20 capture seeds/300s, 16 Mitsake decisions x 6s, and a 600s total runner deadline. No official seeds, cloud, full games, promotion, production default, or champion change. M796 full-panel host stop and M815 cloud-rights boundary remain.

Source: [pinned Macondo `heuristics.go`](https://github.com/domino14/macondo/blob/8a2a24b89445e52162b37ff850e2c1f944fca797/endgame/negamax/heuristics.go); GPL-3.0 mechanism reference only, no source copying. Local checkout: `.tools/macondo-v0.13.9-context-bound/endgame/negamax/heuristics.go` at the same commit.

Reproduce from `mitsake/`: `scripts/m823_cross_set_stuck_scan.py --preflight`, then run that script once. Refuse overwrite; write capture, source freeze, progress, result, and manifest under `AI_Vault/external_runs/M823/`.
