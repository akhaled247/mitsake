# M1385 closeout — prior telemetry lacks opponent choice state

The proposed training/held-out scoring did not start. M1350 contains 798 Macondo decision events and M1372 contains 5,731, but these rows record neither `public_view_before` nor `move_before` for Macondo. The actual move is represented only by public notation/score, while its own rack is absent; existing `public_view_before`/structured action rows are SearchAgent-only. Therefore these files cannot support a rack-conditioned likelihood comparison among max-score, max-equity, or LEVEL5-style replies without inventing the missing information.

No legal moves were generated, no policy losses were computed, and no game outcomes or hidden-rack fingerprints were read. No seed was consumed and no engine code/default changed. The next data acquisition must explicitly capture Macondo's own decision view/rack locally, with a separate privacy and seed protocol, before attempting this model test.

Artifacts: `M1385_macondo_reply_choice_prediction_preregistration.md`, `M1385_source_freeze.json`, and `mitsake/scripts/m1385_macondo_reply_choice_prediction.py`.
