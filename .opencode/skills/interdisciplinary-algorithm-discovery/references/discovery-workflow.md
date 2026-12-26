# Discovery workflow, triggers, portfolio, and knowledge transfer

## Bounded session template

Use at a safe research boundary; never interrupt an active experiment. Keep it
compact and reuse existing state files.

1. **Evidence snapshot:** read current `SESSION_CHECKPOINT.md`, `EXPERIMENTS.jsonl`
   (bounded recent records), and run:
   ```powershell
   python docs/research/discovery/tools/discovery_tools.py triggers
   ```
2. **Problem statement:** one sentence naming the observed bottleneck and the
   uncertainty to reduce.
3. **Divergent generation (independent, no evaluation):** write 4–6 mechanism
   candidates covering first-principles reformulation, cross-domain transfer,
   assumption challenge, and elimination of the bottleneck. Label each as
   idea/assumption/prediction; avoid anchoring on the incumbent design.
4. **Convergent evaluation:** evaluate candidates against validity, feasibility,
   cost, information gain, and novelty relative to closed routes. Use
   `validate-proposal` and, for transfer, `transfer-search`.
5. **Select at most one cheap falsification** (or explicitly decide no experiment
   now). Do not turn a finding into a production change without existing gates.
6. **Record** only durable results in existing research overlays: update
   hypothesis backlog/state as needed, append structured experiment record per
   existing route, add verified transfer rows to the local library, and note the
   portfolio allocation rationale in roadmap/state. Do not create a parallel
   ledger or add busywork to routine cycles.

## Event triggers (evidence-based, not mechanical)

Run `triggers` at cycle boundaries; interpret flags with context:
- `no_accepted_in_window`: no newly accepted improvement in the recent evaluated
  window.
- `consecutive_no_advance`: repeated immediate failures.
- `repeated_screen_confirmation_failure`: screen passes fail fresh-seed
  confirmation (proxy not predictive).
- `repeated_closed_directions`: multiple no-advance outcomes in same mechanism
  family; do not retune on same cohort.
- `direction_concentration`: most recent experiments share one direction with no
  accepted advance.
- `diagnostic_or_invalid_drift`: many diagnostics/aborted runs without a
  decisive falsification.
These never restart sessions, alter goals, or cancel jobs. They flag a bounded
strategic reconsideration.

## Portfolio heuristic (initial; adapt by evidence)

~50% established promising approaches · ~25% new algorithms · ~15%
interdisciplinary/literature discovery · ~10% strategic synthesis. These are
directional, not mandatory quotas; adjust for maturity, compute cost, uncertainty,
and observed productivity. Prefer a small number of high-information tests.
Record the rationale in `RESEARCH_ROADMAP.md`/`RESEARCH_STATE.md` (overlay), not
in a new competing system.

## Automated algorithm discovery preconditions

Before local evolutionary/program search:
- objective function tied to a registered metric or explicitly labeled proxy;
- cheap reproducible evaluator with frozen inputs;
- bounded candidate representation (parameters, rule grammar, small expression
  tree) with correctness constraints;
- independent split (cluster-disjoint/heldout roots) to detect overfitting;
- local deterministic bulk evaluation (LLM only for structure proposals/
  interpretation, never per-candidate API calls by default);
- archive/selection and reproducibility log;
- correctness and research acceptance gates unchanged for any engine candidate.

Extract general principles from FunSearch/AlphaEvolve/ShinkaEvolve/OpenEvolve
instead of installing frameworks (heavy dependencies, external LLM keys, paid
cost, licenses/security differing). See `docs/research/discovery/EXTERNAL_RESOURCES.md`.

## Literature discovery

Use existing `paper-lookup`/`literature-review` or direct OpenAlex/Crossref/
arXiv/Semantic Scholar queries. Search the underlying computational concept
(e.g. ranking and selection, adaptive simulation allocation, Bayesian belief
update, variance reduction) as well as Scrabble. Bound queries; record query,
date, database, identifier/DOI/arXiv, access/verification status, relevance, and
proposed transfer. Prefer primary sources; do not claim novelty from a bounded
empty search; never fabricate citations or claim a paper demonstrated something
it did not. Check source provenance before recording.

## Knowledge transfer registry

`docs/research/discovery/transfer_library.jsonl` is append-only compact memory;
`TRANSFER_LIBRARY.md` is the human index. Fields mirror the 10-field transfer
contract plus source, status, evaluated_in. Existing canonical sources remain:
- `docs/research/LITERATURE.md` and vault `papers/`/`references/`/`RESEARCH_INDEX.md`;
- vault `CROSS_GAME_INSIGHTS.md` and `STRENGTH_CROSS_DISCIPLINE_NOTES.md`;
- `docs/research/NEGATIVE_RESULTS.md` and closed experiment artifacts.
Do not duplicate; link and update statuses in new rows when an adaptation is
tested. Retrieve with `discovery_tools.py transfer-search --query "..."` instead
of loading the whole library.

## Independent perspective (bounded)

For ambiguous mathematical derivations or stalled architecture decisions where
expected value justifies cost, give a fresh-context reviewer the problem and
evidence first, without showing the original proposal, to reduce anchoring.
Same authorized model, no paid fallback, bounded response, not a competing
research session; integrate only verified claims. Do not use for routine edits.
