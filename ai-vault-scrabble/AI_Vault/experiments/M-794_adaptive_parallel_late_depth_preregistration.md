# M794 preregistration: adaptive parallel late-game depth screen

**Status:** preregistered development strength/efficiency screen; no seeds reserved or invoked. No confirmation, promotion, or production-default change authorized.

## Hypothesis and mechanism

M792/M793 implemented and verified an opt-in reimplementation of pinned Macondo v0.13.9's late-game phase schedule. M793 fixed-world parity and interruption checks passed, and its seedless 16-worker pilot completed four-ply trials on all six eligible legal states without cap fallback or overrun. These are feasibility findings only. The decisive open question is whether deeper sampled continuations improve actual competitive decisions enough to justify their extra work.

**H1:** Against pinned Macondo v0.13.9 `SIMMING_BOT`, changing only Mitsake's depth schedule from fixed depth 2 to depth 4 when unseen tiles are 9-14 (bag count 2-7), then depth 2 otherwise, improves mean game spread by at least 8 points while retaining a positive 95% cluster-t lower bound. The adaptive package must also show absolute superiority over Macondo (mean spread at least +10 and two-sided 95% cluster-t lower bound above zero) and a Mitsake/Macondo total decision-wall geometric ratio whose one-sided 95% log-ratio upper bound is below 1. A failure to clear these gates means no selection; a wide interval is inconclusive, not falsification of every late-depth mechanism.

## Frozen arms and match protocol

- **Control:** M752 16-worker package: NWL23, 12 candidates, 16 trials, rollout depth 2, 6,000 ms per-decision rollout cap, `equity_score_union`, uniform rack sampling, `max_score` reply evaluation, legacy spread utility, uniform allocation, flat clock, parallel legacy-fixed worker, exact-endgame threshold 6.
- **Treatment:** identical configuration with the opt-in adaptive late-depth flag. Effective depth is 4 only for `9 <= bag_count + opponent_rack_size <= 14`; otherwise depth 2. No other behavior or budget changes.
- Opponent: pinned Macondo v0.13.9 `SIMMING_BOT`, 16 simulation threads, frozen helper/binary/assets and master seed. Both systems run on the same host and use 16 workers/threads. Report Mitsake process CPU separately; equal worker count is not a claim of equal compute.
- Rules/lexicon: standard NWL23 and the existing EX-043 Macondo CGP protocol. Two games per arm per seed, seats swapped, initial engine racks and remaining ordered bag preserved across seat swap. Within each cluster, both arms use the same seed and initial rack/bag fingerprints; later trajectories may diverge. Alternate arm order by cluster.
- Fixed maximum: 8 independent seed clusters, 32 games total; require at least 7 fully valid clusters for a descriptive development aggregate. Stop at first integrity failure, 1,900 seconds per cluster, or 8 hours total. No retries, replacements, or pooling. Retire every reserved seed at closure, including uninvoked values.

## Outcomes and analysis frozen before collection

The independent unit is the seed cluster. Primary comparative outcome is each cluster's treatment-minus-control mean spread across its two seat-swapped games. Report the arithmetic mean and two-sided 95% Student-t interval over valid clusters. The comparative advancement gate is mean >= +8 and lower endpoint > 0. Absolute treatment outcome is its two-game mean spread per cluster, tested against zero using a two-sided 95% cluster-t interval; gate requires mean >= +10 and lower endpoint > 0. These conjunctive gates deliberately make this a development screen, not a promotion court.

Efficiency outcome is, per cluster, the log of treatment total Mitsake decision-wall milliseconds divided by its total Macondo decision-wall milliseconds across treatment games. Report geometric mean and one-sided 95% Student-t upper bound on mean log ratio; pass only if upper bound < 0. Report the same ratio for control and treatment/control Mitsake decision wall, plus process CPU, helper CPU, actual per-decision wall distributions, completed/fallback trials, depth dispatch, cap hits and game completion. Whole-game wall (which includes opponent time), CPU, and engine decision wall remain separate metrics. No per-turn matchup normalization.

All panels must pass frozen integrity checks before analysis: correct experiment/seed/config, four completed games per cluster, legal nontruncated games, both seat assignments, preserved initial rack and bag fingerprints across arm/seat, exact Macondo helper process-to-turn coverage with no helper timeout/CPU limit, valid positive Mitsake process CPU, correct worker count, and valid turn timing. Analyze once after the collection journal records completion or a frozen stop. Integrity failure retires the entire reserved block; do not inspect strength outcomes to decide recovery. Missing/unavailable clusters are excluded, and the minimum of seven applies.

The panel is underpowered for modest effects and serves only to decide whether this exact package merits independent confirmation. Do not tune on its seeds. Any confirmation requires a fresh preregistration/source freeze and untouched seed clusters, plus applicable existing champion gates. No result from this screen alone changes defaults or champion.

## Resource and seed policy

Use seeds 20297461-20297468 only after this protocol, source/config freeze, CLI and zero-game preflight, and reservation entry have been written. The block is fresh after M789's retired 20297456-20297460 and M792/M793's seedless diagnostics. Each seed is consumed on its first game-process dispatch. No synthetic/source fixture seed may be substituted. The M782 8-cluster collection took 1.5-23.7 minutes/cluster; set hard limits above and retain integrity-only progress without outcome inspection. Abort safely at the first invalid cluster or bound.

## Correctness and implementation gates

Before seed reservation: (1) full focused depth-rollout and panel-route tests pass; (2) CLI accepts and reports the opt-in flag; (3) control/treatment SearchAgent construction differs only in that flag; (4) zero-game panel preflight validates exact commands for both arms; (5) isolated native extension path and SHA are frozen; (6) source/config hashes and all external binaries/assets match the recorded freeze. No panel game may run before all gates pass.

## Falsification and interpretation

If integrity passes and the comparative interval's upper endpoint is <=0, the registered predicted strength mechanism is contradicted at this package/budget. If the interval overlaps zero, strength is inconclusive. If deeper dispatch is absent, no trial completes, cap/fallback limits are breached, or integrity fails, classify as implementation/feasibility failure, not strategic falsification. If strength gates pass but absolute superiority or the decision-wall gate fails, this package is not eligible for confirmation. A small positive mean alone is not improvement evidence.

## Provenance

Behavioral source: Macondo v0.13.9 `ai/bot/elite.go`, `eliteBestPlay` phase dispatch and `simPliesFor`, https://github.com/domino14/macondo/blob/v0.13.9/ai/bot/elite.go. Macondo is GPL-3.0; Mitsake's implementation is an attributed behavioral reimplementation; no Macondo code or lexicon data was copied. M792 and M793 preregistrations, seedless artifacts, exact-world parity, interruption checks, and M793 disposition are the basis for this match-stage registration.
