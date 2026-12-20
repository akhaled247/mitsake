# M1189 Macondo v1.0.8 GCG player mapping integrity stop

M1189 stopped at the first GCG actor-order assertion. The public tags identified `p1=CustomBot` and `p2=HastyBot`; the external request was logged as Macondo player 0, yet its two parsed history entries ended with a `p1` move immediately before another custom-engine call. The history was `p2: H8 AUTUMN +22 22`, then `p1: 14B ANEmIAS +75 75`. This is still insufficient to identify the protocol issue because the diagnostic saved only rows matched by the strict GCG regex; other public move-line forms could have been omitted. No outcome analysis. Seed `118500603` is retired for this seedless diagnostic; it is not an official match seed.

Evidence: `.tools/macondo-v1.0.8/m1189-diagnostic/public-turn-diagnostic.jsonl` and the preregistration. Next capture all public GCG action lines after removing rack tokens, and isolate a single game without seat swapping.
