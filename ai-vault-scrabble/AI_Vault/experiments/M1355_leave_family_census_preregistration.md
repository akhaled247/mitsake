# M1355 preregistration — fixed-width retained-rack family census

## Question

Does the native E4+S8 root pool spend enough of its fixed width on actions that retain the same physical rack multiset to justify testing deterministic family-diverse replacement? This route targets support redundancy, not the capfill allocator's deadline behavior.

## Fresh outcome-blind cohort

Collect one first eligible player-0 public view from each of 20 fresh max-score self-play games, seeds 13550101–13550124, with bag count 20–45 and at least 10 board tiles. Stop if fewer than 20 eligible roots are found. No M1350–M1354 public root, outcome, or hidden tile assignment may be used. For every view, rank the native fixed-width 12-root `equity4_score8` support and compute retained rack families as the sorted physical leave multiset, with blank represented as `?`.

## Census definition

For each support, record actual width, number and frequency distribution of leave families, duplicate roots (`width - distinct families`), and the maximum family share. Protect static-rank one and the highest-score root from replacement. For each other root whose leave family has a second member in support, search the top 32 native static-equity roots for an omitted action with a leave family absent from current support and static equity no more than 2.0 points below the removable root. Stable native rank breaks ties. Record whether any admissible replacement exists and its best concession. This is only a replacement feasibility census; no candidate is substituted during this route.

## Advance rule

The family-diversity mechanism is worth an isolated action screen only if (a) at least 10/20 roots have two or more duplicate-family roots in actual support, and (b) at least 3/20 roots have an admissible omitted distinct-family alternative under the fixed 2.0-point concession. Otherwise close the route without an implementation. No terminal-value or win claim, external panel, default change, or official match seed is allowed at the census stage. Any later action or outcome comparison needs its own prospectively frozen holdout protocol.
