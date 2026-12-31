"""M-1 recall amendment (Critic REVISE): oracle-minus-top1 spread stats + recall@32.

Recomputes, from the stored audit/addendum JSONs only (no engine rerun):
- for the 14 dropped@10 positions: oracle spread minus static top-1 eval
  spread (the selection-relevant comparison; the addendum's earlier
  oracle-minus-max(top10) is max-of-K biased and is retained only as a
  secondary, caveated statistic);
- seed-clustered recall@32 CI from the 600 audit rows.
Appends both into M1_RECALL_ADDENDUM.json under 'amendment'.
"""
from __future__ import annotations

import json
import statistics
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[4]
AUDIT = ROOT / "docs" / "research" / "architecture" / "M1_RECALL_AUDIT.json"
ADD = ROOT / "docs" / "research" / "architecture" / "M1_RECALL_ADDENDUM.json"


def main() -> None:
    audit = json.loads(AUDIT.read_text(encoding="utf-8"))
    add = json.loads(ADD.read_text(encoding="utf-8"))
    rows = audit["rows"]
    by_seed = {}
    for r in rows:
        by_seed.setdefault(int(r["seed"]), []).append(r)
    seeds = sorted(by_seed)
    rng = np.random.default_rng(1874500001)
    K = 32
    hits = {s: sum(1 for r in by_seed[s] if r["oracle_rank"] is not None and r["oracle_rank"] <= K) for s in seeds}
    tots = {s: len(by_seed[s]) for s in seeds}
    draws = []
    idxs = rng.integers(0, len(seeds), size=(2000, len(seeds)))
    for draw in idxs:
        h = sum(hits[seeds[j]] for j in draw)
        t = sum(tots[seeds[j]] for j in draw)
        draws.append(h / t if t else 0.0)
    lo, hi = np.percentile(draws, [2.5, 97.5])
    recall32 = {"point": float(sum(hits.values()) / sum(tots.values())),
                "cluster95": [float(lo), float(hi)]}

    diffs = []
    for r in add["rows"]:
        if r.get("invalid") or r.get("oracle_spread") is None:
            continue
        top1 = r["top10_spreads"][0]
        diffs.append(float(r["oracle_spread"] - top1))
    diffs_sorted = sorted(diffs)
    amendment = {
        "note": "Critic REVISE amendment: oracle-minus-static-top1 is the selection-relevant spread comparison; oracle-minus-max(topK) in the original addendum is max-of-K biased (post-hoc max over the same eval worlds) and must not be read as drop-rescue value.",
        "recall@32_cluster": recall32,
        "oracle_minus_top1_on_dropped10": {
            "n_scored": len(diffs),
            "mean": float(statistics.fmean(diffs)) if diffs else None,
            "median": float(statistics.median(diffs)) if diffs else None,
            "positive": sum(1 for d in diffs if d > 0),
            "values": diffs,
            "expected_gain_per_position_overall": (
                float(sum(d for d in diffs if d > 0) / len(rows)) if diffs else None
            ),
            "note": "expected gain rescues only positive diffs at the dropped@10 rate (14/600 positions); 2 dropped positions had exchange/pass oracles with no play spread",
        },
    }
    add["amendment"] = amendment
    ADD.write_text(json.dumps(add, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(amendment, indent=2))


if __name__ == "__main__":
    main()
