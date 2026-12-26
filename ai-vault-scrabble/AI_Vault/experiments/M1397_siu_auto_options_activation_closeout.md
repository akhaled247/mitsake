# M1397 closeout — explicit no-inference auto search missed the stop bound

**Disposition: candidate activation failed; no outcome inference.** On one synthetic opening position, pinned Macondo v1.0.8 Zig with the explicit no-inference SIMMING-policy parameters did not return a `bestmove` before the 2,080 ms host bound; the external-stop search raised `TimeoutError`. A follow-up command-grammar diagnostic without the external stop also produced no move within 8 seconds. This leaves parameter acceptance vs. native search work unresolved; it is not evidence of a game-strength effect.

A separate default-profile opening control returned legal `8H.OURARI` in 2,074.456 ms native wrapper time (2,092.427 ms including setup). The control used another synthetic seed and is descriptive only, not a matched comparison. Do not call the explicit profile clock-feasible or SIMMING-equivalent under a 2-second clock. No default change.

The typed `SiuAutoOptions` API only serializes the documented parameters and passes focused unit tests. The failure appears in native completion of this explicit search request; no root cause was isolated. Evidence: `M1397_siu_auto_options_activation_preregistration.md`, `M1397_source_freeze.json`, `M1397_command_grammar_diagnostic.json`, `M1397_default_control_diagnostic.json`, and the captured activation timeout.
