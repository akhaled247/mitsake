# M739 preregistration amendment 04: calibration diagnostic

**Before data collection.** The preregistered calibration report is multiclass Brier score per eligible legal-play choice set: sum over legal moves of `(predicted_probability - one_hot_observed_choice)^2`, averaged within each complete game and then equally across games. Report the treatment-minus-control Brier difference overall and by profile; lower is better. This is a descriptive secondary metric and cannot substitute for or alter the heldout log-likelihood gate.
