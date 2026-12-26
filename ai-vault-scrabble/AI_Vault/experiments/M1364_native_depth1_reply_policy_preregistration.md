# M1364 preregistration — native T=6 reply sampling at production depth one

## Question and mechanism

Does replacing each sampled opponent rack's max-score reply with one full-support T=6 static-equity-softmax reply change production depth-one root decisions within the same game clock? This is the native performance implementation of an existing response policy, not a trial-count increase, root-pool change, or Python fallback.

M1272's audited 6x4 depth-one calls averaged 80.6 ms under a 2,000 ms decision cap. M1258's uniform 6x64 policy used about 12x more SearchAgent game time without improving WDL or spread. M1163 found actual Quackle replies were max-score only 32.9% of the time, which motivates a policy model but is not value evidence. M1363 showed the Python T=6 reference takes 8.41 s for 24 trials and cannot be used under the production clock. M1364 moves the same existing full-support online softmax move sampler into the native D1 hot path.

Freeze 6 roots, 4 independent opponent-rack trials per root, equity root ranking, legacy `our score - reply score + leave` value, score-sacrifice guard, WESPA/NWL23, and the current 2,000 ms actor clock. Control is production native max-score 6x4. Candidate differs only in selecting the opponent reply through the native full-support T=6 static-equity softmax. Derive reply-sampler seeds from public root state, root index and trial index so the policy's random draws do not consume or alter opponent-rack sampling RNG state. Defaults remain max-score.

## Development screen

Use the first eligible player-0 public view from fresh local seeds 13640101–13640120, bag 20–45 and at least 10 board tiles. Eligibility is public and outcome-blind. Run both arms on the same view and initial RNG state; record exact legal action, actual root estimates, completed trials, native route and wall time. The first seed is an activation smoke. Stop if the candidate is illegal, fails native-mode verification, does not complete all 24 trials, or either arm exceeds 2,050 ms.

Advance to an independent terminal-action screen only if all 20 roots complete and at least 4/20 choices change. The screen cannot establish value or strength. For every changed root, generate fresh public-consistent physical worlds after the action cohort is frozen and replay fixed root actions under the pinned Macondo Zig v1.0.8 continuation. Use paired match points as primary, spread secondary, and retain every incomplete world as unresolved. No official match seeds, default changes, or external panel before that evidence.

## Provenance

Runner: `mitsake/scripts/m1364_native_depth1_reply_policy_screen.py`. Output: `M1364_native_depth1_reply_policy_screen.json`. Local development seeds only; no seed registry reservations.
