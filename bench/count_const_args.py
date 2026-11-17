#!/usr/bin/env python3
"""Count direct call sites preceded by a small constant argument load."""
import re
import subprocess
import sys
from collections import Counter

binary = sys.argv[1] if len(sys.argv) > 1 else "/root/ccar/workloads/sqlite_clang_bolt"
out = subprocess.check_output(
    ["objdump", "-d", "--no-show-raw-insn", binary], text=True, stderr=subprocess.DEVNULL
)
lines = out.splitlines()
regs = {"%edi": "arg1", "%rdi": "arg1", "%esi": "arg2", "%rsi": "arg2",
        "%edx": "arg3", "%rdx": "arg3", "%ecx": "arg4", "%rcx": "arg4"}
counts = Counter()
samples = []
for i, line in enumerate(lines):
    if not re.search(r"\bcall\b", line):
        continue
    if "*" in line:  # indirect call
        continue
    target = line.split("<", 1)[-1].rstrip(">") if "<" in line else line
    for prev in lines[max(0, i - 8) : i]:
        m = re.search(r"mov\s+\$0x([0-9a-f]+),(%(?:e?di|e?si|e?dx|e?cx))", prev)
        if not m:
            m = re.search(r"mov\s+\$([0-9]+),(%(?:e?di|e?si|e?dx|e?cx))", prev)
        if m:
            imm = int(m.group(1), 16) if m.group(1).startswith(("0x",)) or re.match(r"^[0-9a-f]+$", m.group(1)) else int(m.group(1))
            counts[(regs.get(m.group(2), m.group(2)))] += 1
            if len(samples) < 10:
                samples.append((target.strip(), prev.strip(), line.strip()))
            break

print("constant-arg call sites:", sum(counts.values()))
print("by arg:", counts.most_common())
for s in samples:
    print(s)
