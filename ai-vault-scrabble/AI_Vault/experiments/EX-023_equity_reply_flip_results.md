# EX-023 results — equity reply flip

No adoption. EX-024 does not start.

Full-scope prefix seed 20261210: control 44.55 s, treatment 124.13 s. Combined ×10 = **1687 s > 1200 s**. No full-scope match.

Narrow prefix seed 20261211: 39.89 s + 54.73 s. ×10 = **946 s**. Match authorized.

## Narrow match

Native, 40 games, seed **20261221**, `--search-equity-reply-flip --search-equity-reply-scope narrow`. Pytest exit 0 both backends before the match.

| Arm | W–D–L | Mean spread | 95% CI | Wall |
| --- | --- | --- | --- | --- |
| Flip off | 11–0–29 | −42.575 | −69.73 to −15.42 | 602.55 s |
| Narrow flip | 15–0–25 | −23.600 | −48.44 to +1.24 | 922.87 s |

Combined wall **1525 s > 1200 s**. Mean **< 0**. CI lower **−48.44** is not greater than −8.

Gate missed on spread and on wall. Default flip stays off.
