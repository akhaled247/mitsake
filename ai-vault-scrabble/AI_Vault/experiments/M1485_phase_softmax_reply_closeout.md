# M1485 closeout: phase-conditioned softmax reply depth-1 diagnostic failed

**Status: CLOSED / DEVELOPMENT GATE FAILED / NO OFFICIAL SEEDS.**

M1485 tested replacing the champion's max-score opponent reply with the
M632 phase-conditioned static-equity softmax reply (top-8 shortlist, T=6 for
projected bag >=10 else T=4) inside the champion depth-1 6x4 legacy rollout.
On 48 fresh local roots (seeds `914805001-914805120`; 192 paired
static-equity terminal worlds), the policy changed **9/48** actions
(activation gate passed) with candidate decision wall mean **299.2 ms**,
p95 **572.9 ms**, max **1,596.2 ms** (clock gate passed).

Paired terminal-proxy MP delta was **-0.02083** (95% CI **[-0.06250,
+0.01042]**) and spread delta **-2.182** (CI **[-9.682, +4.677]**). The MP and
CI gates failed; this phase-softmax depth-1 route is closed on this fresh
cohort without retuning, official seed reservation, engine/default change, or
strength claim.

Artifacts: `M1485_phase_softmax_reply_local_preregistration.md`,
`M1485_development_diagnostic.json`, and
`mitsake/scripts/m1485_phase_softmax_reply_local_diagnostic.py`.
