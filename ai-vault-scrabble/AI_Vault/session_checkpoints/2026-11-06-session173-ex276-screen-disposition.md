# Session 173 — EX-276 paired screen disposition (2026-11-06)

## Current state

- HEAD: `24f491e`; working tree remains dirty. No commit was made.
- Rung 13 remains blocked. EX-276 did not promote or change defaults.
- EX-276 treatment and control screens and all ten replays are complete. Treatment was not crushed but failed the preregistered compute-match gate by a wide margin. Conditional confirms and hasty guardrail were not run; their seed blocks are retired.
- M-307 is complete. M-308 is active to survey a distinct mechanism. Next fresh strength seed is `20266109`.

## EX-276 disposition

Treatment mean +35.4 (95% CI [-57.05, +127.85], score rate .40); control -17.2 ([-46.43, +12.03], .40); paired mean +52.6 ([-80.86, +186.06]). Treatment used 9,727.15ms/search decision versus 5,593.49ms for control (+73.90%), outside the preregistered ±5% matched-compute gate. Treatment hit the 6,000ms rollout cap on 52/56 decisions; control hit it on 24/58. Treatment logged 12,800 board-bingo stratum trials and 1,513 support fallbacks. No confirm or guardrail was eligible.

Live/replay exact move agreement was 34/56 treatment and 28/57 control common search moves. Treatment replay completed five games/120 turns; control completed five games/118 turns. Control replay included one unusually expensive Macondo decision (about 4.37 GB resident) but completed under its configured timeout. Replays remain forensic because timed search diverged.

See [EX-276 results](../experiments/EX-276_bingo_aware_empirical_win_results.md). Seeds `20266079-20266083` are consumed; conditional confirm `20266084-20266103` and guardrail `20266104-20266108` are retired unused. Next fresh seed `20266109`.

## Checks and artifacts

- Implementation focused tests and release build were recorded in session172; no full pytest was run under the post-EX-239 policy.
- Both five-game panel arms completed within their two-hour caps. Treatment wall time was 1,237.35s; control was 1,930.29s.
- JSON, live timelines, replay timelines, preregistration, results, seeds, and routing were reconciled. No quality floor was weakened.
- Promotion remains frozen on EX-182; only a fresh significant-win confirm can clear rung 13.

## Next action

Survey and preregister one distinct mechanism under the post-EX-239 exploration policy, register fresh seeds before code, then implement and continue the full focused-correctness/release-build/panel/replay/disposition loop. Do not repeat EX-276 support generation or tune its screen outcomes. No commit.