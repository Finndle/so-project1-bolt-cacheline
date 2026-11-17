#!/usr/bin/env python3
"""Refine B prototype: preserve only hot loops with at most two cold blocks."""
from pathlib import Path

SRC = Path("/root/llvm-project/bolt/lib/Passes/SplitFunctions.cpp")
text = SRC.read_text(encoding="utf-8")

old = """        BinaryBasicBlock *Header = Loop->getHeader();
        if (Header && Header->getExecutionCount() > 0)
          for (BinaryBasicBlock *LoopBB : Loop->blocks())
            LoopBB->setFragmentNum(FragmentNum::main());
"""
new = """        BinaryBasicBlock *Header = Loop->getHeader();
        if (Header && Header->getExecutionCount() > 0) {
          unsigned ColdBlocks = 0;
          for (BinaryBasicBlock *LoopBB : Loop->blocks())
            if (LoopBB->getExecutionCount() == 0)
              ++ColdBlocks;
          if (ColdBlocks <= 2)
            for (BinaryBasicBlock *LoopBB : Loop->blocks())
              LoopBB->setFragmentNum(FragmentNum::main());
        }
"""
assert text.count(old) == 1
text = text.replace(old, new)
SRC.write_text(text, encoding="utf-8", newline="\n")
print("refined", SRC)
