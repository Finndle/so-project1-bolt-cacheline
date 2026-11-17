#!/usr/bin/env python3
"""Prototype: derive data hotness from code references + BOLT profile."""
from pathlib import Path

HDR = Path("/root/llvm-project/bolt/include/bolt/Passes/ReorderData.h")
SRC = Path("/root/llvm-project/bolt/lib/Passes/ReorderData.cpp")

h = HDR.read_text(encoding="utf-8")
old_decl = "  void assignMemData(BinaryContext &BC);\n"
new_decl = old_decl + "\n  void assignCodeRefData(BinaryContext &BC);\n"
assert h.count(old_decl) == 1
HDR.write_text(h.replace(old_decl, new_decl), encoding="utf-8", newline="\n")

s = SRC.read_text(encoding="utf-8")
old_opt = """static cl::opt<unsigned> ReorderDataCacheLineSize(
    "reorder-data-cache-line-size",
    cl::desc("cache-line size for -reorder-data-cache-line-align"),
    cl::init(64), cl::cat(BoltOptCategory));
"""
new_opt = old_opt + """
static cl::opt<bool> ReorderDataCodeRefs(
    "reorder-data-code-refs",
    cl::desc("derive data hotness from code references in profiled functions"),
    cl::init(false), cl::cat(BoltOptCategory));
"""
assert s.count(old_opt) == 1
s = s.replace(old_opt, new_opt)

anchor = "void ReorderData::assignMemData(BinaryContext &BC) {\n"
func = """void ReorderData::assignCodeRefData(BinaryContext &BC) {
  for (auto &BFI : BC.getBinaryFunctions()) {
    const BinaryFunction &BF = BFI.second;
    if (!BF.hasValidProfile())
      continue;
    for (const BinaryBasicBlock &BB : BF) {
      const uint64_t Count = BB.getKnownExecutionCount();
      if (!Count)
        continue;
      for (const MCInst &Inst : BB) {
        for (const MCOperand &Op : Inst) {
          if (!Op.isExpr())
            continue;
          const MCSymbol *Sym = BC.MIB->getTargetSymbol(Op.getExpr());
          if (!Sym)
            continue;
          BinaryData *BD = BC.getBinaryDataByName(Sym->getName());
          if (!BD || BD->isJumpTable())
            continue;
          BinaryDataCounts[BD->getAtomicRoot()] += Count;
        }
      }
    }
  }
}

"""
assert s.count(anchor) == 1
s = s.replace(anchor, func + anchor)

old_run = "  assignMemData(BC);\n"
new_run = """  assignMemData(BC);
  if (opts::ReorderDataCodeRefs)
    assignCodeRefData(BC);
"""
assert s.count(old_run) == 1
s = s.replace(old_run, new_run)

SRC.write_text(s, encoding="utf-8", newline="\n")
print("patched code-ref data")
