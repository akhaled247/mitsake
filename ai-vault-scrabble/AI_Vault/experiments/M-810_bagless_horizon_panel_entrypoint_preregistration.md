# M810 preregistration: expose opt-in bagless search to the Macondo panel

**Status:** registered before changes. **Class:** panel-entrypoint integration and config integrity only. **Strength status:** no match authorized; no seeds reserved.

## Finding and hypothesis

M808 added `bagless_horizon_endgame` to `SearchAgent`, and M809 completed its bagless root action set with pass. Current source inspection found that neither `macondo_match._search_agent` nor `ex043_macondo_panel.py` exposes or forwards this flag. Therefore the verified candidate cannot be selected by the established Macondo panel command, and the planned competitive comparison cannot yet be run through the authoritative harness.

**H-M810:** Adding a default-off `--search-bagless-horizon-endgame` option and threading it through the existing panel-to-match-to-agent construction will select the M808/M809 package only when explicitly requested. Omission leaves the package disabled and all existing panel configs unchanged. The panel JSON will record the flag so frozen-arm integrity checks can distinguish control and treatment.

## Implementation boundary

- Add a default-false CLI flag to `ex043_macondo_panel.py`.
- Pass the value through `play_search_vs_macondo` and `_search_agent` into `SearchAgent`.
- Record the selected value in panel output.
- Retain `SearchAgent`'s existing strict config guard; no default or guard relaxation.
- No change to M794 or earlier artifacts, no seed reservation, no `--execute`, no match launch, and no promotion.

## Verification and falsification

Run focused tests that verify: CLI help exposes the flag; `play_search_vs_macondo` forwards it to the agent factory; enabled construction reaches the existing guard and config; disabled/default construction remains false; and the panel report contains an explicit false/true value for the selected arm. Run the existing focused M808/M809 integration suite, the focused panel/agent tests, and a zero-game parser/config preflight only. Do not use an official seed during this experiment.

The hypothesis fails if the flag is accepted but not propagated, disabled remains active without explicit opt-in, incompatible settings bypass the constructor guard, or output omits/misstates the active configuration.

## Continuation

After the gates pass, a separate competitive preregistration is still required. The authenticated Colab bridge passed a T4 smoke and cleanup, but no tournament lexicon, source archive, or game data has been uploaded. Before a Colab competitive run, freeze the remote runtime/build path and ensure the existing NWL23 engine-development rights cover private ephemeral cloud processing. Fresh official seed 20297485 remains unreserved. M794's outcome and advancement criteria remain unchanged.
