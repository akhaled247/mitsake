# M947 results: production terminal-mode specialization

The preregistered 20-position NWL23/WESPA timing panel completed with 10 measured searches per position and 2 warmups per arm. Both release builds used Rust 1.100.1, one native worker, 12 candidates × 8 depth-two trials, a 6,000 ms cap, and the same serialized public positions. All extension, lexicon, and position hashes passed; all searches completed without cap hits; all 200 paired selected moves were identical.

The treatment/control geometric time ratio from paired per-position medians was **1.0004** (paired-seed 95% t CI **[0.9897, 1.0112]**). The median position time was 398.6 ms control and 405.0 ms treatment. The preregistered retain gate required a ratio ≤0.98 and CI upper bound <1.00; neither passed. The specialization is **reverted**. The current source is back on the runtime-bool implementation, SHA-256 `bc67345095a1b45227bf9faa2b300860a824bac5db3d4fc2e25a0f594c894e1d`.

This rejects the specific codegen hypothesis on this panel. It does not prove exact equality of runtime, and it does not address full-game strength or total game thinking time. M946's slower full-game result therefore remains unexplained by this branch specialization; no competitive advancement is supported.

**Provenance correction:** the control runner JSON recorded the hash of the mutable source checkout at timing time, after it had been restored to treatment source. The control extension was compiled while the runtime-bool source hash `bc6734…94e1d` was active, and its binary hash matches the pre-timing freeze. `build_records.json` records the build-source and extension hashes for both arms; the analysis gates on those frozen build records. This runner-field mismatch does not change the timing samples, but is preserved and disclosed here.

Reproduce collection with `python mitsake/scripts/m947_codegen_specialization.py --collect ai-vault-scrabble/AI_Vault/experiments/M-947/positions.jsonl`, run each preregistered arm against the frozen panel, then recompute with `python mitsake/scripts/m947_codegen_specialization_analysis.py`. Protocol, raw timings, source/binary hashes, and position hashes are in this directory.
