# M621 results: policy-portfolio quality-diversity state discovery

**Disposition:** State generation succeeded across several descriptor cells; the independent unpruned oracle failed its fixed feasibility cap on every selected development state. No move-quality or strength claim.

## Frozen run

- Primary family: **Other — adversarial position discovery / quality-diversity state generation** (family streak 1).
- Seeds `62110001–62110064`, 32 development and 32 held-out; four fixed policies cycled evenly. All 64 games completed in 111.961 seconds.
- The corrected cohort and implementation were frozen before move/oracle evaluation. The frozen archive retained 8 development and 8 held-out states across 4 of 6 cells in each split.
- All 16 retained states passed a read-only audit of the tile invariant, bag-empty public reconstruction, legal-play count, descriptor-cell identity, and state identity. Held-out action and oracle values were not opened.

## State-generation coverage

Development retained two states in each of these cells: rack 7–8 with 13–32 plays; rack 7–8 with 33–64 plays; rack 9–10 with 13–32 plays; and rack 9–10 with 33–64 plays. No development state appeared in the 1–12-play cells. Held-out collection included one rack-7–8/1–12-play state, but its exact value remains sealed.

All four source policies contributed states in each split. Development retained counts were greedy 1, score-top-4 2, short-shed-to-10 1, and minimum-shed 4; held-out counts were 1, 2, 2, and 3 respectively. The policy portfolio therefore changed generator coverage relative to M619's homogeneous greedy cohort, but low-branching support is still sparse.

## Exact-reference feasibility

Four development states with <=32 legal root plays were submitted to the independent unpruned oracle. All four reached the fixed 30,000-call cap; none completed. Thus the development gate failed before any exact regret values existed, and no held-out oracle evaluation was run. This is a reference-compute feasibility failure. It does not imply good baseline decisions or poor ones.

## Artifacts and reproduction

- `M-621_policy_portfolio_state_discovery_preregistration.md`, `M-621_external_research_audit.md`
- `M-621_implementation_freeze.json`, `M-621_position_cohort.json`, `M-621_cohort_freeze.json`
- `M-621_cohort_integrity_audit.json`, `M-621_development_results.json`, `M-621_heldout_results.json`
- Runners: `mitsake/scripts/m621_policy_portfolio_state_discovery.py`, `mitsake/scripts/m621_audit_cohort.py`
- Reproduction command: `mitsake/.venv/Scripts/python.exe mitsake/scripts/m621_policy_portfolio_state_discovery.py` (do not rerun; the M621 seed block is spent).

No benchmark threshold, champion, default, or promotion gate changed. Preserve held-out M621 values unopened. The M621 seed block is retired.
