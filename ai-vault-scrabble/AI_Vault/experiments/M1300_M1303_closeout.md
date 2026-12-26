# M1300-M1303 local rollout throughput route: closeout

The native self-play capacity route did not produce a retained optimization.

M1300 profiled 24 complete games / 630 plies on four workers. End-to-end wall was 7.54s (11,460 games/hour). Native top-K selection took 96.5% of instrumented worker CPU; Python transition 0.73%, public-view creation 0.25%, policy selection 2.25%, and row construction 0.20%. M1301 decomposed 128 frozen M1185 public states: full bridge median 2.746ms vs prepacked native extension median 1.330ms; cold cross-mask build median 0.133ms. The native call and output boundary, not Python game transitions, are the only material target.

M1302 moved top-K selection into one Rust call and preserved all 96 game traces exactly, but geometric throughput was 0.9980x; registered >=10% improvement failed. Source changes were removed.

M1303 replaced repeated small-K sort/truncate with stable ordered insertion and cutoff rejection. Its focused Rust equivalence test passed over K=1..64 with tied values. On 96 same-seed local games, geometric throughput was 0.9985x; the >=10% registered gain failed. Source and test changes were removed, and the release extension was rebuilt from baseline source. No source/default change remains.

**Artifact correction:** M1300/M1301's initial field called `native_binary_sha256` hashed `scrabble_native/__init__.py`, not the compiled `.pyd`. `M1300_M1301_native_extension_hash_addendum.json` records the actual extension path/hash captured before M1302. M1299's source freeze made the same package-path mistake, so its exact compiled extension identity was not frozen. These were local diagnostics with no strength claim; this limits binary-level reproducibility.

Evidence: M1300 profile, M1301 hot-path attribution, M1302 throughput screen, M1303 throughput screen, focused Rust test output, and this closeout.
