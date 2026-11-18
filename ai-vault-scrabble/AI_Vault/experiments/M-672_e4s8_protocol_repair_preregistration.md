# M672 preregistration: E4+S8 panel protocol repair

**Status:** Preregistered before implementation, source freeze, and seed reservation. M672 is a protocol-corrected continuation of M671 under the explicit Research Diversity Policy exception; it does not retune the playing mechanism.

**Primary family:** Root candidate generation/action support (same frozen M671 hypothesis; no M671 mechanism data). **Secondary:** Runtime/measurement infrastructure (CLI correction). Family streak is unchanged by the failed M671 launch. If M672 completes the substantive panel, this root-support family advances the streak to 1 after the prior Search/endgame substantive experiment.

## Exception and frozen hypothesis

M671 failed before the first game because its runner supplied unsupported `--search-engine rust` to `ex043_macondo_panel.py`; that runner already sets `SCRABBLE_ENGINE=rust`, the supported backend selector. No gameplay or outcomes occurred. M671's full screen and conditional-confirm seed blocks are retired. This meets the policy's protocol-repair exception: remove only the invalid argument, preserve the M671 E4+S8-vs-champion hypothesis, both configurations, 1,200ms maximum cap, sample sizes, paired analysis, screen futility rule, confirmation gate, one-attempt rule, and stage wall caps. No M671 or historical cohort outcomes are used.

Hypothesis remains: the frozen current-checkout `equity4_score8_budget96` treatment improves paired spread over `champion-guarded-legacy-depth1` against NWL23 Macondo v0.13.9 `SIMMING_BOT`, under equal maximum 1,200ms per-decision caps. This is an exploration/adoption diagnostic, not formal EX-182. Inference is limited to the fresh frozen M672 implementation.

## Frozen criteria and attempt

- Screen: five paired games per arm, fresh seeds **20296153-20296157**, control then treatment, 7,200-second combined wall cap.
- Conditional confirmation: 20 paired games per arm, fresh seeds **20296158-20296177**, 14,400-second combined wall cap. It may run only after screen integrity passes and the futility rule does not trigger.
- Screen futility: all five treatment spreads are negative and their mean is <= -40; if true, retire confirmation unused.
- Confirmation primary: paired treatment-minus-control mean spread, two-sided paired t 95% CI (df=19); evidence for adoption review requires mean >= +8 and lower CI >0. Upper CI <0 is evidence against; otherwise inconclusive. No automatic promotion.
- One attempt per stage; no retries, replacements, pooling, or M671 seed reuse. Any launch/integrity/timeout failure retires the affected M672 block. If screen fails, retire conditional confirmation unused.
- Both arms use Rust via `SCRABBLE_ENGINE=rust`, NWL23, `max_score` replies, legacy utility, exact endgame threshold 6, 1,200ms rollout cap, same opponent/helper/runtime, and frozen M671 parameters. No other code or setting changes.

## Required prelaunch gates

Before either panel: implement a new M672-specific runner/analyzer/freeze; omit the unsupported CLI option without editing M671 frozen files; run `ex043_macondo_panel.py --help` and assert every emitted argument is accepted (or use a fail-closed parser validation); focused analyzer and command-construction tests; build/verify Rust backend and all frozen source/runtime hashes; validate fresh seed ranges; create an immutable M672 source/runtime freeze and append seed reservation. A one-game smoke is prohibited because it would consume panel seeds; use CLI-only validation. Do not launch until all gates pass.

The original M671 results are invalid due to launch failure and are not combined with M672. No data are reused. No champion/default/EX-182 change absent a later independent adoption review.
