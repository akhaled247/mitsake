# M1436: timed SIU profile is Macondo SIMMING

**Disposition: profile identity verified; no new game or strength claim.**

The pinned Macondo v1.0.8 SIU documentation says `go auto` executes the elite bot's turn and that `autoplayer ... auto` uses that same search. It documents a full-turn `movetime` cap and passes through simulation, endgame, and inference parameters. The M1367 activation record independently gives the Go API's effective `SIMMING_BOT` configuration as `auto sim 1 endgame 1 peg 1 cap 1000 bestcap 10000`. Those are the SIU auto search modes and the documented default rollout caps. M1372 invoked `go auto movetime 2000` against the same pinned binary, local NWL23 assets, one thread, and a 2,000 ms opponent clock.

Therefore M1372 is evidence against the timed v1.0.8 SIMMING/elite auto profile, although its protocol identity was intentionally recorded as SIU `go auto`. Preserve that literal historical label. The audited 462-game result was 228-0-234, cluster match-point mean 0.4935 (95% CI [0.4481, 0.5411]), and mean spread +14.251 (95% CI [+4.063, +24.771]); it does not establish a win-rate advantage or clear an adoption gate. No separate BotRequest match is needed to establish the search-profile identity; the remaining problem is improving Mitsake's play against this serious profile.

Evidence: M1367's `M1367_simming_v108_activation.json`, M1372's `M1372_source_freeze.json`, `M1372_macondo_auto_confirmation_preregistration.md`, and `M1372_results.md`; pinned primary reference: [Macondo v1.0.8 SIU documentation](https://github.com/domino14/macondo/blob/v1.0.8/zigcore/SIU.md), sections “Auto” and “Autoplay”.
