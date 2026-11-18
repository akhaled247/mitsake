# M675 preregistration amendment 02: exact support bound and cohort scope

**Date:** 2026-11-16, before the implementation freeze and before any registered seeds are used. This is a prospective arithmetic clarification only; no cohort outcomes or solver values have been read.

For a full seven-tile opponent rack and unseen total `7 + bag_count`, the maximum number of distinct hidden rack/bag multiset splits occurs when every unseen tile is distinct. The bound is `choose(7 + bag_count, 7)`: 8 worlds at bag=1, 36 at bag=2, and **120 at bag=3**. The parent preregistration's preliminary wording mentioned only the observed bag-1/2 probe values; it did not correctly state the bag-3 bound. M675's registered collector includes bag sizes 1-3. With shorter opponent racks, use the exact support count from the frozen enumerator; no support threshold is relaxed.

All other hypotheses, split seeds, eligibility, horizon, exactness gates, resource caps, and disposition rules are unchanged. The exploratory seeds 6750011-6750013 remain retired and are excluded from the registered cohort.
