# M750 preregistration: per-cluster Macondo panel process smoke

**Date:** 2026-11-20. **Primary family:** Evaluation, utility, and learned value/policy models (family streak 1). **Study class:** seed-free/local-fixture collection feasibility only; no predictive or strength inference.

## Question and hypothesis

Can one seat-swapped seed cluster be run in its own EX-043 panel subprocess and committed as an auditable per-cluster artifact, so a later panel-process failure cannot erase earlier completed clusters?

M743's 200-game panel failed when the per-turn macondo-cgp-bot helper exited with Windows status 0xC0000142 during game 55. Source inspection confirms EX-043 already starts a fresh CGP helper process for each Macondo reply; the registered 200-game EX-043 panel itself ran as one parent process and wrote the final panel JSON only after all games. M750 therefore tests parent-panel failure containment and atomic per-cluster persistence. It does not claim to prevent another helper failure.

## Fixed local fixture and procedure

- Run one EX-043 panel worker with --seat-swap-pairs --games 2 --base-seed 7500001. This is an explicitly local smoke seed, not a reserved or official Macondo benchmark seed and not a training label.
- Pin the existing M743 court for this smoke: Rust backend, NWL23, macondo-simming v0.13.8, depth 2, 1,200ms rollout cap, 12 candidates, 8 trials, equity_score_union, uniform rack/allocation, max-score reply, legacy transition/utility, spread objective, exact endgame threshold 6, and score-sacrifice guard.
- Invoke exactly one panel process for this two-game seat-swap pair. The CGP helper remains a separate process per opponent turn, as implemented in macondo_client.py.
- Write panel JSON and public turn JSONL to unique pending files. Commit final per-cluster artifacts by same-volume atomic rename only after exit code 0 and integrity checks. Preserve the panel log and any partial turn trace on failure; record the local seed as retired and never retry.
- Integrity checks: two complete games; both have local seed 7500001; search seats are {0,1}; neither game is turn-limit truncated; each game has turn telemetry; telemetry contains only the permitted public fields and has both game indices; no rack, hidden bag order, or full public-view fields; hashes cover raw panel, turns, and log. Record total wall time and sampled parent/child working set.
- Hard limits: 900 seconds wall, 2 GiB peak sampled working set. The script writes one final disposition artifact even on a worker failure. It refuses to overwrite any existing output.
- No score, win-rate, move-quality, calibration, or predictive metric is analyzed. Local fixture outputs are quarantined and cannot be used as labels or strength evidence.

## Pass/fail and continuation

Pass only if both seat-swapped games complete, all integrity checks pass, the atomic commit succeeds, and resource caps hold. Any failed check retires local fixture seed 7500001; no retry or substitute. Passing authorizes only a separate preregistered fresh-data collection study after seed authority is checked. No Macondo benchmark seed is reserved or consumed in M750.

No model is fit and no M743 partial trace, labels, or retired seeds are reused. Champion/defaults, EX-182, benchmark definitions, and promotion gates remain unchanged.

## Source transfer

The paired-game unit preserves the existing seat-swap cluster used for inference while isolating panel state and durable output. This is a collection-integrity mechanism derived from M743's observed failure; it does not alter the statistical model or make interrupted games valid observations. No external code or data is copied.
