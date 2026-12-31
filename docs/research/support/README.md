# Scientific support evidence bundle (derived, rebuildable)

**Start with [`../SUPPORT_MANIFEST.md`](../SUPPORT_MANIFEST.md)** for the concise
intent → invocation map, including `harness_support.py brief|capabilities|capture|
seed-*`, and use this file for detailed bundle/retrieval notes.

This directory is the support-layer evidence cache for Astra's causal synthesis
and mathematical work on the Mitsake plateau. It is derived from authoritative
repository artifacts; originals are never modified. Rebuild with:

```powershell
$py = 'C:\GitHub\scrabble\mitsake\.venv\Scripts\python.exe'
& $py docs\research\tools\scientific_support.py build
& $py docs\research\tools\scientific_support.py verify
```

No network calls, LLM calls, new dependencies, daemons, or engine edits are used.

## Start here

- **Level 0 — campaign briefing:** `docs/research/support/CURRENT_BRIEFING.md`
  (~2.1k approximate tokens, compact decision-support map; regenerate after new
  records/checkpoints).
- **Level 2/3 evidence cards/reconsideration:** `card <ID>` and
  `reconsider <ID>` for stage-aware material-difference guidance; historical
  verdicts stay candidate/cohort-scoped (not automatic mechanism exhaustion).
- **Allowance/harness audit:** `docs/research/support/ALLOWANCE_AND_HARNESS_AUDIT.md`
  measured local token/tool/context/allowance observations, estimates,
  unavailable provider internals, and actionable efficiency recommendations.
- **Evidence cards:** `docs/research/support/data/pivotal_cards.jsonl` or
  `scientific_support.py card <ID>` for any ID in the matrix.
- **Measured bounded-retrieval evaluation:** `docs/research/support/EVALUATION.md`
  (sample sizes, known-answer checks, measured caveats; no Astra benchmark).

## Bounded retrieval operations

Use these from any agent/owner shell; all default outputs are bounded and carry
provenance/freshness from generated data (`data/build_meta.json`).

```powershell
# Level 0/1/2/3 progressive disclosure
& $py docs\research\tools\scientific_support.py briefing
& $py docs\research\tools\scientific_support.py family                 # list families/counts
& $py docs\research\tools\scientific_support.py family endgame_exact --limit 8
& $py docs\research\tools\scientific_support.py card M1474             # compact card (~200-500 tokens)
& $py docs\research\tools\scientific_support.py card M1474 --json      # structured card
& $py docs\research\tools\scientific_support.py reconsider M1474       # historical closure + material-difference options
& $py docs\research\tools\scientific_support.py artifact M1474 --role results_md --excerpt 2500

# Focused evidence packages
& $py docs\research\tools\scientific_support.py transfer --id M1474
& $py docs\research\tools\scientific_support.py power --id M1474
& $py docs\research\tools\scientific_support.py contradictions
& $py docs\research\tools\scientific_support.py decisions --limit 15
& $py docs\research\tools\scientific_support.py contamination --id M1461
& $py docs\research\tools\scientific_support.py trajectory --limit 25
& $py docs\research\tools\scientific_support.py resources
& $py docs\research\tools\scientific_support.py implementations endgame
& $py docs\research\tools\scientific_support.py capabilities
& $py docs\research\tools\scientific_support.py census --id M1474
& $py docs\research\tools\scientific_support.py allowance-audit --write
& $py docs\research\tools\scientific_support.py verify

# Existing corpus FTS index (reuse; do not duplicate)
& $py docs\research\tools\research_evidence.py related M1474
& $py docs\research\tools\research_evidence.py closed "depth-2"
& $py docs\research\tools\research_evidence.py search "paired sampling" --limit 6
& $py docs\research\tools\research_evidence.py ledger --experiment M1472
& $py docs\research\tools\research_evidence.py status
```

### Disclosure levels and targets

| Level | Operation | Target / bound |
| --- | --- | --- |
| 0 | `briefing` | ~1.5–3k approximate tokens (currently ~2.1k) |
| 1 | `family <name>` | 300–800 tokens target; bounded row list + cautions |
| 2 | `card <ID>` | 200–500 tokens target; JSON available for structured use |
| 3 | `artifact <ID> --role ... --excerpt N` | bounded original excerpt (default 2,500 chars) |
| 4 | Original files | full artifact only when consequential question requires it |

