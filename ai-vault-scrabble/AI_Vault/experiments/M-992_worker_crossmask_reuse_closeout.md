# M-992 closeout: per-worker cross-mask reuse not supported

The candidate retained a packed cross-mask vector per worker in the parallel legacy depth-two trial path. The focused buffer test passed (**1 passed**) and the existing fixed-world serial/parallel parity test passed (**1 passed** after setting `PYTHONHOME` to the venv's base prefix). Release extension build succeeded. Across 8 runs on each of 3 deterministic positions, all chosen notations and full-trial/fallback/cap counters matched.

The registered speed gate was not met descriptively: paired median candidate/control wall ratios were **0.9750** for opening, **1.0113** for the post-opening position, and **1.3234** for the empty-bag position; the median of position medians was **1.0113** versus the required **<=0.95**. Position p90 was 3.547/3.603 s opening, 1.098/1.286 s post-opening, and 0.01270/0.01125 s empty-bag; the last regressed about **12.9%**, exceeding the preregistered 5% limit.

Integrity limitation: control and candidate were collected in separate batches, not alternating as preregistered. The control was the installed extension (`29d457d2…ec236`), without a source-identical build manifest; candidate was rebuilt from the then-current dirty tree (`4cda8132…b250a`). Treat the reported ratios as descriptive only. No performance or decision-time gain is established; the route is closed **NOT_SUPPORTED / INTEGRITY-LIMITED**, and the M-992 source hunks were removed. The installed extension was rebuilt from the reverted source. Keep the preregistration and raw profiles as evidence.

Cursor's `agent -p ... --force` was attempted once, but the CLI returned an account usage-limit error before starting a session. No Cursor implementation work occurred; this bounded change was handled in the active session.

No matches, Macondo, official seeds, full suite, champion change, or commit. No strength or game-total time inference. Artifacts: `M-992_worker_crossmask_reuse_preregistration.md`, `M-992_control_profile.json`, `M-992_control_profile_repeats.json`, and `M-992_candidate_profile_repeats.json`.
