# M690 Tier 1 and pilot readiness

**Date:** 2026-11-16  
**Primary family:** Compute allocation, sampling, and metareasoning (family streak 1 after M689 Root candidate generation/action support).  
**Status:** Tier 1 PASS; source/native freeze verified; pilot source seeds reserved; pilot collection pending.

The focused test suite passed 15/15 in 5.85 seconds. The durable result and log are `M-690_tier1_results.json` and `M-690_tier1_pytest.log`; result SHA-256 is `4e4c44992cb01305d4e82540b635e955f2f4cb76495462c6b0c82a893306d39e`.

The one-shot implementation freeze `M-690_implementation_freeze.json` covers 62 source/data inputs, including the loaded `scrabble_native.cp313-win_amd64.pyd`. Native binary SHA-256: `c177a760de1ef942af51d2299ac4f5087d906e646afa82c4325f1bc464b16a8b`. Freeze SHA-256: `a0c494e7c1bf25e8031818027e215f5c781fae4b84a4f88f29f13ba0085c8834`. Direct preflight verification of every frozen input and the binary passed; no pilot cohort file existed and no source-frame seeds had been used at that check.

Per the seed ledger, reserve local source seeds 6901101-6901300 for exactly 12 eligible public roots, phase quotas 4/4/4 (opening/midgame/low bag), and the one-shot parent-enforced Tier 2 feasibility check. Limits remain 30 seconds/root and 20 minutes total. Pilot telemetry contains resource and reference-stability status only, no chosen actions, rewards, reference means, opponent rack, or bag order. Development/heldout frame reservation depends on a pilot pass.

This is methodology feasibility only. It is not evidence for the PSSH hypothesis or competitive strength and does not authorize a default, champion, ladder, or EX-182 change. Reproduce Tier 1 from `mitsake/` using:

```powershell
.\.venv\Scripts\python.exe scripts\m690_validate_tier1.py
```

Next: run `scripts/m690_collect_positions.py pilot` once, then `scripts/m690_runtime_preflight.py` once. If either one-shot gate fails, retire the full pilot frame and record a disposition without opening development or heldout data.
