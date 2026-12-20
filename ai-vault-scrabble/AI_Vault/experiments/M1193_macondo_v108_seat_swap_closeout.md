# M1193 Macondo v1.0.8 custom bridge seat-swap closeout

Both preregistered unpaired NWL23 games exited zero. With Mitsake in p1, Macondo recorded 13 custom turns and the adapter emitted 13 successful actions, all for player index 0. With Mitsake in p2, Macondo recorded 10 custom turns and the adapter emitted 10 successful actions, all for player index 1. Neither trace contained an error or wrong-seat row. Mean endpoint wall was 3,036.5 ms/action in p1 and 3,009.2 ms/action in p2 (including process and lexicon startup). Plumbing gate passed for both seats.

This supports the adapter for two separate unpaired games and both player indices. It does not validate `gamePairs=true`, competitive strength, or clock suitability. No game outcomes were analyzed. Development seed `118500607` is not an official match seed. Artifacts: `.tools/macondo-v1.0.8/m1193-seat1/`, `.tools/macondo-v1.0.8/m1193-seat2/`, M1193 preregistration, and `mitsake/scripts/m1186_macondo_v1_custom_bot.py`.
