#!/usr/bin/env python3
"""Estimate L1i set occupancy from function addresses in an ELF binary.

This is intentionally simple: it assumes each benchmark function's hot region
starts at the function entry and is `hot_bytes` long. It is a sanity check for
the synthetic layout benchmark, not a general BOLT model.
"""

from __future__ import annotations

import argparse
import re
import subprocess
from collections import Counter


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("binary")
    ap.add_argument("--hot-bytes", type=int, default=1280)
    ap.add_argument("--line", type=int, default=64)
    ap.add_argument("--sets", type=int, default=64)
    args = ap.parse_args()

    nm = subprocess.check_output(["nm", "-n", args.binary], text=True)
    funcs = []
    for line in nm.splitlines():
        m = re.match(r"^([0-9a-fA-F]+)\s+\w\s+fn_(\d+)$", line.strip())
        if m:
            funcs.append((int(m.group(2)), int(m.group(1), 16)))
    funcs.sort()

    counts: Counter[int] = Counter()
    for _, addr in funcs:
        first = addr // args.line
        last = (addr + args.hot_bytes - 1) // args.line
        for line_no in range(first, last + 1):
            counts[line_no % args.sets] += 1

    values = [counts.get(s, 0) for s in range(args.sets)]
    print(f"binary={args.binary}")
    print(f"functions={len(funcs)} hot_bytes={args.hot_bytes} line={args.line} sets={args.sets}")
    print(f"occupied_sets={sum(1 for v in values if v)}")
    print(f"max_lines_per_set={max(values)}")
    print(f"avg_lines_per_set={sum(values) / len(values):.2f}")
    print("per_set=" + ",".join(str(v) for v in values))


if __name__ == "__main__":
    main()
