# M1367 closeout — local v1.0.8 SIMMING activation passed

**Disposition: preflight pass; no match or strength inference.** A small Go probe pinned to `github.com/domino14/macondo v1.0.8` initialized `automatic.GameRunner` with `SIMMING_BOT` and the same release's HastyBot, pointed at the already local `.tools/macondo-v1.0.8/unpacked/data` package and `macondo-zig.exe`. The public API maps SIMMING_BOT to `auto sim 1 endgame 1 peg 1 cap 1000 bestcap 10000`. One seeded first turn completed legally: rack BDEFIUY, 8H EDIFY for 32, one event recorded. Wall was 3,347ms including first-turn setup/lazy work, so it is not a steady-state decision-clock estimate.

The local data package includes NWL23 KWG, preendgame and win-probability assets; executable and lexicon hashes are in `M1367_simming_v108_activation.json`. No local lexicon content was uploaded or sent. The exact probe source and module lock files are under `M1367_simming_v108_probe/`.

This resolves the v1.0.8 API activation issue from M1362. It does not establish fair match timing or a ladder result. Next work must build a version-matched paired-game harness, warm and time both engines, match one-worker resource budgets and rules, preregister adoption criteria, and reserve fresh official seeds before any games.
