# M1305 protocol amendment 01 — smoke adapter recovery

The first smoke invocation used fresh development seeds 13050991–13050992 and collected two eligible public views. It then stopped before counterfactual evaluation because the existing M1106 replay adapter requires a source/game/index envelope around each view (`KeyError: 'source'`). No hidden-world assignment, terminal rollout, or outcome was produced. Preserve its view, empty progress file, source freeze and this failure; do not overwrite them.

The adapter now wraps the frozen public view with the required `source=M1305`, game index, turn index and development-result metadata. This changes only runner input serialization; policy, phase, seeds for the main pilot, and gates are unchanged. The corrected smoke uses disjoint development seeds 13050981–13050982 and separate `M1305_smoke02_*` outputs before the registered main pilot can start.
