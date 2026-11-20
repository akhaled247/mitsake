# M738 disposition: source collector protocol failure

**Date:** 2026-11-19. **Status:** INVALID / HYPOTHESIS UNTESTED. **Primary family:** Root candidate generation/action support was registered, but the archive mechanism was never evaluated; this was an infrastructure-only failure and does not advance or reset the substantive family streak.

## Outcome

Tier 1 passed 16 focused tests. A fresh Tier 2 root from seed 7380021 passed exact two-decision feasibility and independent physical-index parity: 8 hidden worlds, 34,160 expansions, 29.703 seconds. The earlier fixture frame 7380001-7380020 was retired before exact values after a missing public `unseen` field was found in the public-row adapter. Both outcomes are recorded without retaining regret or score values.

The source frame 7380201-7381400 was reserved against freeze v05 after the hash/collision preflight passed. The one-shot collector completed 623 games before it was stopped. It had 64 eligible bag-1 roots and 51 eligible bag-2 roots because it continued to capture roots from a stratum after reaching its quota of 40. That made the frozen exact 40/40 quota impossible. The collector had not yet persisted the public cohort; the append-only event trace contains only seed, assigned bag stratum, eligibility boolean, terminal status, and elapsed time. Pilot and exact scoring did not run. The full source frame is retired with no replacement.

## Classification and interpretation

This is an implementation/protocol failure. It is **not evidence for or against** the MAP-Elites counterexample-enrichment hypothesis. Eligibility frequencies are preserved only to diagnose source feasibility and are not used to change quotas or gates. No source roots, positions, pilot values, exact values, competitive results, or Macondo target seeds are retained or analyzed. No champion, default, promotion gate, or Macondo ladder status changed.

Cause: the collector's capture callback had no per-stratum remaining-quota guard. It incremented beyond 40 in the first stratum while filling the other. The frozen final equality check correctly refused to write a cohort but could not undo the spent one-shot frame. Preserve this as a data-integrity lesson; do not repeat the frame or widen/reinterpret quotas.

## Artifacts and continuation

- Preregistration and amendments: `M-738_qd_adversarial_root_discovery_preregistration.md`.
- Freeze and preflight: `M-738_implementation_freeze_v05.json`, `M-738_source_preflight_audit.json`.
- Seed retirement and event trace: `M-738_source_retirement.json`, `M-738_source_reservation.json`, `M-738_source_collection_events.jsonl`.
- Tier 1/Tier 2: `M-738_tier1_validation.json`, `M-738_tier2_fixture_v02.json`.
- Family streak remains Search structure/endgame = 2 because the source attempt did not evaluate a decision mechanism. The next substantive experiment must use a different family. A fresh three-family slate is recorded in `M-739_post_disposition_three_family_slate.md`.

