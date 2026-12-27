"""Local NWL23 retained-leave domain audit. Prints aggregate evidence only.

Run in a fresh process with the engine on PYTHONPATH. The optional lookup
check loads the supplied asset into that process's native extension.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path
import struct

# A blank followed by A..Z. Independent of the engine's distribution object.
LIMITS = (2, 9, 2, 2, 4, 12, 2, 3, 2, 9, 1, 1, 4, 2, 6, 8, 2, 1,
          6, 4, 6, 4, 2, 2, 1, 2, 1)
SYMBOLS = "?ABCDEFGHIJKLMNOPQRSTUVWXYZ"


def legal_counts(n=7):
    """Coefficients of the product of bounded geometric series."""
    counts = [1] + [0] * n
    for cap in LIMITS:
        counts = [sum(counts[max(0, k - cap):k + 1]) for k in range(n + 1)]
    return counts


def keys(nodes):
    # Enumerate the actual serialized sibling order. No engine rank, suffix
    # counts, string conversion, or assumption of alphabetic sibling order.
    def visit(i, prefix):
        seen = set()
        while True:
            if not 0 < i < len(nodes):
                raise ValueError("invalid edge")
            node = nodes[i]
            x = node >> 24
            if x >= len(LIMITS) or x in seen:
                raise ValueError("invalid or duplicate edge label")
            seen.add(x)
            if prefix and x < prefix[-1] or prefix.count(x) >= LIMITS[x]:
                raise ValueError("unordered or impossible multiset")
            if len(prefix) >= 7:
                raise ValueError("overlong or cyclic path")
            path = prefix + (x,)
            if node & (1 << 23):
                yield path
            child = node & ((1 << 22) - 1)
            if child:
                yield from visit(child, path)
            if node & (1 << 22):
                break
            i += 1

    yield from visit(nodes[0] & ((1 << 22) - 1), ())


def audit(path: Path, lookups=False):
    data = path.read_bytes()
    size, = struct.unpack_from("<I", data)
    nodes = struct.unpack_from(f"<{size}I", data, 4)
    total, = struct.unpack_from("<I", data, 4 + 4 * size)
    values = struct.unpack_from(f"<{total}f", data, 8 + 4 * size)
    if len(data) != 4 * (2 + size + total) or not all(map(math.isfinite, values)):
        raise ValueError("invalid payload")
    if lookups:
        import scrabble_native
        from scrabble_engine.klv2_reader import KLV2
        table = KLV2.from_path(path)
        scrabble_native.init_nwl23_klv2(list(nodes), list(values))
    counts = [0] * 8
    zeros = [0] * 8
    for i, key in enumerate(keys(nodes)):
        counts[len(key)] += 1
        zeros[len(key)] += int(values[i] == 0)
        if lookups:
            if table.leave_value_for_machine_letters(list(key)) != values[i]:
                raise AssertionError(f"Python rank/value mismatch at offset {i}")
            if scrabble_native.nwl23_macondo_leave([SYMBOLS[x] for x in key]) != values[i]:
                raise AssertionError(f"native rank/value mismatch at offset {i}")
    legal = legal_counts()
    if sum(counts) != total or counts != [0, *legal[1:7], 0]:
        raise ValueError(f"unexpected domain by rack size {counts}, payload length {total}")
    return dict(sha256=hashlib.sha256(data).hexdigest(), bytes=len(data), nodes=size,
                entries=total, by_length=counts, legal_multisets=legal,
                zero_by_length=zeros, cross_checked_entries=total if lookups else 0)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("table", type=Path)
    parser.add_argument("--lookups", action="store_true")
    args = parser.parse_args()
    print(json.dumps(audit(args.table, args.lookups), indent=2))
