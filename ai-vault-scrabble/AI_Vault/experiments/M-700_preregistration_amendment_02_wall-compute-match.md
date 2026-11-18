# M700 preregistration amendment 02: match observed decision compute

**Date:** 2026-11-17, before any Macondo seed reservation or strength-game collection. This supersedes the original candidate-trial parity requirement for arm matching. The treatment mechanism, opponent strata, outcome, source seed proposal, confidence reporting, 3,600-second combined cap, and no-promotion status remain unchanged.

## New pre-data evidence

After the fill-to-12 correction, six paired local NWL23 roots had exactly 24 completed depth-2 trials in both 6x4 control and 12x2 treatment, with zero fallbacks or cap hits. Despite equal trial counts, control wall times were 1371, 179, 204, 245, 270, and 323ms; treatment times were 777, 263, 230, 819, 885, and 923ms. The first root includes native initialization/warmup and is not representative. Across the five warmed roots, treatment consumed 3,620ms and control 1,221ms (2.96x). Thus a nominal rollout call is not a compute-equivalent unit: the broader score-selected actions make the rollout workload substantially more expensive, plausibly through more costly reply generation. This invalidates the original equal-trial interpretation as a fair compute match.

A second six-root local pilot compared **6 equity x 16 trials (96 calls)** against **12 fill-to-12 x 2 trials (24 calls)**. Both arms completed all calls without cap/fallback. Across the five warmed roots, summed wall time was 4,148ms control versus 4,277ms treatment (treatment/control 1.031); including the differently initialized first root, the ratio was 0.950. These six generated roots are feasibility observations only, not strength evidence or Macondo outcomes.

## Amended comparison and gates

- **Compute-matched control:** `equity`, 6 candidates x 16 trials.
- **Broad-support treatment:** `equity4_score8_fill12`, 12 candidates x 2 trials.
- All other frozen depth-2 settings remain identical; root work is capped at 6,000ms per decision. Report actual full/fallback trials, cap hits, per-arm and per-opponent total SearchAgent decision wall, p50/p95 per-decision wall, and total match wall.
- The mechanism contrast is now broad support with fewer samples per action versus narrow support with more samples per action at approximately matched observed CPU wall. Do not describe this as equal rollout count. Require aggregate treatment/control SearchAgent decision-wall ratio within [0.90,1.10] and each opponent stratum within [0.85,1.15] for any compute-matched strength interpretation. A differential cap/deadline or integrity failure invalidates that interpretation. If time ratios miss the gate, preserve game outcomes as exploratory strength-versus-cost evidence only; no compute-matched improvement claim.
- The panel still uses the preregistered seat-balanced 40 games/opponent schedule, common seed pairs across arms, and one 3,600-second combined cap. No panel-size reduction or replacement games. If the runtime cap prevents completion, stop and retire all reserved frames; do not continue on replacement seeds.

The change is authorized by outcome-free local runtime evidence and is necessary to maintain a fair compute comparison. It does not relax any strength or promotion criterion. The research question is sharpened from equal call count to equal measured decision work; all source-seed observations remain uncollected.
