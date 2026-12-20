# M1189 Macondo v1.0.8 GCG player mapping diagnostic

**Scope: seedless integrity diagnostic only.** M1188's public history contained `p2 VERSUS` then `p1 BU.GEE`, while Macondo reported external engine player 0. M1188 did not preserve `#player1/#player2` names, so the external bot's GCG seat remains unidentified.

Run one new HASTY_BOT/Mitsake seat-swapped pair at development seed `118500603`, on the same local NWL23 setup. On bridge failure, preserve only player tags, custom-player index, public move notation, scores, totals and the external process's player index; never persist any rack field. Stop on the first integrity error. No outcome inference, retry, replacement seed, or official seed use.
