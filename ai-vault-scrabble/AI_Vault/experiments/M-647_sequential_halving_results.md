# M647 sequential-halving feasibility disposition

**Status: cohort infeasible before rack-world sampling; algorithm not tested.** No utility or action-quality values were generated.

The fixed state selector produced 32 qualifying public NWL23 states from 32 games. Before rack sampling, the frozen-budget precheck regenerated the first state's E4+S8 union and found only **8 unique actions**, while M647's fixed schedule requires 12 actions to assign exactly 96 evaluations per arm. The runner stopped immediately, as preregistered. No rack worlds, training utilities, held-out utilities, bootstrap values, or strategy conclusions were generated. All M647 state seeds 64710001-64710032 are spent and retired; do not inspect later states to select a subset, retry, or replace them.

This is a candidate-width feasibility failure, not evidence for or against sequential halving. The fixed hypothesis can be tested with a width-conditional budget: for the observed E4+S8 width `k`, both arms receive `8k` training action/world calls, with a deterministic successive-halving schedule that distributes the budget over the actual `k` actions. A new preregistration and entirely fresh local seeds are required. Compute-allocation family streak is 1; M648 may stay in that family, after which the next substantive family must differ if M648 reaches streak 2.

No M643/M645/M646 action values were used, and no Macondo seeds were consumed. Next external seed remains 20271223.

## Artifacts

Public cohort: `M-647_public_state_cohort.json`. It contains 32 public-only states and no rack-world outcomes. The implementation runner stopped during its preregistered pre-value candidate-width audit. There is no implementation freeze or results panel because the fixed-width feasibility gate failed.

Public cohort SHA-256: `c3eb742a727691fafcf84482cc726a054092379950f873bc63a4cf080a154802`.
