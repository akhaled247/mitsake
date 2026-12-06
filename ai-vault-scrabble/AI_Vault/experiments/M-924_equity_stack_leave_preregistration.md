# M924: stack-backed equity leave replication

**Status:** preregistered; zero M924 games invoked. **Date:** 2026-12-02.

## Question and scope

Does replacing allocation-based rack leave construction in `scrabble_native::evaluate::equity` with fixed-size stack buffers reduce Mitsake's thinking time while preserving its decisions and game strength? The control is the native extension saved before the change; the treatment uses the optimized `leave_after_play` path for legal racks of at most seven tiles and retains the allocation path for oversized inputs. The optimized path removes the temporary pool/leave vectors and repeated `Vec::remove` operations. No changes to search, move generation, leave values, lexicon, or rules are part of this comparison.

This is a single optimization replication, not a world-class-strength claim or champion promotion. M923 is complete and is neither pooled nor reused as outcome data. Its settings are reused only to make the engine comparison representative and comparable.

## Fixed cohort and analysis

Use 20 fresh paired seed clusters, **20297891–20297910**, one complete game per arm per cluster. The sample size and endpoints are fixed before invoking any M924 seed. There will be no interim outcome reads, sample-size changes, seed replacement, or pooling with earlier cohorts.

The primary efficiency endpoint is the ratio of treatment/control sums of Mitsake full-decision wall times per game. Report the geometric mean and two-sided 95% paired-t interval on log ratios plus the one-sided 95% upper bound. Efficiency passes only if that upper bound is below **0.95**. The strength endpoint is paired game spread, treatment minus control; report its mean, two-sided 95% interval, and one-sided 95% lower bound. Strength passes only if the lower bound is above **−15 points/game**. Also report move-sequence identity, decision latency percentiles, full-game wall, Mitsake CPU, Macondo helper wall/CPU, root work, fallbacks, cap hits, and all raw-record hashes.

## Frozen match conditions

The two arms differ only in the native extension binary. Both use NWL23 with the same 196,601-word text lexicon and pinned Macondo v0.13.9 `SIMMING_BOT`, WESPA rules, the same Cloud host, four Macondo threads, 12 candidates per ranking with `equity_score_union`, eight depth-two trials per candidate, legacy spread objective, 6,000 ms rollout cap, exact-endgame threshold six, four native parallel workers, and the same arm order alternation by seed parity. The native baseline extension SHA-256 is `67aa0531d46cd5e04f795dde75e5b302ccb6ef6ebc7d3943e6fdf558d9d1a395`; the treatment extension SHA-256 is `8bd3ee56cd46e98e3b520050dbf44bd029d1ee022274e63087117987bdab7c1c`.

## Integrity and stopping rules

Before games, verify the fresh seed reservation against every earlier reservation and the benchmark ledger; check the frozen source/binary/runtime metadata, NWL23 asset count, Macondo executable/version assets, and exact CLI/settings. Stop at the first runtime, timeout, configuration, or integrity failure; retire invoked and uninvoked seeds without retries or replacements. Each pair must complete one game in both arms, with successful helper calls, valid NWL23 panels, full search depth-two work, zero fallbacks and zero cap hits. Require equal initial public views, acting racks, ordered roots at every matched search decision, and identical selected-move sequences over the complete game. Do not analyze outcomes unless all 20 pairs pass these gates.

Maximum compute is 36,000 cumulative wall seconds per arm and 57,600 seconds total. These are hard failure limits, not stopping targets. A timeout retires the full cohort without outcome analysis.

## Promotion

Recommend integration only if integrity closes for all 20 pairs, complete move sequences are identical, the one-sided 95% thinking-time-ratio upper bound is below 0.95, and the one-sided 95% spread lower bound is above −15. Otherwise retain the previous implementation. A pass establishes only an optimization recommendation; it cannot authorize champion promotion or establish top-tier strength.
