#!/usr/bin/env python3
"""Generate BOLT --pad-funcs-before specs to align hot functions to 4KB.

Input is a BOLT-packed binary; the output is a comma-separated spec such as
`fn_0:3436,fn_1:3436,...` that can be passed to llvm-bolt.

This is for the BOLT-level L1i set-conflict experiment, not a general tool.
"""

from __future__ import annotations

import argparse
import re
import subprocess


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("binary")
    ap.add_argument("--align", type=int, default=4096)
    ap.add_argument("--after", action="store_true",
                    help="emit pad-funcs (after) instead of pad-funcs-before")
    args = ap.parse_args()

    nm = subprocess.check_output(["nm", "-n", "-S", args.binary], text=True)
    funcs = []
    for line in nm.splitlines():
        m = re.match(r"^([0-9a-fA-F]+)\s+([0-9a-fA-F]+)\s+\w\s+fn_(\d+)$", line.strip())
        if m:
            funcs.append((int(m.group(3)), int(m.group(1), 16), int(m.group(2), 16)))
    funcs.sort()

    current = funcs[0][1] if funcs else 0
    specs = []
    for idx, addr, size in funcs:
        if addr != current:
            # The binary layout does not match the expected packed order.
            current = addr
        if args.after:
            current += size
            pad = (-current) % args.align
            if pad:
                specs.append(f"fn_{idx}:{pad}")
                current += pad
        else:
            pad = (-current) % args.align
            if pad:
                specs.append(f"fn_{idx}:{pad}")
                current += pad
            current += size

    print(",".join(specs))


if __name__ == "__main__":
    main()
