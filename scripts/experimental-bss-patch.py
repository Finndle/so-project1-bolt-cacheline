#!/usr/bin/env python3
"""Experimental .bss support for ReorderData (not part of frozen patch)."""
from pathlib import Path

p = Path("/root/llvm-project/bolt/lib/Passes/ReorderData.cpp")
t = p.read_text(encoding="utf-8")
old = "bool isSupported(const BinarySection &BS) { return BS.isData() && !BS.isTLS(); }"
new = "bool isSupported(const BinarySection &BS) {\n  return (BS.isData() || BS.isBSS()) && !BS.isTLS();\n}"
assert t.count(old) == 1
p.write_text(t.replace(old, new), encoding="utf-8", newline="\n")

p = Path("/root/llvm-project/bolt/lib/Core/BinarySection.cpp")
t = p.read_text(encoding="utf-8")
old = """  for (BinaryData *BD : Order) {
    assert((BD->isMoved() || !Inplace) && !BD->isJumpTable());
    assert(BD->isAtomic() && BD->isMoveable());
    const uint64_t SrcOffset = BD->getAddress() - getAddress();
    assert(SrcOffset < Contents.size());
    assert(SrcOffset == BD->getOffset());
    while (OS.tell() < BD->getOutputOffset())
      OS.write((unsigned char)0);
    LLVM_DEBUG(dbgs() << \"BOLT-DEBUG: \" << BD->getName() << \" @ \" << OS.tell()
                      << \"\\n\");
    OS.write(&Src[SrcOffset], BD->getOutputSize());
  }"""
new = """  for (BinaryData *BD : Order) {
    assert((BD->isMoved() || !Inplace) && !BD->isJumpTable());
    assert(BD->isAtomic() && BD->isMoveable());
    while (OS.tell() < BD->getOutputOffset())
      OS.write((unsigned char)0);
    LLVM_DEBUG(dbgs() << \"BOLT-DEBUG: \" << BD->getName() << \" @ \" << OS.tell()
                      << \"\\n\");
    if (isBSS()) {
      // NOBITS has no input bytes: materialize zero-filled output.
      OS.write_zeros(BD->getOutputSize());
    } else {
      const uint64_t SrcOffset = BD->getAddress() - getAddress();
      assert(SrcOffset < Contents.size());
      assert(SrcOffset == BD->getOffset());
      OS.write(&Src[SrcOffset], BD->getOutputSize());
    }
  }"""
assert t.count(old) == 1, t.count(old)
p.write_text(t.replace(old, new), encoding="utf-8", newline="\n")
print("experimental BSS patch applied")
