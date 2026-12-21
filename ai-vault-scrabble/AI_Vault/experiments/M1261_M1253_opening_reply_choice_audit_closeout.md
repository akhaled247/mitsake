# M1261 closeout: protocol invalid

M1261's runner used `candidates=12` with `equity_score_union`, whose implementation unions up to 12 equity-ranked and 12 score-ranked plays. The observed pool sizes were 12-24, not the preregistered maximum 12. The raw output is preserved at `M1261_M1253_opening_reply_choice_audit.json`; its metrics are not interpreted as answering the registered question.

The paired 40-deal sample was frozen before reference evaluation, and the initial rack/bag fingerprints matched within all 40 pairs. M1262 reuses those fixed positions with the intended six-plus-six pool and fresh reference/bootstrap seeds. M1261's seed block was not reused.

Evidence: preregistration `M1261_M1253_opening_reply_choice_audit_preregistration.md`, frozen sample `M1261_M1253_opening_reply_sample_freeze.json`, raw result `M1261_M1253_opening_reply_choice_audit.json`, runner `../../../mitsake/scripts/m1261_m1253_opening_reply_choice_audit.py`.
