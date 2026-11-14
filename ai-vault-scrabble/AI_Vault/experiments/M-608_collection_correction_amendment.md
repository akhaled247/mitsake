# M608 collection correction amendment

The first collection launch on seeds 20270413-20270432 was stopped after the turn stream showed a 344-second Macondo decision. The launcher omitted the frozen M605 runtime environment: `MACONDO_CGP_BOT_TIMEOUT_SIM=12`, one simulation thread, pinned helper path, `MACONDO_BOT_MASTER_SEED`, NWL23, and ONNX runtime. No complete panel artifact was produced. Preserve the 71-row partial turn stream and original freeze as invalid; do not analyze moves, scores, rack contents, or reuse these seeds.

The preflight command that failed on a relative path ran before starting a game. The subsequent run did start games, so the entire original 20-seed block is retired.

## Corrective collection

The hypothesis, 20-game target, Macondo SIMMING_BOT opponent, SearchAgent EX-182 union settings, acting-rack telemetry, public-state selector, eligibility minimum, and predictive metrics remain unchanged. Reserve a new block, 20270433-20270452. Before launch, explicitly set the complete environment recorded by the M605 corrected collection freeze: Rust engine, v0.13.9 opponent label, explicit v0.13.9 CGP helper, 12-second outer timeout, one thread, fixed Macondo master seed, NWL23, and pinned ONNX runtime. Freeze these values and absolute paths in a separate retry1 manifest before collection.

The new run is a separately identified corrective collection, not a retry on or pooling with the retired block. No prediction or outcome analysis has been done on the partial records.
