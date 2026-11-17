# 05 · B 方案可行性实验：热循环保持拆分

- 日期：2026-11-17
- 目标：验证“避免 `SplitFunctions` 拆散热循环”是否有可测收益。
- 结论：**原型可运行，但收益不成立，暂不进入正式 pass。**

## 1. 原型

在本地 BOLT 源码上加了两个东西：

1. 新选项：

```text
--split-preserve-hot-loops
```

2. 在 `SplitProfile2::fragment` 中，对 header 执行次数 > 0 的循环：

   - 初版：把循环内所有 block 强制设为 hot；
   - 精化版：只处理 cold block 数 ≤ 2 的循环，避免 hot code 膨胀。

原型 patch：

```text
patch/0001-BOLT-loop-preserve-prototype.patch
```

构建方式：

```bash
cd /root/llvm-project/build-bolt
ninja -j6 bolt
```

## 2. 实验设置

- 目标：SQLite(clang)，`/root/ccar/workloads/sqlite_clang_bolt`
- profile：`/tmp/prof.fdata`
- 对比：
  - default：`-split-functions -split-all-cold`
  - preserve：再加 `-split-preserve-hot-loops`
- 测量：`taskset -c 2`，15 次，`CLOCK_MONOTONIC`

## 3. 结果

### 3.1 初版：保留所有热循环

BOLT 统计：

```text
default : hot 162069 bytes / cold 312796 bytes
preserve: hot 210532 bytes / cold 249504 bytes
```

hot code 增加约 **48KB**（+30%）。

15 次：

| 版本 | 中位数 | 均值 |
|---|---:|---:|
| default | 0.51s | 0.516s |
| preserve | 0.50s | 0.502s |

约 1–3% 的“提升”，但：

- hot code 明显膨胀；
- 只测了一个负载；
- 可能是布局/噪声，不足以证明机制。

证据：`results/raw/sqlite-loop-preserve-2026-11-17.csv`。

### 3.2 精化：只保留 cold block ≤2 的循环

hot code 只增加约 **1.1KB**：

```text
default : hot 162069 bytes
preserve: hot 163173 bytes
```

结果反而变慢：

| 版本 | 有效次数 | 中位数 | 均值 |
|---|---:|---:|---:|
| default | 14 | 0.500s | 0.511s |
| preserve | 14 | 0.525s | 0.544s |

约 5–6% 回退（剔除了 2 个 WSL 时钟异常值）。

证据：`results/raw/sqlite-loop-preserve-refined-2026-11-17.csv`。

## 4. 解释

- BOLT 的 `profile2` 只把 **零执行次数** 的 block 标为 cold；
- 热循环的 hot path 本来就在 hot fragment；
- 把冷 error path 拉回 hot fragment，只会增加 hot code，不一定改善热路径；
- 精化后只保留少量 cold block，收益消失，说明“被拆散”本身不是主要瓶颈；
- 初版的 2% 更可能是代码布局变化带来的噪声/偶然，而不是循环保持机制。

## 5. 结论

**B 的“热循环保持拆分”不成立，至少在这个负载/CPU 上不成立。**

因此：

- 不写正式 `LoopLayout` pass；
- 不把 B 作为最终题目；
- 保留原型 patch 作为负结果/过程证据。

## 6. 下一步

A 和 B 都已经被证伪：

- A：BOLT-level L1i 冲突无可测收益；
- B：热循环保持拆分无稳定收益，且容易膨胀 hot code。

需要在 11/22 前重新选题。可选方向：

1. **C：间接跳转目标对齐**（实现简单，但创新性低）；
2. **代码大小方向**：冷块去重/合并，至少 code size 有确定收益；
3. **换一个真正的 front-end bound 负载**，重做 A；
4. 和导师讨论，选一个 5 周内能做完、且能测出效果的题目。

## 7. 环境状态

- BOLT 源码已恢复干净（prototype patch 另存）；
- Debug BOLT 已重新构建为干净版本；
- 当前没有后台任务。
