# M817 preregistration: parallel principal-variation scouts for bagless horizon search

**Primary family:** Search structure and endgame solving. **Status:** registered before implementation. Default-off research integration only; no champion/default changes, official seed, match, or cloud transfer.

## Evidence and hypothesis

M816 observed M808/M809 bagless-horizon treatment agreement with Macondo v0.13.9 SIMMING endgame policy on 6/8 fresh local 7-10-tile positions, versus 4/8 for the default. Its 6-second single-worker route averaged 3.954s decision wall and 3.848s process CPU, about 24.7x the control wall. M816 is a development fixture, not held-out evidence. The serial implementation in `mitsake/scrabble_native/src/endgame.rs` searches shortlisted root candidates one at a time; pinned Macondo's endgame source uses parallel solver workers.

Hypothesis: parallel principal-variation scouts for the non-PV shortlisted root continuations, followed by serial full-window re-search of any fail-high candidate, can preserve the serial common-depth move/value and reduce decision wall on the M816 positions with bounded CPU overhead. One PV line keeps the shared transposition table; scout workers use independent tables. Each iteration is a barrier: publish its result only if all root candidates finish; on interruption retain the last completed iteration.

## Frozen treatment and tests

- Add an explicit worker argument (default 1) to the existing default-off bagless route. Test 4 workers, with no other search or candidate-generation change. Preserve serial behavior when workers=1.
- Use only the eight M816 position states and frozen Mitsake settings as development/performance fixtures. They are not a confirmation set. Compare serial and four-worker routes on identical state/order/candidate policy with the same 6,000ms total decision cap.
- Correctness gate: release native build; deterministic native fixture checks that serial and parallel select the same action and score at each completed depth; legal-move/tile conservation; forced interruption returns a legal last-completed-depth action and never a partial iteration. Four-worker code must not alter default routing.
- Performance gate on M816 fixtures: report paired per-position wall and process CPU; descriptive pass requires median parallel/serial wall ratio <=0.75 and geometric mean CPU ratio <=1.35. Also report deadline incompletions and max ratios. No statistical strength inference from n=8.
- If parity fails, stop and diagnose without reading action-agreement results. If correctness passes but cost gates fail, preserve implementation as opt-in only and disposition it as a performance no-go; no threshold changes or retuning on these same fixtures.

## Resources, source, and promotion boundary

Local Windows only; maximum 8 positions x two arms x 6 seconds, plus focused correctness checks. No fresh positions or seed use; reuse is limited to registered development/performance fixtures for this new structural mechanism. No Macondo helper invocation, CGP, network, or lexicon/data transfer. Reimplement the documented PV scout/re-search mechanism; do not copy GPL Macondo source. Pinned Macondo v0.13.9 source reference: `.tools/macondo-v0.13.9-context-bound/endgame/negamax/solver.go` and `ai/bot/elite.go` at the M812 source-only pin. M817 cannot promote the bagless route or support general-strength claims; competitive selection still requires the authoritative panel and promotion court after rights/host gates clear.

## Reproduction

Implementation source: Rust endgame/native bridge plus the existing default-off SearchAgent and EX-043 option path. Development runner: `mitsake/scripts/m817_parallel_bagless_search.py`. Build focused native extension, then run the runner from the repository root. Freeze implementation and M816 fixture hashes before timing; write results once under `AI_Vault/external_runs/M817/`.
