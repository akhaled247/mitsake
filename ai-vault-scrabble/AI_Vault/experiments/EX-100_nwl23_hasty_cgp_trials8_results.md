# EX-100 — NWL23 formal rung 1 Track B (trials=8 vs `macondo-hasty-cgp`)

| Metric | Value |
| --- | --- |
| Mean spread | **−50.3** (95% CI −111.7 to +11.1) |
| W–D–L | 3–0–7 |
| Score rate | 0.30 |
| `classify_prefix_panel` | **crushed** |
| Wall | 38.2 s |
| Kwargs | depth-1 @ 2500 ms, **trials=8**, candidates=6 |
| Oracle | `cgp_bot` / `HASTY_BOT` |
| Seeds | `20262421`–`20262430` |

Artifact: `bench-external/EX-100_nwl23_hasty_cgp_trials8_20262421_10games.json`

**Ladder:** formal rung 1 **not cleared**; **worse** than EX-099 (−26.3, ambiguous). Trials=8 is **rejected** for this rung pending new hypothesis. Next: improvement loop (non–depth-2, non–trials-8 single knob) or policy/equity audit vs `BestPlay(HASTY_BOT)` — not lua HASTY; level5 formal and N-7 remain gated.
