# M1306 protocol amendment 01 — static rank identity comparator

The first Stage A attempt used one fresh development game from seeds 13060001–13060032, then stopped before any artifact or outcome was written because the audit compared the treatment root against `native_topk_static_equity`. That helper has distinct stable tie ordering from SearchAgent's `rank_search_candidates`; the static-ablation implementation itself returns SearchAgent's `ranked[0]` before rollout. The comparison was therefore overstrict and could falsely reject a correct tie case. No game outcome or opponent information was opened.

Stage A now compares the treatment against the exact shared native `rank_search_candidates` function with the production `equity` pool. All Stage A criteria and the static treatment are unchanged. Fresh seeds move to 13060033–13060064; the prior range is retired from M1306 preflight use.
