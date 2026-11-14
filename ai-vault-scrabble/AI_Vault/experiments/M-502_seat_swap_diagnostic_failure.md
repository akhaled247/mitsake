# M502 failure: wrong Macondo helper executable

M502 was stopped before the paired cohort completed. Although `MACONDO_BOT_DECISION_TIMEOUT_SEC=1.2` and `MACONDO_BOT_SIM_THREADS=1` were set, the panel resolves the helper through `MACONDO_CGP_BOT_EXE`; without that override it selected the default `macondo-cgp-bot.exe`, not the M500-frozen `macondo-cgp-bot-v0.13.9-cgo-1p2.exe`. The default binary does not implement the decision-time override, and observed Macondo decisions were about 5.8 seconds rather than the frozen ~1.2-second regime.

- Retire all seeds 20268878-20268977; do not reuse them.
- One game completed and the paired second game was partial when stopped.
- Preserve `M-502_turns.jsonl` (32 rows); no aggregate results JSON exists.
- No paired analysis or strength inference was performed.
- This is a helper-selection/configuration failure, not evidence for or against the seat-asymmetry hypothesis.

Corrective action: set `MACONDO_CGP_BOT_EXE` to the exact frozen cgo-1p2 helper path, in addition to the decision timeout, thread setting, ONNX path, and model name. Freeze and verify the executable path before a fresh M503 reservation.
