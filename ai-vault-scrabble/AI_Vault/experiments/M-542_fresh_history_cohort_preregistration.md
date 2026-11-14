# M542 preregistration: fresh public-history cohort

**Date:** 2026-11-13. **Class:** data collection for inference mechanism research; not a strength comparison.

## Purpose and hypothesis

Collect a genuinely unopened set of complete public turn histories so the corrected GCG reconstruction and any deadline-aware rack-inference mechanism can be assessed without reusing M530 states. Hypothesis: the frozen Macondo v0.13.9 panel harness will yield usable exact-parity public histories on five fresh NWL23 games. This collection does not compare algorithms or evaluate strength.

## Frozen collection

- Reserve seeds **20269698-20269702** (five games), the next unused block after M530. One EX-182 Mitsake game per seed versus Macondo v0.13.9 `SIMMING_BOT`; no paired arm, retries, replacements, pooling, or candidate selection during collection.
- Retain M530 collection settings: 3s Macondo decision context; Mitsake Rust engine, 3000ms total deadline/cap, 750ms reserve, 8 trials, 12 candidates, depth2, exact endgame threshold6, `equity_score_union`, legacy rollout utility, one Macondo simulation thread, explicit NWL23. Distinct M542 deterministic master seed.
- Preserve the full panel, turn JSONL with search racks, combined log, and supervisor. Hard wall cap 3600s. Stop on cap/failure and retire the block without replacement.
- Freeze collector, panel harness, engine code/binary, helper, lexicon/runtime and this preregistration before collection. After collection, audit completion and exact replay/parity before selecting any inference states. All states remain a discovery cohort; no promotion claim.

## Gates

Usable cohort requires all five terminal games, zero collector failures/truncations, exact panel replay, and complete required public turn records. If the gate fails, diagnose and preserve the block; do not rerun it. Next inference experiment must be separately preregistered and use only qualifying states under its frozen rules.
