# M1467 closeout - independent confirmation infrastructure failure

**CLOSED / INFRASTRUCTURE FAILURE / NO STRENGTH INFERENCE.** The source freeze
verified and both smoke arms passed blind audits. Control main completed all
120 games (exit 0). Candidate main stopped at game index 83 / seed 20304168
with `TimeoutError: timed out waiting for SIU engine` after 83 completed games
and 1 game_error progress record (84 game_start rows). No paired summary or
outcome analysis was produced; the preregistered confirmation gate is not
evaluated.

The main seed block `20304127-20304186` remains **INVOKED_RETIRED** and is not
reused; smoke `20304187` remains **INVOKED_RETIRED**. All arm artifacts are
preserved.

Protocol deviation: while diagnosing the failure, shell output from the
candidate stdout tail showed per-game spread lines for games 74-83. This was
not used for any comparative, W/D/L, gate, or tuning analysis, and M1467 is
excluded from strength evidence. A fresh independent confirmation will use a
new prospectively registered seed block with the same arms and gates.

Artifacts: `M1467_main_control_*`, `M1467_main_candidate_*` (partial through
game 83 plus `game_error`), `M1467_source_freeze.json`,
`M1467_common_rack_pairing_confirmation_preregistration.md`, and
`M1467_smoke_*`.
