# M917: Cloud five-CPU parallel rollout profile

**Question:** does requesting five Rust parallel-rollout workers improve fixed-work decision wall time over four workers on this Cloud host, without changing the selected legal action or completed work?

**Source basis:** Mitsake's opt-in `MITSAKE_SEARCH_PARALLEL_WORKERS` path was integrated from the thread-count mechanisms in pinned Macondo v0.13.9 `montecarlo/montecarlo.go::SetThreads` and MAGPIE's intra-game thread allocation, as recorded in `M-752_disposition.md` and the pinned-source table in the integration gap matrix. No external source is copied. M752's four-position fixed-work profile on a 16-CPU host measured 2.02x median 16-worker speed over four, with action parity. This profile measures the host-capped 4-versus-5 question; it cannot establish strength or match efficiency.

**Frozen method:** twelve fresh local game seeds, each advanced four greedy moves, then evaluated once at the identical public position/rack by Rust SearchAgent with 12 `equity_score_union` width, eight trials per actual root, depth two, 6,000 ms cap, exact endgame disabled, legacy fixed parallel-root policy. Run requests four and five workers in alternating order, with the same search RNG seed per position. The independent unit is the generated position. Require both actions legal and identical, equal full/fallback trial counts, and no cap hit. Record requested and observed worker slots, per-decision wall/process CPU, RSS, roots, trial counts and host/runtime metadata.

**Analysis:** geometric mean five-worker/four-worker decision-wall ratio and two-sided 95% Student-t interval on log ratios across twelve position clusters; report CPU ratio, per-position ratios, action/work parity and CPU count. Adopt no default or champion change. A median speed ratio above 0.90 with action/work parity justifies a new fresh-seat-swapped Macondo screen of a prospectively selected higher-trial package; otherwise close this host-specific parallelism route. No strength inference from M917.

**Seeds:** 91700101–91700112 (local fixture generation only; no Macondo match seed).
