# M624 post-disposition research slate

M624 found the current pointwise stop rule saves substantial work only at a large synthetic gap; its usefulness gate failed, and the small-gap conditional wrong-stop interval exceeded 5%. The current family streak is **1 in Compute allocation / metareasoning**. Candidate families:

| Candidate | Primary family | Evidence / information value | Potential impact | Cost | Uncertainty |
|---|---|---|---|---|---|
| M625: test an anytime multiple-arm confidence-sequence stop rule against fixed-budget selection on fresh bounded IID samples | Compute allocation / metareasoning | Directly targets M624's repeated-look error and M620's pointwise-S.E. limitation; evaluate safety and power together | Medium-high if it safely stops at moderate gaps | Low-medium; Python simulation first, native only after gate | High; valid bounds may be too conservative at 64 trials |
| M626: dual-bound TT plus value-informed MTD(f) on fresh exact states | Search structure / endgame solving | M622 treatment completed two fewer calls than baseline and had mixed per-state throughput | Potentially high for exact endgame feasibility | High; native TT change and fresh cohort | High; TT reuse gain is unproven |
| M627: one predeclared 40-pair empirical-W/D/L evaluation block on fresh seeds | Evaluation / utility | M623's +37.45 point estimate had CI [-12.61,+87.51]; M616 was exploratory | High if relative move utility generalizes to match outcomes | Very high; likely >1 hour and multiplicity-aware protocol | High; follow-up selection is informed by M623's positive estimate |

**Selection:** M625. A confidence-sequence candidate addresses the observed repeated-look/conditional-error concern while keeping M624's useful-compute question explicit. First test only in simulation, with new seeds, fixed bounds and threshold, and a preregistered joint error/power gate. Do not implement it in the production allocator unless the simulation shows a useful regime and correctness is independently established.
