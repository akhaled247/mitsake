# Session 231 ? M-397 adverse gate failure

Corrected M-397 replay completed 40 root attempts on the audited M-396 trace. 33 roots completed; 7 hit the 120s cap and were reaped within 0.06s; zero implementation errors. Registered minimum 30 was met. Protected minus narrow holdout regret: +4.847 points; root-bootstrap 95% CI [+2.141,+7.861]. The gate failed in the adverse direction. This is exploratory reused-state move-regret evidence, not independent confirmation or playing strength.

No per-move identities or full candidate values were persisted, so the cause is unresolved. A plausible mechanism is noisy challengers displacing the core after sparse sampling; test it rather than assume. Next M-398: preregister confidence-gated challenger displacement using paired common worlds on these development roots with fresh RNG labels. Confirmation must use new roots and unchanged promotion court.
