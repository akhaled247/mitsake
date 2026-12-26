# M1434 preregistration — independent reply-threat validation

## Purpose

Validate M1433's public-unseen opponent max-reply threat predictor on a disjoint, already audited Macondo v1.0.8 panel before using it to rank any moves. M1433's development panel is M1372 (231 every-fourth bag-1..14 turns). M1434 uses M1350 main-control turns, 64 completed games and 32 pairing clusters; M1350 and M1372 pairing-key sets have zero overlap.

## Frozen protocol

- Verify `M1350_main_control_audit.json` is `integrity_pass`, 64/64 games, and no integrity errors. Verify source file hashes in output.
- Pair every Search decision with the immediately following Macondo decision in the same game where public bag count before Search is 1–14. Use all eligible pairs, no outcome filtering or subsampling.
- Reconstruct the public board after Search's logged move. Sample 64 opponent racks without replacement from the public unseen tile multiset using a deterministic root-specific seed; compute legal maximum reply score with native NWL23 move generation.
- Primary: AUC for actual Macondo reply score >=50; Brier improvement over leave-one-pairing-cluster-out prevalence. Secondary: calibration bins and max-score MAE.
- Bootstrap 20,000 times by pairing key with seed 14340001. Use M1433 thresholds unchanged: AUC >=0.60, AUC 95% lower bound >0.50, and mean Brier improvement >=0.01.
- No game winner/spread is used. No strength claim, official seed use, policy fitting, or default change.
