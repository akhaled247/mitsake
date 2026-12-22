# M1337 — value of preserving a completed exact root incumbent

## Question and data

When bounded exact search reaches its decision deadline before solving every root action, does returning the best fully completed root action improve on the existing static legal fallback? M1336 exposed the condition on 13/20 calls, but did not evaluate any actions. This is a development diagnostic on the same 20 outcome-blind bagless public roots; it is not an independent confirmation cohort or a strength panel.

Use the exact M1336 root-selection code and source records, with the 120 M1332 roots excluded. M1336 threshold-8 incumbent-off actions must reproduce exactly before values are opened. Public unseen tiles equal the full opponent rack because the bag is empty. No M1331 match outcome fields or actual historical hidden data may be read.

## Arms and analysis

At each root, use the same per-root seed and 2,000 ms deadline for: current threshold-6 search; threshold-8 exact with `preserve_completed_root_action=False`; and threshold-8 exact with it enabled. The only candidate difference is the existing incumbent-preservation flag. Record action, exact completion, fallback, nodes and elapsed time.

For every distinct selected action, force it in the reconstructed bagless game and solve the remaining game with the native bounded exact solver, 10,000 ms cap and threshold 8. Require exact completion for every evaluated action. Identical actions share the same exact continuation. Score each root by terminal match points and spread. Keep all 20 roots, including unchanged actions, and cluster by source seed.

## Frozen gates

First require exact 20/20 reproduction of M1336 threshold-8 incumbent-off actions. Require exact completion of all distinct forced continuations on all 20 roots before aggregate analysis. Compare incumbent-on against incumbent-off as the primary contrast; threshold-6 is the current-policy reference. Report paired W/D/L transitions, mean match-point and spread changes, and a 20,000-resample paired root-cluster bootstrap (seed 13370101).

Advance to a new independent public-root development cohort only if incumbent-on improves match points over incumbent-off, the 95% bootstrap interval lower bound is above zero, at least three roots change, and mean spread is nonnegative. Otherwise close without a strength inference or default change. This reused-root diagnostic can only motivate independent confirmation.
