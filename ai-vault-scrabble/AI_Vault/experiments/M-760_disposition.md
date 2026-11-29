# M760 disposition: fixed-root allocation replication

## Plain-language result

All 16 one-shot arm-seed cells (32 games) completed and passed the preregistered integrity audit. The eight paired treatment-minus-control mean-spread differences were **-101, -25, +161.5, +83, +139.5, -25, -150.5, and +64**. Their mean was **+18.3 points**, with a descriptive 95% cluster t interval of **[-75.4, +112.0]**. Four clusters favored each allocator. Both outcome W/L records were weak: uniform 5-0-11, paired 6-0-10. This does not demonstrate a general strength gain.

The proposed efficiency condition also failed. Paired used 263.1 seconds Mitsake CPU versus 242.2 seconds for uniform (+8.6%); total Mitsake decision wall was 60.5 vs 57.4 seconds (+5.3%). Mean decision wall per active allocation was 332.2 vs 317.3 ms (+4.7%). The comparison used 96 scheduled depth-2 evaluations per active decision, but full-game totals differ slightly because trajectories contained different counts of active decisions. There were no cap hits or fallback evaluations.

Keep both allocators opt-in. Do not promote, change defaults, or run a strength confirmation for this version. The frozen hypothesis required a positive result with acceptable time; time worsened and signs were evenly split.

## Protocol and integrity

M760 repeated M759's frozen comparison: `parallel_uniform_fixed12` versus `parallel_paired_sequential_halving`, same first 12 ranked `equity_score_union` roots, 96 scheduled depth-2 evaluations on active decisions, 16 workers, NWL23, and pinned Macondo v0.13.9 SIMMING. Seeds 20297200?20297207 were fresh and used two seat-swapped games per arm and seed. No retries, replacements, interim peeks, or tuning occurred.

The audit passed all 16 cells: games completed without truncation; paired initial rack/bag fingerprints and opening root IDs matched; active work and symmetric inactive handling reconciled; full/fallback counts and every worker counter reconciled; helper and collector process CPU coverage was complete. All eight seeds are retired. Next fresh official seed: 20297208.

## Interpretation and next experiment

The M759 pilot had an unstable +22 mean across two clusters. M760 replicated the same equal-work comparison with eight fresh clusters: the estimate remained positive but highly uncertain, and same-game-path aggregate decision wall did not improve. Together these findings do not support a strength-efficiency advantage for paired sequential halving as currently implemented. The parallel treatment's coordination/allocation overhead is a plausible cause of the time loss, but M760 does not isolate that cause because the two arms make different moves and follow different game paths.

Next run M761 as a controlled same-position microbenchmark of the two allocators. Use identical opening states and racks within each pair, alternate arm order, require matching root IDs and 96 completed evaluations, and measure wall and process CPU. This can distinguish intrinsic allocator cost from game-trajectory variation before considering a materially different low-barrier allocation schedule. It is a mechanism diagnostic and makes no playing-strength claim.

## Artifacts and reproduction

- Preregistration: `M-760_fixed_root_allocation_replication_preregistration.md`
- Source freeze, preflight, and reservation: `M-760_source_freeze.json`, `M-760_sampler_preflight.json`, `M-760_seed_reservation.json`
- Integrity and summaries: `M-760_integrity_audit.json`, `M-760_aggregate.json`; wording erratum: `M-760_aggregate_correction01.md`
- Raw panels/process records: `M-760_data/<arm>/<seed>/`
- Run: `mitsake/.venv/Scripts/python.exe mitsake/scripts/m760_run_panel.py`
- Audit: `mitsake/.venv/Scripts/python.exe mitsake/scripts/m760_integrity_audit.py`
- Aggregate: `mitsake/.venv/Scripts/python.exe mitsake/scripts/m760_aggregate.py`
