# M1324 — conditional leave census preflight closeout

**Preflight passed; no candidate or strength inference.** The exact physical-tile weighting identity held in all 63 exhaustive toy cases. Twelve fresh max-score self-play boards and 6,000 independently sampled full racks completed in 22.61 seconds on this consumer machine (265 native maximum-score calls/second including board collection), under the registered 120-second budget. The census visited 714,000 physical subrack instances and emitted no board, rack, leave key, or per-leave value.

Coverage is sharply concentrated in short leaves: the sample produced 27 one-tile estimates (median 957 independent full-rack supports), 372 two-tile (median 164; 364 at support ≥20), and 3,423 three-tile (median 22; 1,829 at support ≥20). For four-tile leaves, median support was 4 and 1,906/18,412 reached 20. For five-tile leaves, median support was 1 and 206/40,583 reached 20. This supports a bounded value pilot with a fixed minimum support and portable fallback; it does not support a dense full-rack leave table at this sample size.

The conditional weights were checked against direct physical-index enumeration for every reachable leave size 1–3 in the toy bag. Board generation used native max-score self-play, not KLV2; the evaluator census also did not read KLV2. M1324 changed no engine source or champion setting. Its only advancement is a separately frozen, disjoint terminal-value pilot for this original evaluator; no fit is adopted without that test.

Evidence: `M1324_conditional_leave_census_preflight_preregistration.md`, `M1324_conditional_leave_census_preflight.json`, and `mitsake/scripts/m1324_conditional_leave_census_preflight.py`. All NWL23 inputs and derived values remained local.
