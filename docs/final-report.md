# 最终报告：BOLT Writable Data Cache-line 对齐

## 摘要

本项目在 LLVM BOLT 的 `ReorderData` 上实现了一个新的数据布局优化：从热函数的代码引用推导 writable data 的 hotness，并把 hot writable globals 按 64B cache line 对齐，以减少多线程程序中的 false sharing。

在 2 线程微基准上，BOLT-level 中位数提升 2.75%–4.0%；4 线程/4 globals 提升 6.44%；8 线程/8 globals 提升 20.07%–23.33%。Docker clean-room 复现 3.21%–4.22%。优化选项默认关闭，容量不足时回退原布局。

## 1. 背景

BOLT 是 LLVM 的后链接优化器，使用 profile 对代码布局、函数拆分、数据布局等进行优化。`ReorderData` 可以按 data access 热度重排 section，但主线实现存在两个限制：

1. data hotness 依赖 memory profile，普通 instrumentation profile 没有 data 信息；
2. 没有 cache-line 对齐策略。

多线程程序中，两个逻辑上独立的 hot writable globals 如果位于同一 cache line，会被不同 CPU 的写操作反复 invalidate，即 false sharing。

## 2. 问题定义

给定一个带 BOLT instrumentation profile 的二进制：

- 找出热函数中引用的 writable data；
- 估计每个 data 的 hotness；
- 把 hot writable globals 放到不同的 64B cache line；
- 不改变程序语义；
- 不满足条件时不造成回退。

## 3. 设计

### 3.1 代码引用热度

`assignCodeRefData()`：

- 遍历有 profile 的函数；
- 对每个基本块，取其执行次数；
- 扫描指令中的 data symbol 操作数；
- 按执行次数累加到 `BinaryDataCounts`。

### 3.2 Cache-line 对齐

新增选项：

```text
--reorder-data-code-refs
--reorder-data-cache-line-align
--reorder-data-cache-line-size=64
```

在 `setSectionOrder()` 中，对 writable section 的 hot symbol 按 64B 对齐；如果对齐后超出原 section 大小，回退到原 alignment，避免扩容断言和崩溃。

### 3.3 正确性

- 只修改数据 section 的输出布局；
- 通过 BOLT relocation 更新引用；
- 选项默认关闭；
- 无 hot writable data 时布局不变。

## 4. 实现

修改：

```text
bolt/include/bolt/Passes/ReorderData.h
bolt/lib/Passes/ReorderData.cpp
```

新增 lit 测试：

```text
bolt/test/reorder-data-cache-line-align.c
bolt/test/Inputs/reorder-data-cache-line-align.fdata
```

Patch：

```text
patch/0001-BOLT-data-align-prototype.patch
```

## 5. 实验方法

### 5.1 负载

- 2 线程：两个 8B volatile globals，两个线程分别更新；
- 4 线程：4 个 globals，4 线程；
- 8 线程：8 个 globals，8 线程；
- 线程 pin 到不同 CPU；
- `.data` 末尾留 4KB/8KB padding 提供 section slack。

### 5.2 对比

- `reorder`：`-reorder-data=.data -reorder-data-code-refs`；
- `align`：再加 `-reorder-data-cache-line-align`；
- 同一 profile、同一 BOLT pipeline，只差对齐选项。

### 5.3 指标

- 程序内部 CLOCK_MONOTONIC wall time；
- 20–50 次，报告中位数/均值/CI；
- 数据 symbol 地址；
- 输出值一致性。

## 6. 结果

### 6.1 2 线程

| 版本 | 中位数 |
|---|---:|
| reorder | 0.0900s |
| align | 0.0863s |

约 4.0%，bootstrap 95% CI 2.93%–5.17%。

### 6.2 4 线程

约 6.44%。

### 6.3 8 线程

两轮各 20 次：

| 轮次 | 提升 |
|---|---:|
| 1 | 20.07% |
| 2 | 23.33% |

### 6.4 Docker

- direct：4.55%；
- clean-room：4.22%；
- GitHub remote clean-room：4.05%；
- 最终回归：3.21%/3.56%。

### 6.5 消融

- `reorder` vs `base`：约 -0.3%，无收益；
- `alignonly` vs `base`：噪声，无效果；
- 说明对齐必须依赖 `code-refs` hotness。

## 7. 讨论

### 7.1 为什么 8 线程收益更大

线程越多，同一 cache line 上的写竞争越严重；把 globals 分开后，invalidate 次数显著减少。

### 7.2 为什么不是所有负载都有效

- 单线程没有 false sharing；
- 只读数据不会写 invalidate；
- 没有 hot writable globals 时，对齐不触发。

### 7.3 局限性

- `.bss` 不支持；
- 依赖 section slack；
- SQLite 因 PIC jump table 无法启用 data reorder；
- 未验证真实服务；
- 无 PMU，无法报告硬 cache miss；
- 微基准结果不能直接外推到生产。

## 8. 复现

```bash
docker build -f docker/Dockerfile -t bolt-data-align:latest .
docker run --rm bolt-data-align:latest
```

或 WSL：

```bash
source scripts/wsl-env.sh
bash scripts/run-data-align4.sh
```

## 9. 结论

本项目实现了一个可选的 BOLT data layout 优化：

- 代码引用热度；
- 64B cache-line 对齐；
- 容量保护；
- 默认关闭；
- 在 2/4/8 线程微基准和 Docker 环境中均可复现正收益。

## 参考资料

- LLVM BOLT 文档与源码：`5bd538799a5dccc133375554b279cb5f34e772d5`
- BOLT 论文：BOLT: A Practical Binary Optimizer for Data Centers and Beyond
- false sharing / cache coherence 基础资料
