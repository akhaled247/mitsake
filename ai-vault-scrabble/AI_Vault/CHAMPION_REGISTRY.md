---
title: Champion registry (reconciled historical record)
audience: agent
agent_load: optional
status: historical_reconciled
updated: 2026-12-26
---

# Champion registry — reconciled historical record

**Authority note:** this prose record is **historical**. The authoritative,
machine-readable identities and resolved configurations for the current worktree,
historical champion, external comparator, experimental baseline and best
unpromoted candidate are in
[`docs/research/foundation/PRODUCTION_IDENTITIES.json`](../../docs/research/foundation/PRODUCTION_IDENTITIES.json).
Do not derive current defaults, comparators, or promotion claims from old tables.
Original 2026-10-16 file preserved at
`docs/context/archive/snapshots/CHAMPION_REGISTRY_pre_hygiene_2026-10-16.md`.

## Historical validated champion (documented, not re-verified on current worktree)

- Identity: `historical_validated_champion` (`champion-guarded-legacy-depth1`).
- Configuration: `SearchAgent` candidates 6, trials 4, `rollout_depth=1`,
  `rollout_utility=legacy`, `reply_eval=max_score`, candidate pool equity,
  `reject_score_sacrifice_override=True`, `pair_trial_samples=False`,
  `isolated_trial_sampling=False`, exact endgame threshold 6, Rust backend,
  2,000 ms actor/requested clock (20 ms reserve).
- Evidence references: historical M1372/M1392-era records and
  `docs/research/SESSION_CHECKPOINT.md`; identity status is
  `historical_documented_not_reverified_on_current_worktree` in the identity
  manifest. M1372 462-game panel vs pinned Macondo Zig v1.0.8 `go auto` scored
  228-0-234 (49.35% MP, CI 44.81–54.11) and did not prove superiority.
- Lexicon: NWL23 local asset; not CSW24.

## M1425 external-match comparator (separate role, not champion)

- Identity: `m1425_external_match_comparator` (`m1425_production_comparator`),
  parsed from `mitsake/scripts/m1425_production_transfer.py`.
- Declared F-032 divergence: **`reject_score_sacrifice_override=False`** was an
  intentional M1425 experiment-comparator setting, not the historical champion.
  Admission requires explicit declaration of comparator config differences.
- Source/freeze and preregistration evidence are recorded in the identity
  manifest; this comparator is not a promotional identity.

## Current worktree and best unpromoted candidate

- `current_worktree_production` / `current_worktree_experimental_baseline`:
  dirty/unverified snapshot with stale native binary at last capture; see
  manifest for fingerprint/status. Not a validated champion; open foundation
  blockers/restrictions apply.
- `best_unpromoted_candidate`: no validated unpromoted candidate currently
  asserted (`rollout_depth=2`/`generate_plays_best` historical EX-018/EX-019
  match was invalid on wall time). Not champion.

## Promotion rule

No prose entry, old experiment, or comparator row authorizes a default change.
Champion adoption requires the existing registered adoption criteria,
fresh-seed matched-rule/clock external evidence with uncertainty, independent
integrity audits, and applicable remediation gates.
