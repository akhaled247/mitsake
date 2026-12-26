# M1435 result: reply-threat action screen

**Disposition: registered advancement gate failed; no engine change.**

The outcome-blind screen evaluated 116 outcome-blindly selected M1372 public roots in the bag-1–14 phase, with 32 common public-rack worlds per root split evenly between selection and holdout. Six actions changed, meeting the activation floor. On holdout worlds, candidate actions reduced the probability of a legal opponent reply scoring at least 50 by 0.00539 (0.54 percentage points); the pairing-cluster bootstrap 95% interval was [−0.01401, −0.00054]. The required practical reduction was at least 0.03, so the registered gate failed. Mean maximum-reply score changed by −0.144 points and static equity by +0.067.

This confirms a small predictive effect on sampled public worlds, not meaningful decision value or playing strength. No game outcomes were read by the action-screen runner, no serious-opponent match was authorized by the failed gate, and no policy was integrated. Stop this particular threshold-threat chooser; do not retune its gate from these results.

Reproduction: `mitsake/scripts/m1435_reply_threat_action_screen.py`; frozen inputs and metrics: `M1435_results.json`; preregistration: `M1435_reply_threat_action_screen_preregistration.md`.
