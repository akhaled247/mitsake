# M1409 closeout — score-first root order rejected

**Verdict: no advance.** On 300 fresh M1122-style local games, all 300 first eligible bag-empty roots had 7–14 combined rack tiles. Under paired 100 ms bounded exact W/D/L searches, score-first completed 61/300 (20.3%) and rack-out-first completed 90/300 (30.0%), a score-minus-rackout difference of −9.67 percentage points. The registered +10-point gate for score-first failed in the opposite direction. All 60 jointly completed proofs agreed; no cap violations occurred.

This is proof-completion evidence only, not playing-strength evidence. The mode-1 diagnostic API and test were removed; production retains rack-out-first mode 2. The release extension was rebuilt from the default-only source after closeout. The local M1409 runner, source freeze, smoke and per-root evidence remain for reproducibility.

Fresh seeds: 140910001–140910300. CPU 81.58 s; process wall 82.95 s. Source freeze SHA-256 `62eadbfa5898f4e9fac090ed836dcb1f6f9916f64f3f841a2d2b5b53cdc62d0a`; results `M1409_results.json`; progress `M1409_progress.jsonl`.
