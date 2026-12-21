# M1270 closeout: held-out score-sacrifice guard value

**Development gate passed.** Across 40 public views from 40 M1126 source
clusters, the score guard changed 241/640 native 6x4 choices (37.66%). Its
selected roots exceeded the raw rollout roots by **+1.238 points/decision**
under 32 fresh common depth-2 reference racks/view; the source-cluster
bootstrap 95% CI was **[+0.575,+1.933]**.

All actions were legal and both paired arms completed exactly 24 evaluations
for every choice. Maximum decision wall was 582.92 ms; guarded/raw geometric
mean wall ratio was 1.0035. This supports a separately preregistered Macondo
strength comparison only. It is not a game-strength result, and no production
default is changed.

Preregistration: `M1270_score_guard_heldout_screen_preregistration.md`.
Freeze: `M1269_common_rack_pairing_freeze.json`.
Result: `M1270_score_guard_heldout_screen.json`.
Runner: `../../../mitsake/scripts/m1270_score_guard_heldout_screen.py`.
