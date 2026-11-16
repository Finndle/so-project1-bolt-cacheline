# 02 · BOLT 主线查新记录

- 日期：2026-11-16
- 本地版本：LLVM `5bd538799a5dccc133375554b279cb5f34e772d5`（`llvmorg-24-init-17531-g5bd538799a5d`）
- 参考网页：Searchfox revision `f32560fa`（2026-11-15）
- 状态：**本地第一轮查新完成；微基准尚未完成，Gate 1 未最终通过**
- 结论：本地源码中未发现“显式 L1i set conflict 感知的函数布局”等价实现。`cdsort` 有一个**全相联 cache 代理模型**，但不是 L1i 的 sets/ways 冲突模型；这反而给 CCAR 留下了明确的差异点。

> 注意：查新不是“搜一下关键词”就结束。要确认：
> 1. 没有同名/近名 pass；
> 2. 没有隐藏在 `cdsort`、`CacheMetrics`、`Aligner` 里的等价代价项；
> 3. 没有被 pending PR / RFC 已经实现；
> 4. 你的方案和它们有可解释的差异。

## 1. 已知的相关机制

### 1.1 `cdsort` / `hfsort+`

BOLT 的函数重排选项包括：

- `-reorder-functions=cdsort`：cache-directed sort；
- `-reorder-functions=hfsort+`：已标记 deprecated，建议改用 `cdsort`；
- `-reorder-functions=pettis-hansen` 等。

本地源码确认：`cdsort` 调用 `codelayout::computeCacheDirectedLayout`。
`CDSortConfig` 里确实有 cache 参数：

```cpp
struct CDSortConfig {
  unsigned CacheEntries = 16;   // 16 个 entry
  unsigned CacheSize = 2048;    // 2KB 粒度（代码里按 page 使用）
  unsigned MaxChainSize = 128;
  double DistancePower = 0.25;
  double FrequencyScale = 0.25;
};
```

它用一个**16 entry × 2KB 的全相联代理模型**估算“长距离调用是否命中 cache”，并优化调用图局部性。
它没有：

- L1i 的 `sets × ways` 结构；
- 64B cache line 的 set index；
- 函数地址/line offset 到 set 的映射；
- set conflict（组冲突）代价。

所以 CCAR 的差异不是“BOLT 没考虑 cache”，而是：

> `cdsort` 考虑的是**全相联、页级/大粒度**的 cache 代理；CCAR 考虑的是**组相联 L1i 的 set conflict**，并且是在 `cdsort` 结果上的二次优化。

本地确认命令：

```bash
grep -n -e cdsort -e CacheDirected -e computeCacheDirectedLayout \
  bolt/lib/Passes/ReorderFunctions.cpp
sed -n '55,100p' llvm/include/llvm/Transforms/Utils/CodeLayout.h
sed -n '1240,1300p' llvm/lib/Transforms/Utils/CodeLayout.cpp
grep -RIn -e 'L1i' -e 'set conflict' -e 'cache conflict' bolt/
```

### 1.2 `CacheMetrics`

`bolt/lib/Passes/CacheMetrics.cpp` 中有：

- `ITLBPageSize = 4096`、`ITLBEntries = 16`；
- `calcTSPScore`：统计 fall-through 分支；
- `expectedCacheHitRatio`：估算 iTLB 命中率；
- `CacheMetrics::printAll`：打印统计。

初步判断：它是**分析/评估**工具，不是修改布局的优化 pass；而且模型是 iTLB + TSP，不是 L1i set conflict。

本地确认：

```bash
sed -n '1,320p' bolt/lib/Passes/CacheMetrics.cpp
rg -n "CacheMetrics" bolt/lib bolt/include
```

### 1.3 `Aligner`

`Aligner` 会按 hotness 给基本块设置对齐，但它是**块级对齐策略**，不做函数级 cache set 冲突建模，也不做全局函数重排。

本地确认：

```bash
sed -n '1,240p' bolt/lib/Passes/Aligner.cpp
```

### 1.4 `HFSort` / `ReorderFunctions`

`HFSort` 按 hotness density 聚类；`ReorderFunctions` 用 `setIndex` 设置函数顺序。
这为 CCAR 提供了现成的“二次重排”接口，但也意味着必须证明 CCAR 比现有聚类多做了实质性工作。

## 2. 初步查新证据

本记录基于本地源码（commit `5bd538...`）与网页资料，**查新第一轮结论**。可引用的源码位置：

