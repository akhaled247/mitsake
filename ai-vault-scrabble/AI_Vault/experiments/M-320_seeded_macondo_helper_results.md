---
title: M-320 seeded Macondo helper prototype results
agent_load: optional
---

# M-320: Seeded Macondo helper prototype

**Disposition:** The optional seeded helper builds and provides one-snapshot repeatability for one frozen anchor seed, and the preregistered five-position frequency screen found no gross action-distribution shift. However, the empirical interval is inconclusive, and a subsequent replay of one of the 100 distinct action seeds returned a different move. Do not use this helper for strength evaluation or call it generally deterministic yet.

## Implementation and correctness

- Added an alternate helper mode activated only by `MACONDO_BOT_SEED` (64 hex characters). The pinned `.tools/macondo-cgp-bot.exe` was not replaced; omitting the variable leaves the existing code path unseeded.
- Kept an MIT-licensed, minimal fork of `lukechampine.com/frand` v1.5.1 at `mitsake/third_party/frand-seedable`, with `SeedGlobal` resetting the master and pool during single-threaded process initialization. Helper seed is applied before Macondo config / CGP parsing. A domain-separated SHA-256 seed is passed to `Game.SeedBag` after snapshot reconstruction, enabling Macondo's existing per-thread `Simmer.makeRNGs` path.
- `go test ./...` and direct `go test lukechampine.com/frand` passed; alternate helper built successfully. Invalid nonempty seed input is rejected with a clear error. The original helper binary hash recorded in the data is unchanged from M318.
- Twenty calls on the M318 opening CGP with the same seed returned one action. 100 distinct seed values produced eight distinct actions. That single-anchor check passed its frozen decision rule.

## Five-position distribution screen

Collected 100 unseeded baseline and 100 seeded calls for each frozen position. All five position blocks completed. Total variation distances were `[0.11, 0.12, 0.05, 0.07, 0.00]`; zero of five exceeded the preregistered 0.15 threshold. Pooled seeded-minus-baseline entropy was -0.157 bits with position-stratified bootstrap 95% interval `[-0.275, -0.022]`. This interval overlaps the preregistered practical band `[-0.05,+0.05]`, so the result neither flags the registered gross shift nor demonstrates distribution equivalence. The last generated position had only one legal selected action in both arms and contributed no discrimination.

Full snapshots, hashes, move counts, per-call times, bootstrap output, and the first bounded-run attempt are in [the raw JSON artifact](M-320_seeded_helper_distribution_diagnostic.json). The first runner stopped early because it applied a 30-minute total wall-clock cap instead of cumulative time per arm; its three completed positions were retained, the script was corrected, and the frozen remaining positions were collected without rerunning the completed blocks. The final baseline and seeded distribution arms used approximately 845 and 840 seconds of measured helper time, respectively.

## Reproducibility anomaly

The original runner failed to persist per-call times for the 20 same-seed and 100 distinct-seed checks. A timing-recovery pass replayed those same seed inputs. All 20 anchor-seed actions matched, but distinct-seed index 1 differed: the original action was `8G QI`; the recovery action was `8H QI`. The partial recovery log is [here](M-320_seed_check_timing_recovery.json). This does not meet a general seed-to-action reproducibility claim. It suggests clock-limited / parallel search variation or another uncontrolled draw; one action mismatch is enough to block deterministic use while the cause is unresolved.

## Next step

M-321 preregisters 20 distinct seeds with five repeated helper invocations per seed on the same position. If any seed maps to multiple actions, do not use this mode for CRN or replay validation; inspect Macondo's time-limited parallel search and consider a fixed-work evaluation fork as a separate policy-changing experiment. Preserve the frozen opponent helper and all EX panel interpretations.
