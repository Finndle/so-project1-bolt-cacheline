# 06 · C 方案可行性实验：间接跳转目标对齐

- 日期：2026-11-17
- 目标：验证“把热间接跳转目标对齐到 cache line / fetch window”是否有足够收益。
- 结论：**两个微基准都没有 >3% 的稳定收益，C 暂不作为正式题目。**

## 1. 实验一：间接调用目标对齐

程序：`bench/indirect_align.c`

- 32 个 noinline 小函数；
- 主循环通过函数指针表随机调用；
- 只改变函数入口对齐：
  - `-falign-functions=64`：每个 target 从 64B 边界开始；
  - `-falign-functions=4`：target 紧密排列，很多跨 cache line。

地址确认：

```text
align64: fn0=0x401200 fn1=0x401240 fn2=0x401280 ...
align4 : fn0=0x4011d8 fn1=0x4011f8 fn2=0x401224 ...
```

10 次结果：

| 变体 | 中位数 | 均值 |
|---|---:|---:|
| aligned | 1.4394s | 1.4399s |
| misaligned | 1.3936s | 1.3964s |

**对齐反而慢约 3.3%。**

解释：函数对齐到 64B 增加了 I-cache 占用；对这些很小的 target，代码密度比入口对齐更重要。

## 2. 实验二：switch/jump-table 目标对齐

程序：`bench/switch_align.c`

- 32 个 case 的 switch，编译成 jump table；
- `-falign-jumps=64` vs `-falign-jumps=4`；
- 10 次结果：

| 变体 | 中位数 | 均值 |
|---|---:|---:|
| aligned | 1.4228s | 1.4444s |
| misaligned | 1.4425s | 1.4559s |

对齐快约 1.4%，**低于 3% 门槛**，且只测了一个微基准。

## 3. 结论

C 的问题：

- 函数入口对齐可能因 code density 下降而变慢；
- switch 目标对齐只有 ~1.4%；
- 没有稳定的 >3% 信号；
- BOLT 自身已有函数/块对齐，C 的新增空间更小。

因此：

- **不写正式的 indirect-target alignment pass**；
- 不把 C 作为最终题目。

## 4. 当前局面

A、B、C 三个方向都做了可行性实验：

| 方向 | 结果 |
|---|---|
| A：L1i set conflict | BOLT-level 无可测收益 |
| B：热循环保持拆分 | 不稳健，精化后回退 |
| C：间接目标对齐 | 函数入口变慢，switch 仅 ~1.4% |

继续在“布局微调”里猜，风险很高。需要在 11/22 前重新选题。

## 5. 建议的保底方向

如果导师没有更合适的题目，建议选 **代码大小** 方向，因为至少指标确定：

1. **冷 fragment 去重**：`SplitFunctions` 产生的 cold fragment 中，合并完全相同/等价的片段；
2. **冷基本块合并**：跨函数的冷 block 去重，减少 binary size；
3. **未使用 ENDBR64 移除**：CET/IBT 二进制中，保守移除不会被间接调用的函数的 ENDBR64。

优点：

- code size 是确定指标，容易证明“有效”；
- 不依赖 CPU 微架构；
- 5 周内能做出完整 patch + Docker + 文档。

缺点：

- 创新性低于运行时优化；
- 需要严格保证正确性（尤其 ENDBR64）。

## 6. 下一步

1. 和导师/师兄确认：接受“代码大小”方向，还是继续找运行时题目；
2. 如果接受，优先做 **cold fragment 去重**，先评估 BOLT 输出里 cold fragment 的重复率；
3. 如果重复率 >2%，实现原型；否则换 ENDBR64 或其它方向。

## 7. 证据

- `results/raw/indirect-align-2026-11-17.csv`
- `results/raw/switch-align-2026-11-17.csv`
- `bench/indirect_align.c`
- `bench/switch_align.c`
