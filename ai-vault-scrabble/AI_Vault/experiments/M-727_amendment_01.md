# M727 preregistration amendment 01: separate native cold start

**Date:** 2026-11-17; filed before any repeat feasibility measurement or target data.

The first seed-free high-bag probe on fixture seed 7270001 took 4.354 seconds for `update_rack_posterior` (64 proposals, M704 equal HASTY/SIMMING temperature mixture); posterior update succeeded with ESS 13.00 and 64 distinct proposals. The script did not warm the Rust native bridge or load the lexicon trie before timing. This combined one-time initialization with per-root inference, while the registered 500 ms gate is a per-decision gate and the EX043 runtime initializes the native engine before measured decisions.

**Protocol correction:** before the next and final seed-free feasibility fixture, initialize the pinned Rust extension and lexicon trie once, record cold initialization separately, then measure the full posterior update after warm-up. Keep all M727 model settings, proposal count, correctness gates, and 500 ms per-root threshold unchanged. Use a new fixture seed. Do not use the first fixture to tune or evaluate action values. If the warmed fixture exceeds 500 ms, stop M727 before exact low-bag work or target collection. The first fixture seed is retired.
