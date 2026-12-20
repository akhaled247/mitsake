# M1190 Macondo v1.0.8 GCG line-format diagnostic

**Scope: seedless adapter diagnostic only.** M1189 preserved two parsed GCG actions but may have omitted other public action-line forms. It also used `gamePairs=true`; M1190 isolates one game and logs every GCG move line after redacting the pre-move rack token.

Run one NWL23 game, seed `118500604`, with HASTY_BOT as player 1 and Mitsake CUSTOM_BOT as player 2, using the same development profile. On failure, retain only GCG player tags and public move notation/score/total fields, with every rack string removed. Stop at the first error. No outcome analysis, retries, replacements, or official match seeds.
