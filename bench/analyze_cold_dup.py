#!/usr/bin/env python3
"""Estimate duplicate cold-fragment rate in a BOLT output binary.

Counts:
  - exact byte-identical cold fragments (symbol ranges in .text.cold)
  - instruction-normalized identical cold fragments
  - duplicate 64-byte chunks (rough upper bound for block-level reuse)

This is a feasibility metric, not a correctness proof for a dedup pass.
"""

from __future__ import annotations

import argparse
import bisect
import hashlib
import re
import subprocess
from collections import defaultdict
from pathlib import Path


def parse_section(binary: str, name: str) -> tuple[int, int, int]:
    out = subprocess.check_output(["readelf", "-SW", binary], text=True)
    pat = re.compile(
        r"\[\s*\d+\]\s+(\S+)\s+\S+\s+([0-9a-fA-F]+)\s+([0-9a-fA-F]+)\s+([0-9a-fA-F]+)"
    )
    for line in out.splitlines():
        m = pat.search(line)
        if m and m.group(1) == name:
            return int(m.group(2), 16), int(m.group(3), 16), int(m.group(4), 16)
    raise SystemExit(f"section not found: {name}")


def parse_cold_symbols(binary: str, sec_addr: int, sec_size: int):
    out = subprocess.check_output(["nm", "-n", "-S", binary], text=True)
    syms = []
    for line in out.splitlines():
        m = re.match(
            r"^([0-9a-fA-F]+)\s+([0-9a-fA-F]+)\s+\w\s+(\S*cold\S*)$", line.strip()
        )
        if not m:
            continue
        addr, size, name = int(m.group(1), 16), int(m.group(2), 16), m.group(3)
        if size == 0 or not (sec_addr <= addr < sec_addr + sec_size):
            continue
        syms.append((addr, size, name))
    syms.sort()
    return syms


def disassemble(binary: str, section: str) -> dict[int, str]:
    out = subprocess.check_output(
        ["objdump", "-d", "--no-show-raw-insn", f"--section={section}", binary],
        text=True,
    )
    insns: dict[int, str] = {}
    for line in out.splitlines():
        m = re.match(r"^\s*([0-9a-fA-F]+):\s+(.+?)\s*$", line)
        if not m:
            continue
        addr = int(m.group(1), 16)
        text = m.group(2).split("#", 1)[0].strip()
        if not text:
            continue
        insns[addr] = text
    return insns


def norm_insn(text: str) -> str:
    text = re.sub(r"<[^>]*>", "SYM", text)
    text = re.sub(r"0x[0-9a-fA-F]+", "HEX", text)
    text = re.sub(r"(?<![%\w])-?\d+(?![%\w])", "NUM", text)
    return text


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("binary")
    ap.add_argument("--top", type=int, default=10)
    args = ap.parse_args()

    sec_addr, sec_off, sec_size = parse_section(args.binary, ".text.cold")
    syms = parse_cold_symbols(args.binary, sec_addr, sec_size)
    data = Path(args.binary).read_bytes()

    insns = disassemble(args.binary, ".text.cold")
    starts = [a for a, _, _ in syms]
    insn_addrs = sorted(insns)

    exact: dict[str, list[tuple[int, int, str]]] = defaultdict(list)
    normalized: dict[str, list[tuple[int, int, str]]] = defaultdict(list)
    mnemonic: dict[str, list[tuple[int, int, str]]] = defaultdict(list)

    for addr, size, name in syms:
        raw = data[sec_off + (addr - sec_addr) : sec_off + (addr - sec_addr) + size]
        exact[hashlib.sha1(raw).hexdigest()].append((addr, size, name))

        end = addr + size
        lo = bisect.bisect_left(insn_addrs, addr)
        hi = bisect.bisect_left(insn_addrs, end)
        seq = [insns[a] for a in insn_addrs[lo:hi]]
        normalized[hashlib.sha1("\n".join(norm_insn(x) for x in seq).encode()).hexdigest()].append(
            (addr, size, name)
        )
        mnemonic[hashlib.sha1("\n".join(x.split()[0] for x in seq).encode()).hexdigest()].append(
            (addr, size, name)
        )

    def report(label: str, groups: dict[str, list[tuple[int, int, str]]]) -> None:
        total = sum(size for _, size, _ in syms)
        dup_groups = [g for g in groups.values() if len(g) > 1]
        dup_bytes = sum(g[0][1] * (len(g) - 1) for g in dup_groups)
        print(f"== {label} ==")
        print(f"groups={len(groups)} duplicate_groups={len(dup_groups)}")
        print(f"duplicate_bytes={dup_bytes} total_cold_bytes={total} ratio={100.0*dup_bytes/max(total,1):.2f}%")
        for g in sorted(dup_groups, key=lambda x: x[0][1] * (len(x) - 1), reverse=True)[: args.top]:
            print(f"  size={g[0][1]} count={len(g)} names={[x[2] for x in g[:4]]}")
        print()

    print(f"binary={args.binary}")
    print(f".text.cold addr=0x{sec_addr:x} size={sec_size} cold_symbols={len(syms)}")
    report("exact bytes", exact)
    report("normalized instructions", normalized)
    report("mnemonic-only", mnemonic)

    # Rough chunk-level upper bound: count repeated aligned chunks, ignoring
    # all-zero padding chunks.
    for chunk_size in (16, 64):
        groups: dict[str, int] = defaultdict(int)
        total = 0
        for off in range(0, sec_size, chunk_size):
            chunk = data[sec_off + off : sec_off + min(off + chunk_size, sec_size)]
            if len(chunk) < chunk_size or not any(chunk):
                continue
            total += len(chunk)
            groups[hashlib.sha1(chunk).hexdigest()] += 1
        dup_bytes = sum((n - 1) * chunk_size for n in groups.values() if n > 1)
        print(f"== {chunk_size}B chunks ==")
        print(f"unique={len(groups)} total_bytes={total} duplicate_bytes={dup_bytes} ratio={100.0*dup_bytes/max(total,1):.2f}%")
        print()


if __name__ == "__main__":
    main()
