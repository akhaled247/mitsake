# M660 fresh validation split amendment

**Status:** Prospective amendment, recorded before collecting or reading the replacement validation data. Date: 2026-11-15.

## Reason and scope

The original validation block 20293228-20293527 is retired from all future model selection because an earlier one-root/action correctness smoke accessed one example. The later v14 attempt did not execute, and no validation metric or outcome was computed. Preserve the original collector, raw logs, freeze, and disposition. The M660 learning hypothesis and all model/loss/training/selection rules remain unchanged; this amendment changes only the validation input split.

## Fresh allocation

Reserve 300 fresh NWL23 Macondo v0.13.8 HASTY_BOT-vs-HASTY_BOT deterministic games, seeds **20293828-20294127**, for validation/model selection only. Derive seed bytes as `SHA256(UTF8("mitsake:M660:game-seed:<decimal-id>"))`, unpadded base64url; eight autoplay threads; no seat swaps; one 3,600-second collection attempt; exact unique game and turn-ID coverage. No outcome, move, rack, score, or other decision labels may be read until the replacement source/data freeze is verified. Any collection failure retires the entire block.

The previously registered test block **20293528-20293827** remains sealed, uncollected, and unchanged. It may be opened only after source, preprocessing, hyperparameters, epoch-selection rule, selected checkpoint, and test analysis hashes are frozen. These are action-prediction data seeds, not strength-panel seeds. The next unreserved Macondo seed after the new reservation is **20294128**.

## Frozen analysis behavior

After training inputs and replacement validation bytes are frozen, the existing six-pass/three-initialization M660 procedure may use one uniformly sampled root per validation game for epoch selection, under its existing 14,400-second aggregate T4 cap and exact preregistered adequacy gates. No threshold, metric, training example, initialization, loss, or test rule changes. If the connector's execution/artifact handoff has not passed its separately preregistered no-data diagnostic, do not begin training.

## Reproduction

The replacement collection uses `mitsake/scripts/m660_autoplay_collection_v2.py`, the output directory `M-660_validation_v2_data/`, and a pre-collection `implementation_freeze.json` that hashes this amendment, original M660 preregistration, seed ledger, exact sources, Macondo executable, and NWL23 lexicons. Its validator reads only headers, game IDs, turn IDs, and row counts.