`card` works for any ID in `evidence_matrix.jsonl`; pivotal cards are selected
deterministically for information value and family coverage, not as a claim that
other IDs are unimportant.

## Generated files (`data/`)

- `census.jsonl` / `census_summary.json`: all 1,466 canonical IDs found by
  filename IDs, registry, structured records, and experiment data directories;
  artifact roles/counts, source lanes, usability, missing-primary flags.
- `evidence_matrix.jsonl`: normalized retrospective fields; all IDs included,
  `priority_cohort=true` for recent/consequential triage (~381 IDs), with
  provenance, extraction confidence, missing fields preserved as `null`.
- `families.json`: deterministic family counts, outcome/verdict distributions,
  representative IDs, coverage; descriptive text triage, not causal taxonomy.
- `proxy_transfer.jsonl` / `proxy_transfer_summary.json`: linked screen →
  confirmation comparisons, effect changes, directional agreement, caveats.
- `statistical_power.jsonl`: unit-level recalculation from summary/diagnostic
  cluster/root values: n, mean, SD, SE, normal-approx CI, MDE80, approximate
  required n for 0.02/0.03/0.05 effects. Original bootstrap CIs preserved in
  matrix; no historical gate is altered.
- `foundation_contamination.json`: conservative triage of all 11 remediation
  items to surface-overlap experiment IDs and explicit lifted restriction
  history. Surface overlap never automatically invalidates evidence.
- `trajectory.json`: production identity snapshots + recorded strength/evidence
  events + reconciliation event; not an Elo curve and does not pool incompatible
  benchmarks.
- `decision_loss_cases.json`: index of postmortem/decision-loss artifacts and
  public-position corpus entrypoints; realized outcomes are not labeled as
  decision errors.
- `resources.json`: bounded local CPU/RAM/disk/GPU visibility, optional package
  presence/versions, training/model artifact counts, external engine paths,
  constraints.
- `allowance_audit.json`: measured local token/cache/tool/compaction/allowance
  snapshot behind `ALLOWANCE_AND_HARNESS_AUDIT.md`.
- `verification_report.json`: deterministic structural/traceability checks.

## Provenance and scientific boundaries

- Authoritative sources are never overwritten: `EXPERIMENTS.jsonl`,
  `EXPERIMENT_REGISTRY.md`, vault experiment artifacts, reliability records,
  foundation register/identities, and checkpoints.
- Every derived effect/metric keeps a source ref and extraction confidence.
  Missing data remains missing; regex extraction is marked lower confidence.
- Signal direction/units: `match_point_effect` is candidate-minus-control paired
  match-point delta as recorded; display/compare only compatible baselines.
  No pooled effect is computed across incompatible objectives/configs.
- Retrospective failure classifications are separate from historical verdicts;
  original outcome excerpts remain available.
- `proxy_transfer_summary.json` reports only the linked observed subset; it
  cannot estimate false-negative rates and is not a randomized sample.
- Foundation statuses are triage labels, not retroactive invalidation. Verify
  reachability/causal relationship with original evidence.
- Token counters are not subscription billing; allowance meters and unavailable
  provider internals are explicitly separated in the allowance audit.

## Verification

Run `scientific_support.py verify`. It checks uniqueness, existing evidence
refs, CI shape/order, positive independent-unit counts, power mean vs stored
effect, structured record vs matrix effect/CI consistency, transfer pair IDs,
card uniqueness, and source readability. Isolated tests:

```powershell
& $py -m unittest docs\research\tools\tests\test_scientific_support.py -v
```

Tests use synthetic fixtures and include adversarial corruption probes (unit
mismatch, wrong sign/mean, invalid CI, missing evidence path) so a clean pass is
not a tautology.

## Scientific handoff protocol

Requests/responses are lightweight JSON files under
`docs/research/support/handoff/requests/` (see `handoff/README.md`). No direct
cross-session delivery is assumed or claimed; if the owner has not provided an
authorized channel/target, this queue is owner-mediated. Requests are
idempotent by `request_id`; states are `pending`, `running`, `completed`,
`blocked`, `failed`.

## Maintenance

After meaningful new records/closeout/registry updates run `build` and `verify`
again; check `experiments_jsonl_parse_issues` in `build_meta.json`. Rollback is
additive: remove `scientific_support.py`, its test, and `docs/research/support/`
(the generated cache is rebuildable). Keep raw originals intact.
