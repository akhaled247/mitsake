# M666 implementation-freeze source audit correction

**Date:** 2026-11-16, after the initial freeze and before either arm launched or any panel outcome was accessed.

The initial source freeze covered the panel, search agent, native bridge, and opponent executables, but omitted imported seed/report helpers and several state/lexicon modules. No run was launched and both output paths were absent. Preserve `M-666_implementation_freeze.json`; do not use it to run the experiment. The corrected append-only freeze hashes the full native Rust source directory plus the imported Python game, board, move-generation, lexicon, seed, opponent, panel, reporting, analyzer, and test sources, along with pinned runtime/data assets. It also binds the initial freeze and this amendment. The preregistered treatment, seeds, budget, metrics, and gate are unchanged. Only the corrected freeze is valid for execution.
