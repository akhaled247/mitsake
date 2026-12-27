---
title: Known limitations (current, configuration-specific)
audience: agent
agent_load: optional
updated: 2026-12-27
---

# Known limitations

Status: **current summary of active restrictions and verified configuration
limits**, not a historical changelog. Live remediation status/restrictions are
authoritative in
[`docs/research/foundation/REMEDIATION_REGISTER.json`](../../docs/research/foundation/REMEDIATION_REGISTER.json);
identity/config facts are authoritative in
[`PRODUCTION_IDENTITIES.json`](../../docs/research/foundation/PRODUCTION_IDENTITIES.json).
The superseded 2026-10-13 ENABLE-era list is preserved at
`docs/archive/snapshots/KNOWN_LIMITATIONS_pre_hygiene_2026-10-13.md`.

## Active foundation/configuration restrictions (2026-12-27)

The main-owned remediation register records all 11 items closed
(`completion_claimed: true`, zero release blockers, zero active experiment
restrictions) and the deterministic remediation gate returns `ok: true`.
Focused boundary/state/proof/oracle/parity checks and the baseline-exception
full suite passed as documented in `docs/research/foundation/REMEDIATION_CLOSEOUT.md`
(historical baseline failures remain environment/archive only). No foundation
restriction currently blocks fresh audited panels, but correctness is not a
strength claim.

## Identity and environment limits (configuration-specific)

- **Current production identity remains the documented champion baseline, not
  a promoted successor.** `PRODUCTION_IDENTITIES.json` is authoritative for
  resolved source/asset fingerprints; the worktree has unrelated uncommitted
  research/persistence/harness artifacts, so rebuild/freeze verification stays
  mandatory before any timed panel. The historical M1372 champion (462 games,
  49.35% MP, no superiority proven) remains the only baseline strength record.
- **Evaluator/utility modifications tested in M1473-M1477:** Pareto
  score/leave/exposure candidate pool (screen only; confirmation failed),
  bagless-horizon endgame search (gate failed), full depth-2 static-equity
  inner evaluation (gate failed), and strict score-gain guard (development
  gate failed) are closed on their tested cohorts; no default change follows.
  Negative results do not rule out every future implementation but prevent
  silent retuning of those mechanisms on the same cohorts.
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
