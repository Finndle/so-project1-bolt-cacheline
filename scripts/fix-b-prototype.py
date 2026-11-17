#!/usr/bin/env python3
"""Fix the two compile errors in the B prototype."""
from pathlib import Path

SRC = Path("/root/llvm-project/bolt/lib/Passes/SplitFunctions.cpp")
text = SRC.read_text(encoding="utf-8")
text = text.replace("BinaryFunction &BF = *Start->getFunction();",
                    "BinaryFunction &BF = *(*Start)->getFunction();")
text = text.replace("BinaryLoop *Loop = BLI[BB];",
                    "const BinaryLoop *Loop = BLI[BB];")
SRC.write_text(text, encoding="utf-8", newline="\n")
print("fixed", SRC)
