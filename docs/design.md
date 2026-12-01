# 设计文档：BOLT Writable Data Cache-line 对齐

## 1. 问题描述

BOLT 的 `ReorderData` 可以根据 profile 重排数据 section，减少数据访问的 cache/TLB 压力。但主线实现存在两个限制：

1. **data hotness 依赖 memory profile**：普通 BOLT instrumentation profile 只有分支/调用信息，没有 data access 信息，导致 `reorder-data` 统计为 `0/0 events`；
2. **没有 cache-line 对齐策略**：即使知道哪些 data 是 hot，也可能把多个 hot writable globals 放在同一 cache line，造成多线程下的 false sharing；主线源码只有 TODO 注释，没有实现或选项。

本项目的目标：

> 从热函数的代码引用推导 writable data 的 hotness，并把 hot writable globals 按 64B cache line 分开；对不满足条件的负载保持原布局。

## 2. 现状与不足

BOLT `ReorderData` 当前：

- `BaseOrder` 使用 `BinaryDataCounts`；
- `BinaryDataCounts` 主要由 `assignMemData()` 从 memory profile 填充；
- `setSectionOrder()` 使用 `max(BD->getAlignment(), 16)` 对齐，没有 cache-line 感知。

因此：

- 没有 memory profile 时，data hotness 为 0；
- 即使有 memory profile，也没有显式的 false-sharing 规避策略。

## 3. 优化设计

### 3.1 代码引用热度

新增 `assignCodeRefData(BC)`：

- 遍历有 profile 的函数；
- 对每个基本块，取其执行次数；
- 扫描指令中的 data symbol 操作数；
- 通过 `BC.getBinaryDataByName()` 映射到 `BinaryData`；
- 把执行次数累加到 `BinaryDataCounts[BD->getAtomicRoot()]`。

这样即使没有 memory profile，也能根据“哪些热函数引用了这个 data”得到 hotness。

### 3.2 Cache-line 对齐

新增选项：

```text
--reorder-data-code-refs
--reorder-data-cache-line-align
--reorder-data-cache-line-size=64
```

在 `setSectionOrder()` 中：

- 如果 section 是 writable，且开启了 cache-line-align；
- 把符号对齐到 `cache-line-size`；
- 对齐后若超出 section 大小，回退到原 alignment，避免 abort；
- 只在原 section 容量足够时应用。

### 3.3 正确性约束

- 只修改 data section 的输出布局；
- 不修改代码指令、寄存器、调用约定；
- 通过 BOLT relocation 机制更新数据引用；
- 选项默认关闭；
- 容量不足时不改变原布局；
- 不满足条件的负载（单线程、只读数据、小 working set）保持原样。

## 4. 实现细节

### 4.1 修改文件

```text
bolt/include/bolt/Passes/ReorderData.h
bolt/lib/Passes/ReorderData.cpp
```

### 4.2 新增方法

```cpp
void ReorderData::assignCodeRefData(BinaryContext &BC);
```

### 4.3 选项

- `reorder-data-code-refs`：默认 false；
- `reorder-data-cache-line-align`：默认 false；
- `reorder-data-cache-line-size`：默认 64。

### 4.4 对齐逻辑

```cpp
uint16_t Alignment = std::max(BD->getAlignment(), MinAlignment);
if (opts::ReorderDataCacheLineAlign && OutputSection.isWritable())
  Alignment = std::max<uint16_t>(Alignment, CacheLineSize);

uint64_t AlignedOffset = alignTo(Offset, Alignment);
if (Alignment > originalAlignment &&
    AlignedOffset + BD->getSize() > OutputSection.getSize()) {
  // 容量不足，回退
  Alignment = originalAlignment;
  AlignedOffset = alignTo(Offset, Alignment);
}
Offset = AlignedOffset;
```

## 5. 实验设计

### 5.1 负载

`bench/false_sharing_data.c`：

- 两个 8B volatile globals `a`、`b`；
- 两个线程分别更新 `a`/`b`；
- `start_flag` 同步启动；
- 线程 pin 到 CPU 0 / 4；
- `.data` 尾部有 4KB padding，给 section 扩容留 slack。

### 5.2 对比

- `reorder`：`-reorder-data=.data -reorder-data-code-refs`；
- `align`：再加 `-reorder-data-cache-line-align`。

两者使用同一 BOLT pipeline、同一 profile，只差 cache-line 对齐。

### 5.3 指标

- 主指标：wall time（CLOCK_MONOTONIC）；
- 次指标：数据 symbol 地址、输出值一致性；
- 统计：20–30 次，报告中位数/均值。

## 6. 实验结果

### 6.1 原生

| 版本 | 中位数 |
|---|---:|
| adjacent | 0.0896s |
| aligned | 0.0857s |

约 4.4%。

### 6.2 BOLT-level

| 版本 | 中位数 | 均值 |
|---|---:|---:|
| reorder | 0.0791s | 0.0793s |
| align | 0.0762s | 0.0767s |

约 3.7%。

加容量保护后：

| 版本 | 中位数 | 均值 |
|---|---:|---:|
| reorder | 0.0800s | 0.0801s |
| align | 0.0778s | 0.0776s |

约 2.75%。

### 6.3 Phase 2 矩阵

30 次交错测量：

| 版本 | 中位数 |
|---|---:|
| base | 0.08972s |
| reorder | 0.08999s |
| align | 0.08634s |
| alignonly | 0.09021s |

- `reorder` vs `base`：约 -0.3%，无收益；
- `align` vs `reorder`：约 4.06%；
- `align` vs `base`：约 3.77%；
- `alignonly` vs `base`：约 -0.55%，噪声，无效果。

`align` vs `reorder` 的 bootstrap 95% CI：`4.00% [2.93%, 5.17%]`。

### 6.4 Docker

```text
median reorder=0.083136s align=0.079356s gain=4.55%
```

clean-room（干净 `git clone` + `APT_MIRROR=mirrors.aliyun.com`）：

```text
median reorder=0.080251s align=0.076867s gain=4.22%
```

镜像：`bolt-data-align:cleanroom`（`e9fe25ab3362`，462MB）。

### 6.5 扩展实验

线程规模（每线程固定迭代）：

| 负载 | 中位数提升 |
|---|---:|
| 2 线程 | 2.75%–4.0% |
| 4 线程 / 4 globals | 6.44% |
| 8 线程 / 8 globals | 20.07%–23.33% |

cache-line 大小敏感性（2 线程，各 20 次）：

| 对齐 | 提升 |
|---:|---:|
| 64B | 3.42% |
| 128B | 3.89% |
| 256B | 3.68% |

结论：争用越强收益越大；64B 是合理默认值；更多全局变量/线程不会破坏正确性。

## 7. 局限性

- 当前只支持 `.data`；`.bss` 不被 `ReorderData` 接受；
- 依赖原 section 有足够 slack；容量不足时回退，可能不生效；
- SQLite 因 jump table 模式没有启用 data reorder；
- 只验证了 false-sharing 微基准，尚未在真实多线程服务上验证；
- 没有 PMU，无法直接报告 L1d/LLC miss 计数；
- 未覆盖多线程 phase 变化、NUMA、其它 cache line 大小。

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

## 9. 后续工作

- 支持 `.bss`；
- 不依赖 section slack 的 in-place 扩容；
- 真实多线程负载验证；
- lit 测试已加入 	ests/reorder-data-cache-line-align.c；
- 探索 cache-line 颜色（不止 64B 对齐）。
