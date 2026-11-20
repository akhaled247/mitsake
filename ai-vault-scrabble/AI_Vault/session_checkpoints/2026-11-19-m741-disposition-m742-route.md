# 2026-11-19 M741 disposition / M742 selected route

## Current authority

Continue NWL23-MACONDO-ELITE. Champion `champion-guarded-legacy-depth1`, production defaults, official Macondo ladder, and promotion gates are unchanged. Preserve the existing dirty worktree; no commits/pushes.

## M740 and M741 dispositions

M740 registered Root candidate generation/QD but its one-shot fixture seed 7400001 produced no eligible root. No exact values/source frame; retire seed without replacement.

M741 registered Compute allocation event-keyed common-random-world coupling. Primitive event-key tests passed 10/10 in 0.17 seconds. Full Tier1 fixture generator used exactly six fixed deterministic canonical-deck rotations (offsets 0,17,34,51,68,85), processed 192 plies, and found five eligible roots instead of six (two per bag stratum). The frozen gate discarded all root rows; no values, exact search, rollout, covariance, or regret were computed. Rotations are exhausted; no additional trajectory/seed is allowed. M741's algorithm hypothesis remains untested. Runner import failures before generation and corrected module command are archived.

Both M740 and M741 are infrastructure-only. Therefore the last substantive family is M739 Opponent action/reply, streak 1. The historical Root and Compute registrations do not advance/reset the family streak. M740's earlier statement that its registered family reached streak 1 is superseded for current routing by `experiments/M-740_family_streak_correction01.md`.

M739's conditional model failed development (-0.45495 nats/choice; descriptive CI [-0.55699,-0.35904]); confirmation was not collected. Seeds 20297000-20297039 and unused 20297040-20297079 are retired; next fresh Macondo seed remains 20297080. Never use M739 labels. M738 source frame/data remain excluded.

## M742 selected, then corrected before preregistration

The first M741 slate selected direct public-observation MCTS, but a preselection audit then found EX-242's closely related shared-info UCB ISMCTS treatment was crushed on its five-game Macondo-simming screen (-50.8 mean; confirm not run). The direct-MCTS selection is therefore superseded before preregistration; no M742 code, data, or seeds existed. M683's MCTS was untested due cohort infeasibility, and M736's batch evaluator only showed diagnostic speed, not strength.

A corrected three-family slate selects a different Search mechanism for M742: delayed-resolution hidden-history subgame search. M718's exact toy fixture supported the abstract information-set mechanism, while its Scrabble adapter hit the 6s feasibility cap before producing diagnostics or values. M742 must differ from both EX-242's UCB visit pooling and M718's unchanged timed-out probe. This remains an untested hypothesis.

Before implementation or seed reservation, audit M718's prototype/interfaces and current Macondo champion/opponent/clock configuration. Define a structural delta, then preregister exact toy parity, bounded Scrabble runtime feasibility, and a fresh competitive screen. No seeds are reserved and no code for M742 has been changed.

## Exact continuation

1. Read `M-742_preselection_audit01_existing_search_failures.md`, the corrected slate, EX-242 result, and M718 disposition/preregistration.
2. Audit `m718` implementation and identify a genuinely different runtime/search structure; do not reproduce EX-242's UCB-ISMCTS package or rerun M718's timed-out probe unchanged.
3. Verify current Macondo/champion/clock configuration, then preregister exact toy parity, bounded Scrabble feasibility, and a fresh compute-matched competitive screen before implementation/seeds.
4. Freeze implementation/config before fresh target-seed reservation. Next Macondo seed is 20297080.
5. Run correctness and runtime feasibility first, then a frozen exploratory panel; only official promotion criteria can support adoption.

## Artifacts

- M740: `experiments/M-740_disposition.md`, `M-740_seed_retirement.json`, family correction01.
- M741: `experiments/M-741_disposition.md`, `M-741_fixture_retirement.json`, `M-741_deterministic_public_roots.json`, implementation freeze and amendments, Tier1 result.
- Selection: `experiments/M-741_post_disposition_three_family_slate.md`.
- Corrected M742 selection and audit: `experiments/M-742_preselection_audit01_existing_search_failures.md`, `M-741_post_disposition_three_family_slate_correction01.md`.
- M741 code preserved as research-only: `mitsake/scrabble_engine/m741_coupling.py`, `m741_fixtures.py`; no full Tier1/algorithm mechanism pass.
