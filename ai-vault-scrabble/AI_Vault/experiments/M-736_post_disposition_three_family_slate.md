# M736 post-disposition three-family slate

**Date:** 2026-11-19. M736 Search structure / endgame gate passed with exact scalar parity and a 5.386x median batch throughput ratio across six local fixture roots. The result is performance feasibility only; it does not establish stronger play. Search-family streak=1. Compare distinct next mechanisms:

| Candidate | Primary family | Evidence and mechanism | Potential impact | Cost / uncertainty |
|---|---|---|---|---|
| Put the batch evaluator in an opt-in move policy and compare it to the champion against Macondo simming at equal decision clocks | Search structure / endgame | M736 demonstrates bit-exact common-world depth-2 values with >=3.50x per-root speedup. M735 found possible but uncertain regret in the actual champion move. The candidate can use the added throughput for more worlds and a richer fixed action support. | High and directly measurable on the primary ladder. | Medium-high; online root generation and deadline handling must pass before any Macondo seed. The fixed max-score reply remains an approximation. |
| Update opponent rack particles from observed plays under one fixed action-likelihood model | Belief state / hidden information | M704 showed action-likelihood prediction signal; M729's joint rack/policy model missed its warmed latency gate. A fixed-policy factorization is structurally simpler and could improve hidden-rack beliefs. | High if inference remains calibrated and fast. | High runtime and particle-degeneracy risk. |
| Revisit policy-conditioned replies against HASTY/SIMMING with a smaller external screen | Opponent action/reply | M732/M734 did not adjudicate the strength hypothesis because of helper/timeout failures; the causal mechanism remains open. | High for ladder play. | High dependence on Macondo helper health; repeated family only after a new diversity slate. |

## Selection

Select the opt-in batched move policy as M737 Search structure. First implement a bounded `BatchDiagnosticAgent` with at least one complete common-world batch, safe champion fallback, and a hard 1,200ms decision limit; validate legality, finite values, action parity and runtime on fresh local fixtures. Only after the local gate, preregister a fresh paired Macondo simming comparison at equal 1,200ms clocks. This is a new policy that uses M736's verified throughput mechanism; no M735 holdout value or root is reused. M736 and M735 artifacts remain closed to tuning beyond their archived aggregate findings.
