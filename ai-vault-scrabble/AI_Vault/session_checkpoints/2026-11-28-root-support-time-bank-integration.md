# Root support cost audit: game-time-bank integration

Date: 2026-11-28

## Scope

Close the authorized `ROOT_SUPPORT_COST_AUDIT` by checking that the selected cached one-pass root ranker runs through Mitsake's existing finite per-game clock path. This is a synthetic integration diagnostic only. It is not a strength result, a complete game, or a Macondo comparison.

## Selected implementation

Keep the cached static-equity keys and one-pass `equity_score_union` support ranking enabled on the normal path. The fresh held-out reduced-budget audit (H7-H9, 15 paired repetitions per arm) supports this integration: 20% lower per-decision cap produced 18.8% lower median decision wall time while choosing the exhaustive synthetic static-equity top in all 15 treatment calls, versus zero controls. These are synthetic per-decision measurements; no strength conclusion follows.

## End-to-end synthetic clock check

- Lexicon: a locally constructed 13-word toy lexicon; no external lexicon asset or match seed.
- Game: `Game.new(..., seed=314159)`, Mitsake SearchAgent using `game_time_bank` versus seeded RandomAgent; 8-turn safety guard.
- For a short integration run, bank was set to 2,400ms initial, 600ms base decision, 800ms max decision. The game-time policy's production 250ms reserve and required serial 12x64, 6,000ms court remained active.
- Four Mitsake decisions received caps 600, 800, 800, 800ms. Accounted total was 286.42ms; remaining bank 2,113.58ms; total and per-decision overruns were zero. All eight turns were accepted by `Game.apply`.
- The run ended at the explicit `turn_limit` guard, so no outcome or full-game inference is made.
- First attempt exposed a stale installed native extension (Python passed 66 positional arguments while the extension supported at most 63). Rebuilt from the workspace using `.venv/Scripts/python.exe -m maturin develop --release`; the rerun passed. This is an environment/build synchronization issue, not a source behavior change.

## Disposition and next deliverable

`ROOT_SUPPORT_COST_AUDIT` is complete. Retain the one-pass root support integration, keep it within the existing clock policy, and make no champion/default or promotion change. Next deliverable: prepare a fresh, preregistered paired full-game total-thinking-time confirmation against pinned Macondo v0.13.9 SIMMING, with process/seed reconciliation and all existing promotion gates. Do not launch the official panel until NWL23 rights scope and reliable long-match hosting are resolved. Continue only local, seedless correctness/profiling work in the interim; no M874 or open-ended discovery.

## Natural-completion toy game clock check (2026-11-28 continuation)

A second asset-free end-to-end run reached a rules end rather than the safety guard. The locally constructed toy-lexicon game (`Game.new` seed 271828) ended by `six_zeros` after 19 turns; Mitsake used the game-time-bank SearchAgent on 10 turns against RandomAgent. A deliberately small synthetic bank (2,400ms initial, 300ms base, 400ms max) assigned 300ms then nine 400ms caps. Mitsake decision wall summed to 335.80ms, 2,064.20ms remained, and total/per-decision overruns were zero. Whole-game wall was 347.62ms. This verifies per-game accounting through a naturally terminating toy game, but it is not representative of NWL23, Macondo, or competitive strength and cannot establish a full-game efficiency advantage.

Process/seed reconciliation: no benchmark or Macondo match process was live at audit time (the only command-line match was this inspection shell); official seed 20297485 remains unreserved/uninvoked and unavailable under the unresolved M796 host and M815 rights gates. No seed was consumed by this toy game; its Game.new RNG seed is synthetic and not from the official ledger.

Next: retain the one-pass ranking integration, no promotion/default change. Continue local asset-free work. A full-game Macondo confirmation protocol may be frozen and run only after rights scope and reliable host are resolved; do not invoke or reserve official seeds before both gates clear.

## Cached ranker tie-boundary correctness follow-up (2026-11-28)

Compared the selected cached one-pass `equity_score_union` ranker with the legacy repeated-equity comparator. Added a native regression test using 24 tie-heavy synthetic plays, five input rotations, and seven candidate widths (1, 2, 3, 7, 12, 24, 30). The cached and legacy ordered support identities matched in all 35 cases. All three `root_ranking_deadline_tests` pass in release mode, including exhaustive-support parity and expired-deadline behavior. No search policy or default changed. This verifies support-selection parity only; it does not strengthen competitive evidence or establish Macondo superiority.

Current disposition: retain the faster cached one-pass implementation. Continue toward fresh full-game paired Macondo confirmation when both external gates clear; until then, source/correctness work remains local and asset-free. Official seed 20297485 remains unavailable.
