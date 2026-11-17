#!/usr/bin/env python3
"""Search for bad/good function orders for the BOLT-level L1i experiment.

Given a BOLT-packed binary, use its function sizes to estimate the L1i set
occupancy for a candidate function order. Then emit order files for
`llvm-bolt -reorder-functions=user -function-order=...`.
"""

from __future__ import annotations

import argparse
import math
import random
import re
import subprocess
from pathlib import Path

WAYS = 8
LINE = 64
SETS = 64
HOT_BYTES = 64


def load_sizes(binary: str) -> list[tuple[str, int]]:
    nm = subprocess.check_output(["nm", "-n", "-S", binary], text=True)
    funcs = []
    for line in nm.splitlines():
        m = re.match(r"^([0-9a-fA-F]+)\s+([0-9a-fA-F]+)\s+\w\s+(fn_\d+)$", line.strip())
        if m:
            funcs.append((m.group(3), int(m.group(2), 16)))
    funcs.sort(key=lambda x: int(x[0].split("_")[1]))
    return funcs


def occupancy(order: list[int], sizes: list[int]) -> tuple[int, int]:
    counts = [0] * SETS
    start = 0
    for idx in order:
        first = start // LINE
        last = (start + HOT_BYTES - 1) // LINE
        for line in range(first, last + 1):
            counts[line % SETS] += 1
        start += sizes[idx]
    excess = sum(max(0, c - WAYS) for c in counts)
    return excess, max(counts)


def search(sizes: list[int], mode: str, iterations: int, seed: int) -> list[int]:
    rng = random.Random(seed)
    n = len(sizes)
    order = list(range(n))
    rng.shuffle(order)
    cur_excess, cur_max = occupancy(order, sizes)
    cur_score = cur_excess * 1000 + cur_max

    best = order[:]
    best_score = cur_score
    best_metrics = (cur_excess, cur_max)

    for it in range(iterations):
        i, j = rng.sample(range(n), 2)
        order[i], order[j] = order[j], order[i]
        ex, mx = occupancy(order, sizes)
        score = ex * 1000 + mx
        delta = score - cur_score
        # maximize bad layout, minimize good layout
        better = delta > 0 if mode == "bad" else delta < 0
        temp = max(0.01, 5.0 * (1.0 - it / iterations))
        if better or rng.random() < math.exp(-abs(delta) / temp):
            cur_excess, cur_max, cur_score = ex, mx, score
            if (mode == "bad" and score > best_score) or (
                mode == "good" and score < best_score
            ):
                best, best_score, best_metrics = order[:], score, (ex, mx)
        else:
            order[i], order[j] = order[j], order[i]

    print(f"{mode}: excess={best_metrics[0]} max_lines_per_set={best_metrics[1]}")
    return best


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("binary")
    ap.add_argument("--out", type=Path, default=Path("bench/generated"))
    ap.add_argument("--iterations", type=int, default=200000)
    ap.add_argument("--seed", type=int, default=7)
    args = ap.parse_args()

    funcs = load_sizes(args.binary)
    names = [f[0] for f in funcs]
    sizes = [f[1] for f in funcs]
    print(f"functions={len(funcs)} sizes={sizes[:8]}...")

    args.out.mkdir(parents=True, exist_ok=True)
    for mode in ("bad", "good"):
        order = search(sizes, mode, args.iterations, args.seed)
        path = args.out / f"order_{mode}.txt"
        path.write_text("".join(f"{names[i]}\n" for i in order), encoding="utf-8")
        print(f"wrote {path}")


if __name__ == "__main__":
    main()
