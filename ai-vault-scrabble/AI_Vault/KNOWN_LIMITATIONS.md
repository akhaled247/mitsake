---
title: Known limitations (current, configuration-specific)
audience: agent
agent_load: optional
updated: 2026-12-26
---

# Known limitations

Status: **current summary of active restrictions and verified configuration
limits**, not a historical changelog. Live remediation status/restrictions are
authoritative in
[`docs/research/foundation/REMEDIATION_REGISTER.json`](../../docs/research/foundation/REMEDIATION_REGISTER.json);
identity/config facts are authoritative in
[`PRODUCTION_IDENTITIES.json`](../../docs/research/foundation/PRODUCTION_IDENTITIES.json).
The superseded 2026-10-13 ENABLE-era list is preserved at
`docs/context/archive/snapshots/KNOWN_LIMITATIONS_pre_hygiene_2026-10-13.md`.

## Active foundation/configuration restrictions (2026-12-26)

From the main-owned remediation register (check the register for live status):

- **Public-information ordering (`FOUND-INFO-01`):** do not claim strength
  confirmation from frozen-source panels interpreted via sampling/order
  equivalence until canonical unseen ordering is independently verified. Active
  restriction names M1461/M1463; removal condition `FOUND-INFO-01
  RESOLVED_VERIFIED`.
- **Transactional transitions (`FOUND-ATOM-02`), tile multiplicity (`FOUND-INV-03`),
  exact proof/cache integrity (`FOUND-EXACT-04`)** are open production release
  blockers. Do not use exact-search proof outcomes or caches as confirmatory
  evidence until failure propagation/cache integrity closes (`FOUND-EXACT-04`).
- **Budget/config isolation (`FOUND-BUDGET-06`, `FOUND-CONFIG-07`):** do not
  launch new timed panels that mutate source or rely on unverified deadline/
  global-state behavior until those paths are dispositioned/verified.
- **Evaluation/KLV2 semantics (`FOUND-EVAL-05`), native/Python parity
  (`FOUND-PARITY-08`), movegen completeness (`FOUND-MOVEGEN-09`), subsystem
  coverage (`FOUND-SUBSYSTEMS-10`), and experiment integration
  (`FOUND-INTEGRATION-11`)** remain open/deferred in the register. Do not treat
  tiny diagnostic probes as closure of these items.

## Identity and environment limits (configuration-specific)

- **Current worktree is not production-verified.** The captured identity status
  is dirty/unverified with the native extension older than native Rust sources;
  rebuild and rerun independent parity/verification before any timed panel.
  Fingerprints/roles are in `PRODUCTION_IDENTITIES.json`.
- **Historical champion vs comparator:** the historical champion has
  `reject_score_sacrifice_override=True`; the M1425 external-match comparator
  intentionally used `False` (declared F-032 divergence). Neither should be
  confused with the dirty current worktree or an adopted new champion.
- **No validated new champion/default promotion:** historical M1372 champion
  evidence did not establish superiority; `CHAMPION_REGISTRY.md` is a historical
  reconciliation record.
- **Lexicon/rules scope:** default lexicon is NWL23 (`mitsake/lexicons/nwl23.txt`)
  for the current engine; this is not a CSW24 engine. Restricted lexicon/KLV2
  assets must remain local and never be transferred to cloud/external requests.
- **Interface scope:** the current engine is not a full WESPA tournament
  implementation: challenge procedure, forfeit/resignation, and official
  tournament clock remain out of scope; opt-in decision-budget/clock-allocation
  code is not a complete tournament clock.
- **Strength claims:** only matched-rule/clock external panels with uncertainty
  and integrity audits may support competitive claims. Proxies, small local
  screens, heuristic score rates, and historical rows are not current strength
  evidence.

## Historical limits (preserved, not current assertions)

Older limitations about ENABLE, early native movegen coverage, generator/search
details, and historical experiments are retained only in the archived original
above and original experiment records. Read those originals with their dates and
configurations; do not cite them as current without re-verification.