- [BOLT README](https://github.com/llvm/llvm-project/blob/main/bolt/README.md)
- [BOLT Command Line Argument Reference](https://github.com/llvm/llvm-project/blob/main/bolt/docs/CommandLineArgumentReference.md)
- [CacheMetrics.cpp](https://github.com/llvm/llvm-project/blob/main/bolt/lib/Passes/CacheMetrics.cpp)
- [ReorderFunctions.cpp](https://github.com/llvm/llvm-project/blob/main/bolt/lib/Passes/ReorderFunctions.cpp)
- [Aligner.cpp](https://github.com/llvm/llvm-project/blob/main/bolt/lib/Passes/Aligner.cpp)
- [SplitFunctions.cpp](https://github.com/llvm/llvm-project/blob/main/bolt/lib/Passes/SplitFunctions.cpp)

观察到的事实：

1. `CacheMetrics` 的注释明确说 iTLB 常数“do not affect the code layout algorithms”，说明它主要是评估，不是布局优化。
2. `CacheMetrics` 的模型是 iTLB page + TSP，没有 L1i set/way 维度。
3. `cdsort` 有 `CacheEntries`/`CacheSize` 代理模型，但它是**全相联**的；没有 set index、way、line color 概念。
4. `Aligner` 只设置 block alignment，不重排函数顺序。
5. `llvm-bolt --help-hidden` 中与 cache 相关的可调项是 `--print-cache-metrics`、`--reorder-functions=cdsort`、`--reorder-blocks=cache/cache+/ext-tsp`、`--tail-duplication=cache`，没有 `--cache-conflict-*` 或 L1i conflict 选项。
6. 本地关键词扫描只在 `bolt/docs/OptimizingClang.md` 里看到 `L1-icache-misses` 的示例，没有实现代码。

### 2.1 本地查新原始记录

```text
BOLT commit: 5bd538799a5dccc133375554b279cb5f34e772d5
llvm-bolt: LLVM 24.0.0git, DEBUG build with assertions
grep -RIn -e 'L1i' -e 'set conflict' -e 'cache conflict' bolt/
  -> 仅 docs/OptimizingClang.md 中的 perf 示例
git log --oneline -S 'L1i' -- bolt/        -> 空
git log --oneline -S 'cache conflict' -- bolt/ -> 空

--help-hidden 相关项：
  --print-cache-metrics
  --reorder-functions=cdsort
  --reorder-blocks=cache|cache+|ext-tsp
  --tail-duplication=cache
  --align-blocks / --block-alignment
```

## 3. 本地复核命令（Gate 1 必做）

### 3.1 Pin 版本

```bash
git clone --filter=blob:none https://github.com/llvm/llvm-project.git
cd llvm-project
git checkout <你构建时使用的 commit>
git rev-parse HEAD > /path/to/SO-project1/docs/bolt-commit.txt
```

建议把 commit hash 写进 `docs/bolt-commit.txt`，后续 patch、Docker、实验都以它为准。

### 3.2 关键词与历史

```bash
rg -n -i "L1i|L1-i|level.1.*instruction|set conflict|cache conflict|cache coloring" bolt/
git log --oneline -S "L1i" -- bolt/
git log --oneline -S "cache conflict" -- bolt/
git log --oneline -S "cache coloring" -- bolt/
git log --oneline --grep="cache" -- bolt/ | head -50
```

### 3.3 选项与 pass 注册

```bash
llvm-bolt --help-hidden | grep -i -E "cache|conflict|reorder|align"
rg -n "registerPass|ReorderFunctions|CacheMetrics|Aligner" bolt/lib/Rewrite/BinaryPassManager.cpp
```

### 3.4 读关键源码

```bash
sed -n '1,360p' bolt/lib/Passes/CacheMetrics.cpp
sed -n '1,560p' bolt/lib/Passes/ReorderFunctions.cpp
sed -n '1,260p' bolt/lib/Passes/Aligner.cpp
sed -n '1,220p' bolt/lib/Passes/HFSort.cpp
```

## 4. 与现有工作的差异（答辩要能说清）

CCAR 的主张不是“BOLT 没有 cache 相关优化”，而是：

> BOLT 目前优化的是 **fall-through、调用图局部性、iTLB/page 局部性、块对齐**；
> CCAR 增加的是 **L1i set conflict** 这一维，并且是在 `cdsort` 结果上的**受约束二次优化**，不是替代 `cdsort`。

需要准备的反驳：

- “`cdsort` 不是 cache-directed 吗？”
  → 是，但它主要按页/调用图局部性排序；CCAR 显式建模 L1i 的 sets/ways，并用冲突代价做局部搜索。
- “`CacheMetrics` 不是已经算 cache 了吗？”
  → 它是评估 iTLB/TSP，不改变布局；CCAR 是优化 pass。
- “为什么不在 `cdsort` 里加一项？”
  → 可以，但独立 pass 更容易做开关、消融、无收益时回退；如果后期证明集成更优，可以作为改进。
- “硬件不同怎么办？”
  → cache 几何参数可配置；实验里做敏感性分析，明确适用边界。

## 5. 如果查新失败怎么办

出现以下任一情况，**不要硬做 A**：

1. 发现已有 pass 以 L1i set conflict 为目标；
2. `cdsort` 源码里已有等价的 set/way 代价项；
3. 已有 pending PR 实现了同名功能；
4. 导师/师兄认为该方向已被做透。

切换顺序：

- 首选 B：热循环感知布局（`docs/01-candidates.md`）；
- 次选 C：间接跳转目标对齐；
- 不选 D/E/F。

## 6. 查新结论模板

Gate 1 时把下面内容填完：

```text
查新日期：
BOLT commit：
搜索关键词：
发现的相似实现：
差异点：
是否通过：
评审人/日期：
```

## 7. 当前结论

- **查新第一轮通过**：本地 commit `5bd538799a5d` 上没有 L1i set-conflict 布局 pass；
- **差异点明确**：`cdsort` 的 16×2KB 全相联代理 ≠ L1i 的 64 sets × 8 ways × 64B line；
- **Gate 1 仍未完全通过**：还缺“冲突微基准能测出信号”和“至少 2 个真实负载 baseline”；
- 下一步：
  1. 写 `bench/cache_conflict.cpp` / `bench/cache_fit.cpp`；
  2. 用 BOLT instrumentation 采 profile（WSL 没有 PMU，`perf` 只能做 wall-clock/软件事件）；
  3. 完成 Gate 1 记录后，再写正式 pass。

## 8. 本地环境限制

WSL 的 `perf_event_paranoid` 已调到 1，但 `perf stat -e cycles,instructions` 仍报 “No supported events found”。
原因：WSL2/Hyper-V 没有向 guest 暴露 PMU。
因此：

- profile：使用 `llvm-bolt -instrument`，不依赖 LBR；
- 运行时：用 `clock_gettime`/外部计时，不依赖 `perf stat`；
- 机制验证：用 BOLT `--print-cache-metrics` + 自写模型统计；
- 如果以后有实验室 Linux 机器，再补 `perf` 硬件计数器实验。
