# M583 implementation freeze amendment

The first focused Rust compile found that the PyO3 function's explicit return-type tuple also required the newly registered `root_movegen_interrupted` boolean. The source change only aligns the declared tuple type with the already preregistered extra diagnostics field; it does not alter the experiment, state selection, thresholds, or runtime behavior beyond carrying that field. No M583 runtime observations existed at amendment time.

Updated `mitsake/scrabble_native/src/lib.rs` SHA-256: `86dc7d862c85a945b3d3a8f31a94cbf1a77e0a92304fa12edbd494a605d8c087`.

Verification before rebuilding the release extension: `cargo test deadline_can_return_legal_partial_root_and_reply_results_with_bounded_visits -- --nocapture` passed (1 focused test; 80 filtered out).

