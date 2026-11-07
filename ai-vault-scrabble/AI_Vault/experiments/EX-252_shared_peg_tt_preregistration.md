# EX-252 preregistration — shared state-safe PEG transposition table

Status: closed at the preregistered activation/fidelity gate; no confirm or promotion.
Phase task: M-267.  
Mechanism survey: [M-267 shared PEG TT survey](M-267_shared_peg_tt_survey.md).

## Hypothesis

EX-251's B* scheduler reached finalist expansion but completed zero physical worlds within the 6,000 ms decision cap. Reusing completed depth-qualified alpha-beta transpositions across the related final-draw worlds and root finalists in the same decision will reduce repeated work enough to complete multiple physical worlds, improve PEG activation, and strengthen choices against rung 13.

## Primary intervention

Move the PEG iterative transposition table from per-world scope to one root-decision scope, shared across all final-draw worlds and finalist searches. Retain the current depth field, exact/lower/upper bound semantics, and 32,768-entry cap. Add bag contents to the state key before sharing the table. Instrument total TT probes/hits/cutoffs and hits/cutoffs whose entry was created by a different physical world. No other search or evaluation knobs change.

An incomplete iterative-deepening result or an incomplete physical-world solve may not enter the shared table as an exact value. Stage-zero fallback remains atomic whenever no complete candidate separation is available.

## Correctness gate

Before strength panels:

1. Full pre-change pytest must pass with the project venv; run Rust release tests when needed and rebuild with `VIRTUAL_ENV=ai-vault-scrabble/.venv`.
2. Add small exhaustive finite-world fixtures that compare shared-table PEG values with isolated-table values and exhaustive aggregates. Check that different bag contents cannot share a key, that a completed entry is reusable across worlds, and that depth/bound semantics remain valid.
3. Ensure the 32,768-entry bound remains in force and a deadline returns the existing stage-zero choice if no candidate completes.

## Frozen exploration court

Treatment and independent control: Rust, NWL23, `macondo-simming`, depth 2, 6,000 ms per decision, 12 candidates, 64 requested trials, `equity_score_union`, uniform opponent racks, legacy rollout utility and transition, max-score reply evaluation, spread objective, exact endgame threshold 6, score-sacrifice guard enabled, flat clock policy. Treatment enables the current iterative one-bag PEG path plus decision-scoped shared table. The only new treatment flag is the shared-table intervention. All other optional features stay off.

## Registered seed blocks and panel gates

Registered in `docs/plan/benchmark-seeds.md` before this preregistration and implementation:

- Treatment screen: `20264891–20264895`, 5 games (Amendment 2 replacement).
- Independent control screen: `20264856–20264860`, 5 games.
- Conditional treatment exploration confirm: `20264861–20264870`, 10 games.
- Conditional control exploration confirm: `20264871–20264880`, 10 games.
- Hasty guardrail: `20264881–20264885`, 5 games, diagnostic only.

No consumed, reserved, or abandoned seed block is recyclable. Each five-game arm is capped at two hours; the combined 20-game exploration confirm is capped at four hours. Run screens serially.

Stop EX-252 after screens without confirms if the treatment is crushed (mean ≤−40 or score rate ≤.15), if zero PEG worlds complete, if fewer than two physical worlds complete in aggregate, or if there are zero cross-world TT hits. Otherwise run the two registered 10-game exploration confirms, subject to their combined cap. Screens and exploration confirms are discovery evidence only; they do not clear rung 13. Formal promotion still requires a separately preregistered fresh-seed EX-182 confirm meeting mean spread ≥+8 and 95% CI lower >0.

## Reporting and provenance

Run same-seed timelines for games actually panel-tested. Report treatment/control mean spread and 95% CI, score rate, cap-hit, wall time, worlds completed, total/cross-world TT probes/hits/cutoffs, bound/depth diagnostics, deadline fallback, and 3–5 replay-supported loss patterns with nondeterminism caveats. Record exact CLI, seed blocks, git HEAD, worktree cleanliness, full pytest and Rust test results. The mechanism is based on Macondo's shared pre-endgame/endgame transposition-table design and game-search TT literature; Macondo is GPL and no source or data tables may be copied.

## Amendment 1 — treatment runner wiring and replacement seeds (before valid panel)

The initial treatment launch on `20264851–20264855` exited before game 1 because `play_search_vs_macondo` did not accept the new shared-TT keyword. The runner call chain is now wired through to `SearchAgent`. The launched block is consumed and unavailable for reuse despite having no JSON. Replace only the treatment screen with fresh seeds `20264886–20264890`, registered in `docs/plan/benchmark-seeds.md` before this amendment. The control, conditional confirms, guardrail, court, and result gates are unchanged. No game from the failed launch is part of the panel.

## Amendment 2 — panel JSON serialization and second replacement seeds (before valid panel)

Treatment block `20264886–20264890` completed all five games but the runner failed before writing JSON because `merge_external_scores` did not accept the new flag keyword. This block is consumed and its game lines are not panel evidence. The serializer now records `search_depth2_peg1_shared_tt`. Replace only the treatment screen with fresh seeds `20264891–20264895`, registered before this amendment. All other blocks, court settings, and gates remain unchanged.

## Amendment 3 - per-simulation timeout and third replacement seeds (before valid panel)

Treatment block `20264891-20264895` completed two games, then the Macondo helper timed out on seed `20264893` at the configured 1,200-second per-simulation limit. The panel exited without its final JSON, so the full block is consumed and cannot be reused. Replace only the treatment screen with fresh seeds `20264896-20264900`, registered in `docs/plan/benchmark-seeds.md` before this amendment. The treatment and control screens remain serial, and all other registered arms, court settings, exploration caps, stop gates, and the EX-182 formal promotion criterion remain unchanged. This replacement is an exploration screen under the post-EX-239 policy; the 6,000 ms treatment budget does not alter the frozen 1,200 ms promotion court.

## Final disposition - 2026-11-02

The valid treatment screen on `20264896-20264900` produced mean spread `-27.0` (95% CI `-138.5..+84.5`) and score rate `.40`, but completed zero physical PEG worlds and recorded zero cross-world TT hits. The preregistered activation/fidelity gate failed; no treatment confirm ran. The matched control block `20264856-20264860` completed four games and timed out on the fifth at the 1,200-second helper timeout, leaving no JSON. It is an incomplete diagnostic attempt, not a panel estimate. Results, timeline caveats, and seed disposition are in `EX-252_shared_peg_tt_results.md` and the session143 checkpoint. The next trial uses the post-EX-239 exploration policy; the EX-182 advancement bar is unchanged.
