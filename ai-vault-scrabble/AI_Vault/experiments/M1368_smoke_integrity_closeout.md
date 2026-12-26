# M1368 closeout — SIMMING smoke stopped on clock integrity

**Disposition: integrity stop, no strength inference.** The registered smoke seed 20303106 is `INVOKED_RETIRED`; main seeds 20303107–20303126 remain `RESERVED_NOT_INVOKED`. Game results and spreads were not analyzed.

The pinned Macondo v1.0.8 runner initialized `SIMMING_BOT` and produced both seat-swapped games. The turn log recorded 46 decisions. Mitsake's 23 decisions had maximum wall time 1,287.322 ms and zero over 2,050 ms. Macondo's 23 decisions had ten over 2,050 ms, maximum 129,314.007 ms. This fails the preregistered blind smoke clock gate.

The configuration error is now identified from the pinned v1.0.8 source: `AutomaticRunnerPlayer.SimStopCap` is an upper limit on rollout count, not a millisecond deadline. Thus setting it to 2,000 did not constrain SIMMING's wall time. The 129.3 s record shows the current runner configuration is not a fair 2 s actor-clock comparison. No timing threshold or result criterion was changed after observing the smoke.

The local NWL23 assets remained local. The source and asset freeze is in `M1368_source_freeze.json`; raw smoke clocks and process records are retained in `M1368_smoke_integrity.json` and the listed evidence files. A future SIMMING comparison needs a genuinely enforced Macondo decision deadline and a fresh preregistration/seed block.
