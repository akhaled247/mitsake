# M1414 protocol amendment 01 — smoke log redirection and audit input list

Before main invocation, the smoke arms were launched with PowerShell combined redirection (`*>`), so separate `M1414_smoke_<arm>_stderr.log` files were not created while `M1414_smoke_<arm>_stdout.log` contains combined output. The frozen `m1414_panel_tools.py` audit hashes every listed smoke input, including stderr, and therefore could not run its input-hash block as written.

The smoke integrity checks were run by an outcome-excluding auxiliary script applying the same `m1247_view_generation_audit.audit_records` checks and the same expected panel configuration fields. It hashed all existing smoke inputs and recorded `combined_stdout_stderr=true` and `missing_stderr_log=true`. Both smoke arms passed with 2/2 games each, zero integrity errors, and expected configurations (control `search_endgame_aware_eval=false`, candidate `true`). No outcome fields were analyzed.

Main arms are launched with separate stdout and stderr redirection so the frozen audit tool runs unchanged. This amendment changes no experiment arm, criterion, seed, clock, or analysis rule.
