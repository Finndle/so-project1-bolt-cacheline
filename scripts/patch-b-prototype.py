#!/usr/bin/env python3
"""Patch the local LLVM checkout with a minimal B prototype.

Adds:
  - a `-split-preserve-hot-loops` option
  - logic in SplitProfile2 that keeps all blocks of a hot loop in the hot fragment.

This is a feasibility prototype, not a final patch.
"""

from pathlib import Path

SRC = Path("/root/llvm-project/bolt/lib/Passes/SplitFunctions.cpp")
text = SRC.read_text(encoding="utf-8")

# 1. Include BinaryLoop.h.
old_inc = '#include "bolt/Core/BinaryBasicBlock.h"\n'
new_inc = old_inc + '#include "bolt/Core/BinaryLoop.h"\n'
assert text.count(old_inc) == 1
text = text.replace(old_inc, new_inc)

# 2. Add the option after JumpPower.
old_opt = """static cl::opt<double>
    JumpPower("jump-power",
              cl::desc("Jump score power (when --split-strategy=cdsplit)"),
              cl::init(0.15), cl::ReallyHidden, cl::cat(BoltOptCategory));
"""
new_opt = old_opt + """
static cl::opt<bool> SplitPreserveHotLoops(
    "split-preserve-hot-loops",
    cl::desc("keep all blocks of a hot loop in the hot fragment"),
    cl::init(false), cl::cat(BoltOptCategory));
"""
assert text.count(old_opt) == 1
text = text.replace(old_opt, new_opt)

# 3. Replace SplitProfile2::fragment.
old_frag = """  void fragment(const BlockIt Start, const BlockIt End) override {
    for (BinaryBasicBlock *const BB : llvm::make_range(Start, End)) {
      if (BB->getExecutionCount() == 0)
        BB->setFragmentNum(FragmentNum::cold());
    }
  }
"""
new_frag = """  void fragment(const BlockIt Start, const BlockIt End) override {
    for (BinaryBasicBlock *const BB : llvm::make_range(Start, End)) {
      if (BB->getExecutionCount() == 0)
        BB->setFragmentNum(FragmentNum::cold());
    }

    if (!opts::SplitPreserveHotLoops)
      return;

    BinaryFunction &BF = *Start->getFunction();
    if (!BF.hasLoopInfo())
      BF.calculateLoopInfo();
    const BinaryLoopInfo &BLI = BF.getLoopInfo();
    for (BinaryBasicBlock *const BB : llvm::make_range(Start, End)) {
      BinaryLoop *Loop = BLI[BB];
      while (Loop) {
        BinaryBasicBlock *Header = Loop->getHeader();
        if (Header && Header->getExecutionCount() > 0)
          for (BinaryBasicBlock *LoopBB : Loop->blocks())
            LoopBB->setFragmentNum(FragmentNum::main());
        Loop = Loop->getParentLoop();
      }
    }
  }
"""
assert text.count(old_frag) == 1
text = text.replace(old_frag, new_frag)

SRC.write_text(text, encoding="utf-8", newline="\n")
print("patched", SRC)
