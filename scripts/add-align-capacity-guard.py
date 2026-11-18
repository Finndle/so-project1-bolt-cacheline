#!/usr/bin/env python3
"""Guard cache-line alignment so it never grows the output section."""
from pathlib import Path

p = Path("/root/llvm-project/bolt/lib/Passes/ReorderData.cpp")
t = p.read_text(encoding="utf-8")
old = """    if (opts::ReorderDataCacheLineAlign && OutputSection.isWritable())
      Alignment = std::max<uint16_t>(
          Alignment, static_cast<uint16_t>(opts::ReorderDataCacheLineSize));
    Offset = alignTo(Offset, Alignment);
"""
new = """    if (opts::ReorderDataCacheLineAlign && OutputSection.isWritable())
      Alignment = std::max<uint16_t>(
          Alignment, static_cast<uint16_t>(opts::ReorderDataCacheLineSize));

    uint64_t AlignedOffset = alignTo(Offset, Alignment);
    if (Alignment > std::max(BD->getAlignment(), MinAlignment) &&
        AlignedOffset + BD->getSize() > OutputSection.getSize()) {
      // Not enough room in the section: fall back to the original alignment.
      Alignment = std::max(BD->getAlignment(), MinAlignment);
      AlignedOffset = alignTo(Offset, Alignment);
    }
    Offset = AlignedOffset;
"""
assert t.count(old) == 1
p.write_text(t.replace(old, new), encoding="utf-8", newline="\n")
print("capacity guard added")
