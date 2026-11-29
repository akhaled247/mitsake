# 2026-11-22 M867 source-population checkpoint

- M867 v03 source hashes passed (20 records), corrected seed audit passed, and focused tests passed 6/6 in 1.282s.
- One-shot runner invoked all seeds 8661001-8661128, two games per seed, 256 total, 639.581s under 900s. All profiles were balanced (32 treatment games each); source-event schema/count passed independent audit.
- Coverage gate failed: parity-common descriptor cells control 2, treatment 1; union descriptors 4 each and identical; eligible counts 9 control / 10 treatment. No root states or values persisted.
- Retire 8661001-8661128. Do not add profiles, widen frame, or replay. M865 QD remains untested.
- Champion `champion-guarded-legacy-depth1` unchanged; M794 remains latest valid competitive screen. M796 host/M815 cloud restrictions remain.
- Next M868: new three-family slate for a materially different counterexample-source method.
