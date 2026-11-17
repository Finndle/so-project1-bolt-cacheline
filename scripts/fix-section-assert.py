#!/usr/bin/env python3
from pathlib import Path

p = Path("/root/llvm-project/bolt/include/bolt/Core/BinarySection.h")
t = p.read_text(encoding="utf-8")
old = 'assert(Offset < getSize() && "offset not within section bounds");'
new = 'assert(Offset < getOutputSize() && "offset not within section bounds");'
assert t.count(old) == 1, t.count(old)
p.write_text(t.replace(old, new), encoding="utf-8", newline="\n")
print("assert patched")
