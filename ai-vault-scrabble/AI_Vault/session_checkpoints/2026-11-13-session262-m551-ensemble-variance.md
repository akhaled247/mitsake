# Session 262 - M551 posterior ensemble variance

M550 found 6s inference increased sim counts9/9 but per-state LiftBits improved5/9; gate7/9 failed. M551 ran five independent inference seeds on each of nine opened M548 states (45 calls), exact parity45/45, no process timeouts. Five-seed ensemble LiftBits were positive7/9 but exceeded the original single-run M548 result only5/9, failing the registered second criterion. Multiple states changed sign by seed; state variability was substantial. This supports Monte Carlo noise but does not show a useful ensemble policy or strategic benefit. No defaults/champion change.

Next M552: test whether uncertainty in posterior estimates changes action rankings/value on held-out states. Do not multiply inference compute by default. Need a concrete action-level oracle/metric under equal total compute; inspect Macondo move details and exact-rack evaluator path, preregister before selecting new positions. Next unused competitive seed 20269728.
