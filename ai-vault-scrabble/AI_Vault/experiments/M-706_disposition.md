# M706 disposition: stop before Macondo collection at runtime feasibility

**Date:** 2026-11-17. **Primary family:** Opponent action or reply policy (streak 1 after M705 Belief). **Disposition:** strategic hypothesis untested; do not launch the registered Macondo panel.

## Implementation and correctness

The experimental reply modes are opt-in: `equity_softmax_hasty_stream` uses frozen T2/T2, `equity_softmax_simming_stream` uses frozen T6/T6, and the existing shared phase mode remains T6/T4. Rust resolves profile sentinels without changing move generation or production defaults. The native release build succeeded. Post-run focused Python tests passed **13/13**, covering profile/config routing, phase boundaries, legal native SearchAgent moves, and native-vs-independent Python softmax probabilities at T2/T4/T6. The focused Rust test for profile schedule semantics passed **1/1**. EX043 `--help` exposed both new experimental modes.

The registered protocol order was not followed: the Tier 2 runtime script ran before the exact probability-oracle portion of Tier 1 was complete. After the runtime output was seen, the missing probability test was added and passed. The runtime artifact is therefore retained only as **exploratory feasibility evidence**, not a confirmatory preregistered gate result. Details and both preflight-launch repairs are in `M-706_protocol_deviation.md`.

## Local runtime diagnostic

One local diagnostic used 20 fresh Greedy-vs-Greedy NWL23 states (local seeds 7060201-7060220), four arms, and 80 legal SearchAgent decisions. The preregistered literal wall threshold was 1,200ms with <=1% overruns. Full `choose()` elapsed time exceeded 1,200ms on **33/80 decisions (41.25%)**:

| Arm | Over 1,200ms | Median elapsed | p95 elapsed | Total completed depth-2 trials |
|---|---:|---:|---:|---:|
| max-score | 7/20 | 1,108.1ms | 1,831.7ms | 2,352 |
| shared T4 | 9/20 | 1,087.0ms | 1,982.6ms | 2,352 |
| HASTY T2 | 9/20 | 1,069.9ms | 2,703.4ms | 2,313 |
| SIMMING T6 | 8/20 | 1,067.1ms | 1,720.7ms | 2,302 |

The frozen trial-throughput comparison passed its 0.80 median ratio floor (reported 1.0 for each treatment due integer per-root trial counts), but the absolute elapsed-time gate failed in every arm, including current max-score. This cannot show profile-softmax harm or strategic value. It does show that `rollout_depth_ms_cap=1200` is not equivalent to a hard 1,200ms whole-decision wall on these positions. Prior read-only M652 data also recorded current SearchAgent decisions above 1,200ms (34/115); this is corroborating historical measurement, not a new M706 outcome.

The M706 runtime output `M-706_runtime_preflight.json` includes each paired state/arm observation. Local seeds 7060201-7060220 are retired. Do not retry this same comparison to seek a passing timing sample.

## Scientific interpretation and seed disposition

M706 did not reach a Macondo game, action-value, or strength measurement. The profile-conditioned reply-policy hypothesis is **unadjudicated**, not falsified. Its experimental implementation remains opt-in and must not become a default. The proposed HASTY/SIMMING blocks 20296618-20296677 were never reserved or invoked; no Macondo seed is consumed, and the next unused seed remains **20296618**. No default, champion, EX-182, or promotion change.

## Next route

The post-M706 three-family slate compares uncertainty-aware rack inference, approximate information-set search, and measured-cost allocation. It selects M707 in **Belief state, rack inference, and hidden-information modeling**: average across M704 development-scored action-temperature maps instead of using only the single selected map, and test fresh rack-composition prediction. M705 labels and outcomes are not eligible for fitting or tuning; only M704's frozen development scores and selected-map artifact may define fixed mixture weights. See `M-706_post_disposition_three_family_slate.md`.
