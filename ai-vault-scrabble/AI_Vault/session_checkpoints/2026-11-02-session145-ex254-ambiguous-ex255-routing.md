# Session 145 — EX-254 disposition and EX-255 routing

Date: 2026-11-02  
Initiative: `NWL23-MACONDO-ELITE`  
Rung: 13 remains blocked; no promotion.

## EX-254 outcome

DESPOT-lite treatment confirm on seeds 20264946–20264955: mean spread **+4.0**, 95% CI **−77.5 to +85.5**, score rate **0.60 (6–4)**. Matched spread control on 20264956–20264965: mean **−41.6**, 95% CI **−104.9 to +21.7**, score rate **0.40 (4–6)**. Treatment-control difference **+45.6**, approximate Welch 95% CI **−64.9 to +156.1**. Classification: ambiguous discovery evidence. EX-254 cannot clear rung 13.

Treatment fidelity passed at 114/116 decisions in panel diagnostics and 109/112 mirrored replay decisions. Treatment cap-hit fraction was 0.5763; control was 0.6466. Treatment selected policy on 116 decisions, with 6,958 complete scenarios, 104,337 observation branches, 15,780 merged assignments, 2,250 selected continuation branches, and 4,500 branch-penalty points. Hasty guardrail on 20264966–20264970: **+28.6** (95% CI **−61.9 to +119.1**), rate .60 (3–2), no collapse indication.

All treatment/control confirm and guardrail panel games have mirrored timelines. The treatment timeline contains 232 turns, the control 226, and guardrail 120. Replay final spreads frequently diverged from live results; timelines support move and fidelity forensics only.

Artifacts: [EX-254 results](../experiments/EX-254_despot_sparse_policy_results.md), [treatment confirm JSON](../experiments/bench-external/EX-254_treatment_confirm_20264946_10games.json), [control confirm JSON](../experiments/bench-external/EX-254_control_confirm_20264956_10games.json), and guardrail JSON/timelines under `experiments/bench-external/` and `experiments/traces/`.

Code/test state: experimental implementation is on dirty worktree at HEAD `24f491e0f00b1419b2217c6eb2da1fdd974bd466`; no commit. Pre/post implementation full pytest passed **469 passed, 1 skipped**; Rust release tests passed **38/38**, and `maturin develop --release` succeeded. JSON git revision does not include the dirty implementation.

Before starting EX-255 implementation, the full pytest baseline passed again: **469 passed, 1 skipped in 533.43s**. No EX-255 engine code has been changed yet.

## Next iteration

M-270 surveyed AR-DESPOT anytime branch-and-bound. EX-255 preregisters bound-guided expansion under a matched 6,000 ms court, keeping EX-254's branch penalty and scenario count fixed. Fresh treatment/control screen, confirm, and guardrail blocks `20264976–20265010` are registered before preregistration/implementation. See [M-270 survey](../experiments/M-270_despot_bound_guidance_survey.md) and [EX-255 preregistration](../experiments/EX-255_bound_guided_despot_preregistration.md).

Continue the exploration loop under the owner-approved post-EX-239 policy. The official promotion court remains EX-182; ladder thresholds and quality floors are unchanged.
