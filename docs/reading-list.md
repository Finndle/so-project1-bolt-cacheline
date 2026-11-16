# BOLT 阅读清单

> 目标：用最少的时间建立“能改 BOLT”的 mental model。
> 顺序：先跑通，再读 pass 结构，最后读优化算法。

## 0. 先跑通（Day 1–2）

- [ ] [BOLT README](https://github.com/llvm/llvm-project/blob/main/bolt/README.md)
  - 重点：Input Binary Requirements、Installation、Usage、Testing。
  - 要能回答：为什么需要 `--emit-relocs`？`perf2bolt` 和 `llvm-bolt -instrument` 的区别？
- [ ] [Optimizing Clang with BOLT](https://github.com/llvm/llvm-project/blob/main/bolt/docs/OptimizingClang.md)
  - 重点：完整命令、profile 采集、常见坑。
- [ ] [BOLT Command Line Argument Reference](https://github.com/llvm/llvm-project/blob/main/bolt/docs/CommandLineArgumentReference.md)
  - 重点：`-reorder-functions`、`-reorder-blocks`、`-split-functions`、`-align-*`、`-dyno-stats`。

## 1. BOLT 整体结构（Day 2–3）

- [ ] CGO'19 论文：*BOLT: A Practical Binary Optimizer for Data Centers and Beyond*
  - 重点：BOLT 的 pipeline、profile、layout 优化、评估方法。
- [ ] `bolt/lib/Rewrite/BinaryPassManager.cpp`
  - 问题：pass 的注册顺序是什么？你的 pass 应该插在哪？
- [ ] `bolt/include/bolt/Core/BinaryFunction.h`
- [ ] `bolt/include/bolt/Core/BinaryBasicBlock.h`
- [ ] `bolt/include/bolt/Core/BinaryContext.h`
  - 问题：函数顺序、layout、profile、section 分别存在哪？
- [ ] `bolt/include/bolt/Core/FunctionLayout.h`

## 2. 布局与重排（Day 3–5）

- [ ] `bolt/lib/Passes/ReorderFunctions.cpp`
  - 问题：`setIndex` 如何影响最终地址？`cdsort` 的输入/输出是什么？
- [ ] `bolt/lib/Passes/HFSort.cpp`
  - 问题：cluster 的 density 怎么算？调用图边权怎么用？
- [ ] `bolt/lib/Passes/ReorderAlgorithm.cpp`
- [ ] `bolt/lib/Passes/ReorderData.cpp`
- [ ] LLVM `CodeLayout`（`llvm/lib/Transforms/Utils/CodeLayout.cpp`）
  - 问题：`cdsort` 是否已经包含 page/cache 代价？

## 3. 对齐、拆分、循环（Day 4–6）

- [ ] `bolt/lib/Passes/Aligner.cpp`
  - 问题：哪些块会被对齐？`AlignBlocksThreshold` 是什么？padding 上限？
- [ ] `bolt/lib/Passes/SplitFunctions.cpp`
  - 问题：split 策略有哪几种？会不会拆散热循环？
- [ ] `bolt/include/bolt/Core/BinaryLoop.h`
- [ ] `bolt/lib/Core/BinaryFunction.cpp` 中 `calculateLoopInfo`
  - 问题：`BinaryLoopInfo` 能给你哪些信息？能否直接用于 CCAR/B 方案？

## 4. 评估与缓存（Day 5–7）

- [ ] `bolt/lib/Passes/CacheMetrics.cpp`
  - 问题：它到底算了什么？iTLB 模型和 L1i set conflict 有什么区别？
- [ ] `bolt/lib/Passes/ProfileQualityStats.cpp`
  - 问题：怎么判断 profile 是否 stale？实验里怎么报告覆盖率？
- [ ] `perf` 文档：
  - `perf record -e cycles:u -j any,u`
  - `perf stat -e cycles,instructions,branches,branch-misses,L1-icache-load-misses`
  - 问题：你的机器支持哪些事件？容器里是否需要 `--privileged`/`perf_event_paranoid`？

## 5. 测试与工程规范（Day 7–10）

- [ ] `bolt/test/` 下 3–5 个简单 lit 测试
  - 重点：`RUN:` 行、`FileCheck`、如何构造输入。
- [ ] `bolt/utils/docker/Dockerfile`
- [ ] LLVM coding style / `clang-format`
- [ ] `llvm/docs/HowToBuildWithPGO.rst`（了解 PGO，但本项目不一定用）

## 6. 每次读完回答三个问题

1. 这个文件在 pipeline 的哪个阶段运行？
2. 它读哪些 profile/CFG 信息，写哪些布局信息？
3. 如果我要加一个“函数重排”的 pass，最小改动是什么？

## 7. 建议阅读节奏

- Day 1：README + OptimizingClang + 跑通
- Day 2：BinaryPassManager + BinaryFunction/BasicBlock
- Day 3：ReorderFunctions + HFSort + CodeLayout
- Day 4：Aligner + SplitFunctions + BinaryLoop
- Day 5：CacheMetrics + ProfileQualityStats + perf
- Day 6：bolt/test 结构 + Dockerfile
- Day 7：复盘，写 `docs/design.md` 的 Related Work
