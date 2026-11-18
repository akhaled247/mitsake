# PM goal: review completed research on notification

Owner authorized: 2026-11-15. Mode: notification-driven; no periodic polling.

PM thread: `01a1925d-85ee-72f2-9c56-ef3272d1d06a` (Assess model improvement).
Developer thread: `01a1b3df-0aa3-75a3-b828-ccaf01819763` (Advance Mitsake engine strength).

## Standing objective

Assess newly completed Mitsake experiments and material deliverables, verify their evidence, report their significance to the project owner, and give the developer one concise, evidence-based recommendation for the next step. Preserve the scientific record, frozen protocols, resource limits, diversity policy, and promotion criteria.

## Idle behavior and wake-up

- The developer sends a completion notification after a material deliverable has a result/disposition and durable evidence, or when a material blocker needs PM attention. This is a cooperative handoff, not an operating-system watcher.
- No timer, busy wait, sleep/poll loop, repeated thread reads, or recurring status messages. Ordinary progress logs, raw file edits, report acknowledgments, and responses to PM guidance do not trigger another review.
- An automatic goal continuation without a new completion event or owner request must make no tool calls and yield immediately. Do not inspect files merely to determine whether something changed. The documented Codex continuation policy suppresses another automatic continuation after a turn without tool calls.
- An active goal is not a zero-usage subscription. Completion messaging and each review use model resources, and delivery depends on the running developer thread and available thread messaging. No guarantee of background operation when the app/runtime is unavailable.

## Developer completion packet

At the next normal task boundary, notify the PM using the available thread-message tool. Include: experiment/deliverable ID; final disposition; result/report and preregistration paths; headline estimate/uncertainty or validity failure; resource deviations; proposed next step. One message per disposition. Combine tightly related artifacts and avoid intermediate file/version notifications. Continue existing authorized work; no approval wait is introduced. If messaging is unavailable, preserve the packet in the developer's checkpoint for the owner's next requested review.

## Review transaction

1. Check the notified ID and revision against this thread's reviewed ledger. Duplicate or acknowledgment-only packets need no tool calls or reply.
2. Read only the linked report and registration, plus the minimum raw evidence needed to assess its claim. Expand investigation only for material inconsistencies; do not reload the full history, run benchmarks, or retrain models as part of routine PM review.
3. Check validity, uncertainty, actual resources, failure/amendment handling, family diversity, and whether the result establishes collection, feasibility, prediction, decision quality, match strength, rung clearance, or adoption.
4. Record a short review in `reports/` and update the reviewed ledger. Send at most one concise guidance message to the existing developer thread. Do not demand an acknowledgment or make the response itself a new trigger.
5. Give the owner a concise delta report following PM-REPORTING-STANDARD.md; link the detailed review when warranted. Then return to idle without further tools.

Routine reviews should fit one short evidence-reading pass and a concise decision. Deeper audits require a concrete discrepancy, important validity concern, or owner request. Do not invent a token budget; the owner has not selected a numeric cap.

## Reviewed baseline

- M595/M596: historical benchmark/comparative findings already assessed; no new review absent changed evidence.
- M659: final feasibility report v9 already assessed in PM-STATUS-2026-11-15-01.md; no new review for earlier v3-v7 artifacts.
- M660: preregistration and validation collection already assessed through approximately 17:55 CST on 2026-11-15. Training, sealed evaluation, a final disposition, or a material blocker would constitute a new event.

## Sources

[Codex Goals documentation](https://developers.openai.com/cookbook/examples/codex/using_goals_in_codex), accessed 2026-11-15, describes idle-thread continuation and suppression of subsequent automatic continuation after a no-tool turn. Available local tools provide thread reading and follow-up messaging; no general experiment-completion subscription tool is exposed in this session.
