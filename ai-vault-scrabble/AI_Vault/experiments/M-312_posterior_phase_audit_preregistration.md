---
title: M-312 phase-specific rack-posterior feasibility audit preregistration
agent_load: optional
---

# M-312: phase-specific rack-posterior feasibility audit

**Registered:** 2026-11-06, after M-311 candidate-audit disposition and before implementation or computation. **Type:** offline mechanism feasibility analysis; no strength test.

## Motivation and question

M-311's fixed candidate analysis had its largest descriptive model regret in bag bin `0-14` (10.50 points over 17 complete actual ranks). The offline evaluator used uniform hidden racks, while EX-222's observed-play posterior was ambiguous and expensive across whole games (mean ESS 139.7/256; 846.4 seconds of inference sampling in its 20-game confirm). The hypothesis is that posterior usefulness and cost vary materially by game phase, making a phase-gated belief policy potentially different from the prior whole-game intervention.

This analysis tests only whether the already implemented, public-information-only `update_rack_posterior` produces viable support in the registered M-310 positions by bag bin. It does not compare move quality, predict match outcomes, or establish that posterior-guided play is stronger.

## Frozen data and selection

- Use only the 80 selected rows already frozen in `M-310_candidate_audit_20266169.json`, from the live seeds `20266169-20266188`.
- For each selected Mitsake decision, reconstruct its previous Mitsake `PublicView` and selected move from that same game's validated live trace. Reconstruct the current public view from the current trace row. No replay, hidden rack, bag order, or Macondo private field may be read.
- Use the EX-222 fixed posterior: 256 particles, temperature 6.0, deterministic RNG seed derived as `SHA256("M312:<seed>:<turn_index>")` first eight bytes little-endian.
- Call the existing posterior update once per selected position. Do not change likelihood, particle count, fallback policy, or search choice.

## Primary descriptive measures

By fixed bag bin (`61+`, `31-60`, `15-30`, `0-14`), report:

1. eligible updates, successful updates, and fallback reasons;
2. ESS and ESS/256, with median and range among successful updates;
3. unique posterior rack count and top-particle mass;
4. update wall time, with median and p90;
5. integrity failures in transition reconstruction (must be zero for interpretation).

Report per-position rows and bin summaries. Do not pool positions as independent games, calculate a strength CI, or test a post-hoc threshold. Describe the analysis as exploratory because it reuses the M-310 cohort and was motivated by its observed low-bag regret.

## Decision rule

- If low-bag updates are mostly unavailable, diffuse (median ESS >= 75% of 256), or materially slower than the 6,000ms per-decision search budget, reject the phase-gated posterior route before a strength panel.
- If low-bag support is reliably more concentrated (median ESS < 50% of 256, with successful-update rate >= 70%) and median update cost < 1,000ms, preregister a new phase-gated exploration package on fresh seeds for a matched-compute screen. These descriptive thresholds are feasibility gates only; they are fixed here before this audit and are not strength criteria.
- Otherwise classify the result as inconclusive and choose a different mechanism. No thresholds may be changed after viewing results.

## Limits and provenance

The 80 positions were selected by M-310's fixed earliest-turn-per-bag-bin rule. The same live cohort underlies M-311, so M-312 is not independent confirmation and cannot support a strength claim. The posterior's old-rack static-equity likelihood was designed for general observed plays and may be misspecified for Macondo-simming. No third-party code or data are imported.

Mechanism references: Richards & Amir, [Opponent Modeling in Scrabble (IJCAI 2007)](https://www.ijcai.org/Proceedings/07/Papers/239.pdf), for public-play-conditioned rack likelihoods; Macondo's [AI explainability manual](https://domino14.github.io/macondo/manual/ai-explainability.html), which describes inference support and effective sample size as diagnostics; EX-222 is the local prior implementation and outcome record.

