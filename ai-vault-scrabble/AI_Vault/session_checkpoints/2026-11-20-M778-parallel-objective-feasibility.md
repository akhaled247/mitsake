# M778 feasibility pass — continuation checkpoint

M777 stopped on a real restriction: empirical W/D/L was blocked with parallel rollouts, and parallel worker aggregation retained no per-candidate full-return vectors. No M777 comparative outcome was analyzed; seeds 20297336-20297363 are retired.

M778 added a minimal opt-in return recorder used by both serial and parallel paths. Parallel legacy-fixed/uniform mode now records only completed raw rollouts and reuses the existing empirical rate and spread tie-break. Constructor/native guards still reject other parallel root policies, allocators, board-bingo stratification, and rack-point control variates. Production defaults remain spread.

Verification: focused `cargo test --lib serial_and_parallel_recording_share_completed_return_semantics` passed (1/1); focused pytest against a release wheel installed under a temporary target passed (4 passed, 72 deselected), covering an actual fixed-state parallel empirical search plus worker-count and CV regressions. `cargo fmt -- --check` reports existing formatting differences elsewhere; the two new Rust snippets were formatted locally without reformatting unrelated dirty files. A full `cargo test --lib` was interrupted when an unrelated softmax full-support test exceeded 60 seconds; do not call the full suite green.

Next: preregister M779, fresh empirical-W/D/L versus spread M752 comparison on seeds starting 20297364. Freeze the actual native binary used by child panel processes. Keep M777 block retired and M752/defaults opt-in. See `experiments/M-778_disposition.md`.
