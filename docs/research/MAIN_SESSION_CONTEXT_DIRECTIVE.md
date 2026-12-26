# Main-session context-management directive (queued 2026-12-26)

Target session: `ses_d4ffcf811ffexxDHtXQbn6hjwu` ("Mitsake M1413 experiment handoff").
Queued message id: `msg_2b0ae4dd9001jMCVZXEWpKqC6c`.
Mechanism: OpenCode 2.6.7 session inbox `POST /api/session/<id>/synthetic`
with `resume:false` (non-interrupting steering; no session restart/reset).
Prior protocol directive `msg_2b0a693f6001mAIOZSLsBZ2Nbf` was no longer pending
in the main inbox at this check (consumed/delivered while the session continued
running). Main session remained running; no restart/pause/termination occurred.

## Directive text

Context-management and inference-efficiency policy is installed. Do not restart,
reset, compact, or abandon current work. At your next safe operational boundary,
load the project-local skill `continuous-context-management` via the `skill` tool
(exact path if discovery is unavailable:
`.opencode/skills/continuous-context-management/SKILL.md`), and use the updated
`scrabble-autonomous-research` protocol. Current measured context is ~76% of the
1M window (auto-compaction trigger 850k); refresh
`docs/research/SESSION_CHECKPOINT.md` at that boundary and run the deterministic
local monitor `mitsake/.venv/Scripts/python.exe docs/research/context_dashboard.py --record`
(no LLM). Keep raw outputs on disk, read bounded summaries, preserve stable
prompt prefixes/cache, load skills only when relevant, never reset on a fixed
schedule or cache hit rate alone, checkpoint before any compaction, and never
enable paid fallback. Verified mechanisms/limits are in
`docs/research/OPENCODE_CONTEXT_MECHANISMS.md`; live state is in
`docs/research/CONTEXT_STATE.md`. All existing gates, seeds, constraints, and
autonomous research work remain in force — continue research, do not divert into
an extended infrastructure project.
