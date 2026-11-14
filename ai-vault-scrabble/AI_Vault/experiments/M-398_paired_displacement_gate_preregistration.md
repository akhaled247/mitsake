# M-398 ? paired-evidence gate for incumbent displacement

## Hypothesis and provenance

M-397 found the unconditional protected scout had +4.847 points of excess holdout regret versus narrow12 on 33 roots (95% bootstrap CI [+2.141,+7.861]); seven roots timed out. Its challenger-selection rate was 54.5%. This suggests, but does not prove, noisy challenger means displaced a stronger core move. M-398 tests only the final displacement rule.

Use the M-396 trace and audit as development data; M-310 passed 40/40. M-396 positions were already analyzed once in M-397. No M-397 per-root returns are inputs. M-398 uses new discovery and holdout RNG namespaces. There are no new collection seeds; this is not independent confirmation.

## Equal-budget treatment

Both protected variants use 12 core moves ? 4 shared worlds (48 calls), eight challengers ? 3 shared worlds (24 calls), then the protected incumbent plus three screened challengers ? 6 shared worlds (24 calls), for 96 calls total. The unconditional arm chooses the highest final sample mean. The paired-gate arm retains the incumbent unless a challenger?s paired difference (challenger minus incumbent) across the same six final worlds has lower bound `mean ? 4.032 ? sd/?6 > 0`. This is a conservative one-sided t5 threshold for three comparisons if paired differences are approximately normal and independent across worlds. With only six observations and potentially non-normal Scrabble returns, it is a development heuristic, not a formal guarantee. If multiple challengers pass, choose the highest final mean.

Compare narrow12 paired sequential (96 calls), unconditional protected, and paired-gate protected on the same new 64-world holdout over 48 candidates. Primary is paired-gate regret minus unconditional protected regret; 10,000 root-bootstrap resamples, seed `3980001`. Development signal requires mean <= -2 and 95% upper endpoint < 0. Report gated-vs-narrow descriptively; no adoption decision. Require at least 30 complete roots. Per-root cap 120s, kill/reap <=5s, total cap 7,200s, no retries.

## External transfer

Yang & Nelson?s simulation-selection work combines common random numbers with simultaneous comparisons against the best, reducing contrast variance under its balanced simulation model. Bubeck et al. show top-m identification can use successive accepts/rejects. Wang et al.?s Continuous Rejects uses empirical gaps to reject arms during the budget, but assumes independent arm rewards; Mitsake deliberately shares worlds, so only the gap-driven accept/reject idea transfers directly. Source-level notes and links are in `M-398_external_method_notes.md`.

## Interpretation

This is a development test on reused public positions, not independent confirmation or playing strength. Any signal must be confirmed on new roots and then pass the unchanged Macondo competitive court. Do not alter defaults or promotion thresholds.
