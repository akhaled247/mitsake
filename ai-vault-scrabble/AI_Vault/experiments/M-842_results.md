# M842 result: fixture acquired; exhaustive audit hit the hard cap

**Status:** `RESOURCE_STOP`. The candidate search/information-set hypothesis is unadjudicated.

The frozen source hash audit and fresh-frame preflight passed. Two focused tests passed before freeze. The single worker ran as a direct child under M841's parent watchdog; its hard deadline fired at **120.004 seconds**, and the process was reaped. The parent lifecycle log records the terminal timeout event.

The worker found an eligible position on the first fresh seed, **8421001**, after 34 plies. Its durable stdout records `WORKER_START`, progress at 10/20/30 applied moves, and `FIXTURE_ACQUIRED`. No public fixture payload was written before exact enumeration began, so the position cannot be independently audited from this run. No hidden rack or bag assignment was persisted. The exact physical/grouped diagnostic did not complete or emit any action values before the parent deadline.

The full reserved source frame **8421001-8421010 is retired** by the one-shot rule; do not regenerate the fixture from seed 8421001 or continue the audit on this frame. No M839 source seed was reused. Local NWL23 only; no Macondo, external helper, official/competitive seed, or strength data. This result shows fixture acquisition is fast and supervised termination works; it does not falsify or support the information-set algorithm.

Reproduction metadata: source freeze, seed reservation, preflight, parent result, and `M-842_children/worker/{stdout,stderr,lifecycle}`. Do not invoke the worker again for this frame.
