# 答辩/汇报提纲

## 1. 标题

**基于 LLVM BOLT 的 writable data cache-line 对齐优化**

副标题：从代码引用热度到 false-sharing 消除

## 2. 问题

- 多线程程序中，多个 hot writable globals 落在同一 cache line；
- 不同 CPU 更新不同变量，仍会互相 invalidate；
- BOLT `ReorderData` 依赖 memory profile，普通 instrumentation profile 没有 data 信息；
- 即使有 data hotness，也没有 cache-line 对齐策略。

## 3. 目标

- 从代码引用推导 data hotness；
- 把 hot writable globals 按 64B 分开；
- 选项默认关闭；
- 不满足条件时保持原布局；
- 用 Docker 复现。

## 4. 设计

- `--reorder-data-code-refs`
- `--reorder-data-cache-line-align`
- `--reorder-data-cache-line-size=64`
- 容量保护：放不下时回退；
- 只改 data layout，不改代码语义。

## 5. 实现

- `assignCodeRefData()`：扫描热函数指令中的 data symbol；
- `setSectionOrder()`：writable section 的 hot symbol 按 64B 对齐；
- 新增 lit 测试；
- patch 可应用到 BOLT commit `5bd538...`。

## 6. 实验

### 2 线程

| 版本 | 中位数 |
|---|---:|
| reorder | 0.0900s |
| align | 0.0863s |

约 4.0%，CI 2.93–5.17。

### 4 线程

约 6.44%。

### 8 线程

约 20.07%–23.33%。

### Docker

- direct：4.55%；
- clean-room：4.22%；
- GitHub remote clean-room：4.05%；
- 最新回归：3.21%。

## 7. 机制解释

- `reorder` 单独无收益：只是把 hot data 移出原 section；
- `align` 才把 hot globals 分到不同 cache line；
- 没有 `code-refs` 时对齐不生效；
- 线程/争用越多，收益越大。

## 8. 局限性

- `.bss` 不支持；
- 依赖 section slack；
- SQLite 因 PIC jump table 无法启用 data reorder；
- 未验证真实服务；
- 无 PMU，不能报告硬 cache miss；
- 微基准结果不能直接外推到生产。

## 9. Demo

```bash
docker run --rm bolt-data-align:latest
```

展示：

- `a=0x801000, b=0x801010`（reorder）；
- `a=0x801000, b=0x801040`（align）；
- 20 次 A/B 和 median。

## 10. 结论

- 新优化点：code-refs hotness + cache-line 对齐；
- 2/4/8 线程均有正收益；
- Docker 可复现；
- 2% 目标已达到。

## 11. Q&A 准备

- 为什么不用 memory profile？
- 为什么 64B，不是 128B？
- 为什么 `.bss` 不支持？
- 为什么 SQLite 不生效？
- 如何保证无回退？
- 与 BOLT 原有 `ReorderData` 的区别？
