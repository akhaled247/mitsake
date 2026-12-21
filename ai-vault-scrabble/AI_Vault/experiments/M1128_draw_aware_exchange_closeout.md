# M1128 draw-aware exchange screen closeout

**RETIRED / INVALID SIMULATION RULE / NO INFERENCE.** A later audit found that the M1128 runner returned exchanged tiles to the draw pool before refilling. Mitsake's `Game._exchange` draws replacements first, then returns and shuffles the exchanged tiles. The M1128 utility results are rule-invalid and must not be used to accept or reject exchange modeling. The corrected, separately preregistered follow-up is M1173: `M1173_draw_exchange_rules_correction_closeout.md`.

Twelve legal M1126 depth-2 Mitsake views from 12 distinct clusters were frozen before evaluation: four each at bag counts 45+, 20–44, and 7–19. For each view, exchange size was selected on 16 discovery worlds and compared with the recorded play on 32 held-out worlds. Hidden opponent racks were sampled only from public unseen tiles. Root refills, opponent max-score reply/refill, and our max-score counter-play were simulated with a common world seed. All simulated worlds passed 100-tile conservation; legal recorded plays were matched against generated legal actions.

Three views selected an exchange, all in the early stratum. Their held-out utility deltas were -11.81, +11.43, and -11.36; other views retained the recorded play and therefore had zero delta. Across all 12 views the mean delta was **-0.978**; the registered hierarchical 95% bootstrap interval was **[-4.709, +2.519]**. The registered +2.0 mean and positive lower confidence bound failed, and no middle/late view selected an exchange. Runtime was 29.25 seconds for the screen.

This is a small archived-position decision proxy using maximum-score replies, not a win-rate or engine-strength estimate. It falsifies the current candidate configuration on this screen; it does not establish that exchange modeling generally lacks value. No production engine files or champion defaults changed, and no match seeds were reserved or used.

Artifacts: `M1128_draw_aware_exchange_preregistration.md`, `M1128_frozen_fixtures.json`, `M1128_draw_aware_exchange_screen.py`, and `M1128_draw_aware_exchange_results.json`.
