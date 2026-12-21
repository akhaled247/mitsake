# M-986 smoke integrity stop

M-986's one authorized smoke seed `98600001` was invoked once. The panel exited **1** after **7.94 seconds**, before any BestPlay call or complete game. Its single helper trace record has return code **1**, no timeout or CPU-limit flag, `bestplay_entered=false`, no response, and no timing telemetry. The result JSON is absent; the outcome-blind audit is **FAIL / incomplete run**. No scores, plays, or other game outcomes exist or were inspected. No official seed block was reserved or invoked.

The exact pinned FAST_ML bridge error was: `open C:\GitHub\scrabble\.tools\m986-fastml-bundle\data\letterdistributions\english: The system cannot find the path specified.` The first M-986 bundle contained the pinned Macondo executable, NWL23 KWG/KLV2, and model, but omitted the English letter-distribution data required before CGP parsing. This is a packaging failure, not an engine or strength result.

Retire smoke seed `98600001`; do not rerun it. The M-986 route is closed under its preregistered fail-closed smoke rule. Its unused official block `20300775–20300874` was never reserved and remains unavailable to this route. A new comparison requires a fresh prospective route, fresh smoke seed, corrected complete data bundle, and independent freeze. No outcome inference or default change.
