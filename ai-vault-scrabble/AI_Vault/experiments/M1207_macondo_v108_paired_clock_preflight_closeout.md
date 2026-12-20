# M1207 Macondo v1.0.8 paired clock preflight closeout

**Verdict: INTEGRITY STOP; adapter identity/seat mapping remained inconsistent. No strength inference or outcome inspection.** The one-pair seedless run at development seed `118500619` emitted 24 clock rows and 12 successful worker actions, then Macondo stopped with `GCG next actor mismatch: expected custom player 1, got 0`. The source-history actor order and player-name tag disagree in the paired run. Seed retired; no game outcome analyzed.

The parser now trusts the alternating actor order in a nonempty GCG history and the request's current rack, using the player-name tag only when there are no moves. The focused adapter suite passes 7/7. This changed rule is being checked prospectively under M1208 with a fresh development seed.

Evidence: `.tools/macondo-v1.0.8/m1207-paired-clock-preflight/`; source `mitsake/scripts/m1186_macondo_v1_custom_bot.py`; focused suite `tests/test_m1186_macondo_v1_custom_bot.py`.