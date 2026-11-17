# 07 · D 方案可行性：cold fragment 去重率分析

- 日期：2026-11-17
- 目标：判断 BOLT 输出中的 cold fragment 是否有足够重复，值得做去重 pass。
- 结论：**重复率极低，D 不成立。**

## 1. 方法

脚本：

```text
bench/analyze_cold_dup.py
```

对 BOLT 输出：

1. 解析 `.text.cold` 的地址/偏移/大小；
2. 解析所有名字含 `cold` 的符号及其大小；
3. 统计：
   - **exact bytes**：cold fragment 原始字节完全相同；
   - **normalized instructions**：指令序列归一化后相同；
   - **mnemonic-only**：只看指令助记符；
   - **16B / 64B chunk**：对齐 chunk 的重复率（粗略上界）。

> 注意：chunk 重复不等于可安全去重；它只是判断“有没有值得进一步做 block-level 分析”的上界。

## 2. 结果

### SQLite(clang) BOLT 输出

```text
.text.cold size = 316495
cold symbols = 435
cold bytes = 312801
```

| 指标 | 重复字节 | 重复率 |
|---|---:|---:|
| exact bytes | 0 | 0.00% |
| normalized instructions | 19 | 0.01% |
| mnemonic-only | 385 | 0.12% |
| 16B chunks | 4384 | 1.39% |
| 64B chunks | 0 | 0.00% |

### SQLite(gcc) BOLT 输出

```text
.text.cold size = 353213
cold symbols = 459
cold bytes = 350035
```

| 指标 | 重复字节 | 重复率 |
|---|---:|---:|
| exact bytes | 0 | 0.00% |
| normalized instructions | 30 | 0.01% |
| mnemonic-only | 228 | 0.07% |
| 16B chunks | 2112 | 0.60% |
| 64B chunks | 0 | 0.00% |

## 3. 解释

- 整个 cold fragment 完全重复的为 **0**；
- 归一化后也只有 0.01%；
- 16B chunk 有 0.6–1.4% 重复，但 chunk 对齐不是语义边界，不能直接去重；
- 64B chunk 重复为 0；
- 因此“跨函数合并 cold fragment/block”最多只能省 <1.5% 的 cold 字节，而 cold 字节只占整个 binary 的一小部分，最终 binary size 收益远低于 1%。

## 4. 结论

D 不成立：

- cold fragment 几乎不重复；
- 做 cross-function cold block 去重，收益不足以支撑一个课程项目；
- 实现复杂度（CFG/relocation/CFI/EH）远高于收益；
- **不写 D 的 pass**。

## 5. 当前局面

四个方向都已做可行性实验：

| 方向 | 结果 |
|---|---|
| A：L1i set conflict | BOLT-level 无可测收益 |
| B：热循环保持拆分 | 不稳健，精化后回退 |
| C：间接目标对齐 | 函数入口变慢，switch 仅 ~1.4% |
| D：cold fragment 去重 | 重复率 <1.5%，收益不足 |

这说明问题不在“实现不够快”，而在**选题假设本身**：在当前 BOLT + 该 CPU/负载上，简单的布局/去重微调很难做出可测收益。

## 6. 建议

现在不应该继续随机猜题目。建议：

1. **带着这四组负结果找导师/师兄**，让导师指定一个更合适的题目；
2. 如果必须自己选，优先找**不依赖 PMU、指标确定**的方向；
3. 不要再做“只改布局/对齐”的题目，除非有明确的 front-end bound 负载和 PMU 支持；
4. 如果导师没有题目，考虑把项目改成**BOLT 工具链/分析**方向，而不是纯运行时优化。

## 7. 证据

- `results/raw/indirect-align-2026-11-17.csv`
- `results/raw/switch-align-2026-11-17.csv`
- `bench/analyze_cold_dup.py`
- 本文档中的两张表
