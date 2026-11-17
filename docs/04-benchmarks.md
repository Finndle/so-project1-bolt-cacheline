# 04 · 基准负载设计

- 日期：2026-11-16
- 目的：为 Gate 1/Gate 3 准备“能测出机制 + 能代表真实负载”的基准。
- 状态：SQLite（gcc 构建）与 SQLite（clang 构建）端到端已跑通；clang 版已做 15 次 A/B。

## 1. 负载选择原则

1. 必须能用 `-Wl,--emit-relocs` / `-no-pie` 重新构建，BOLT 才能做函数重排；
2. 运行时间 0.5–3 秒，便于 15–30 次重复；
3. 训练输入与测试输入分开，避免“用测试集调布局”；
4. 至少一个负载的热代码工作集接近/超过 L1i（32KB），否则 CCAR 没有发挥空间；
5. 至少一个负负载（热工作集很小或 memory-bound），用于证明“不满足条件不回退”。

## 2. SQLite 真实负载

### 2.1 构建

源码：SQLite amalgamation 3.54.1（2026-10-16）。

```bash
gcc -O2 -g \
  -fno-plt -fno-reorder-blocks-and-partition \
  -no-pie -Wl,--emit-relocs \
  -o sqlite_bolt \
  sqlite3.c shell.c -ldl -lpthread -lm
```

产物：

```text
/root/ccar/workloads/sqlite_bolt       11 MB, not stripped, with debug_info
/root/ccar/workloads/sqlite-out/sqlite.opt   6.5 MB
```

### 2.2 工作负载

`bench/sqlite_workload.sql`：

- 建表 50 万行；
- 建两个索引；
- 全表聚合、分组、范围查询、join。

运行：

```bash
/usr/bin/time -f 'wall=%e user=%U sys=%S' \
  /root/ccar/workloads/sqlite_bolt :memory: \
  < bench/sqlite_workload.sql
```

### 2.3 当前 pilot 结果

单次端到端（**不是正式数据**，且 Release build 正在占用 CPU）：

```text
baseline    wall=0.70
instrument  wall=3.48   (BOLT instrumentation 开销，仅用于采 profile)
optimized   wall=0.62
```

说明：

- 这个 0.70 → 0.62 只能说明“BOLT pipeline 跑通，可能有收益”；
- 不能作为结论：只跑了一次，且机器上有 Release BOLT 构建负载；
- 正式数据必须等机器空闲后，用 `scripts/bench-sqlite.sh` 重复 15–30 次，随机交替 A/B。

### 2.4 clang 构建的 SQLite（第二个真实负载）

用户指定用 clang。这里采用“**clang 作为编译器**，SQLite 作为 BOLT 目标”的方式：

```bash
/usr/bin/clang -O2 -g -fno-plt \
  -fuse-ld=lld -no-pie -Wl,--emit-relocs \
  -o sqlite_clang_bolt sqlite3.c shell.c -ldl -lpthread -lm
```

产物：

```text
/root/ccar/workloads/sqlite_clang_bolt           6.9 MB
/root/ccar/workloads/sqlite-clang-out/sqlite.opt 6.5 MB
```

`readelf -S` 确认存在 `.rela.text`，BOLT 可以进入 relocation mode 做函数重排。

15 次 A/B（剔除一次 WSL 时钟异常产生的负值）：

| 版本 | 有效次数 | 中位数 | 均值 |
|---|---:|---:|---:|
| baseline | 14 | 0.56s | 0.572s |
| BOLT optimized | 15 | 0.49s | 0.521s |

中位数约 **12.5%** 提升。
证据：`results/raw/sqlite-clang-pipeline-2026-11-16.txt`、`results/raw/sqlite-clang-ab-2026-11-16.csv`。

> 注意：这是 BOLT 默认 pipeline 的收益，不是 CCAR 的收益；它说明“clang 构建的真实负载 + BOLT”这条实验链可用。

### 2.5 为什么不用 clang 二进制本身作为 BOLT 目标

- `/root/llvm-install-debug/bin/clang-24` 是 **3.5 GB 的 Debug PIE**，没有 `.rela.text`；
- `/usr/bin/clang` 14 也没有 `.rela.text`；
- 没有 relocation，BOLT 不能做函数重排，CCAR 的核心机制用不上；
- 用 3.5GB Debug clang 做 instrumentation/优化也不现实。

所以本项目把 clang 定位为**编译器/负载生成工具**，而不是 BOLT 的优化目标。
如果课程硬性要求“BOLT 优化 clang 本身”，需要重新链接一个带 `--emit-relocs` 的 Release clang，工作量另算。

## 3. 冲突微基准（已跑通第一版）

目标：构造一个“热函数很多、且它们的 hot loop 映射到相同 L1i set”的程序，让 CCAR 的模型有明确信号。

### 3.1 设计草案

- 生成 N=16–32 个 `noinline` 函数；
- 每个函数包含：
  - 一个可测量的 hot loop（例如 10k–100k 次算术迭代）；
  - 一段**可达但运行时不会执行**的冷代码，用来控制函数大小/间距；
- 主函数按固定顺序调用所有函数，重复 R 轮；
- 用 `-no-pie -Wl,--emit-relocs` 构建；
- 用 BOLT `-function-order` 生成两种布局：
  - **conflict**：所有 hot loop 落到相同/少数 set；
  - **spread**：hot loop 分散到不同 set；
- 比较两种布局的 wall time，并用 BOLT `--print-cache-metrics` / 自写模型解释。

### 3.2 关键难点

1. **BOLT 可能改变函数对齐/拆分**，导致构造的地址关系失效；
   - 微基准可关闭 `-split-functions`；
   - 需要检查 BOLT 输出中函数的实际地址/大小。
2. **编译器可能优化掉冷代码**；
   - 用 `volatile` 条件 + 真实算术指令，不用 NOP（BOLT 默认删 NOP）。
3. **噪声**；
   - 固定 CPU（`taskset`）、重复 15 次、报告中位数；
   - 不要用微秒级负载。

### 3.3 已跑通的 pilot：one-line hot loop

生成器：

```bash
bash scripts/build-layout-bench.sh
```

参数：32 个函数，每个 hot loop 只有 1 条 cache line，`reps=2,000,000`，`taskset -c 2`。

模型占用：

```text
conflict: 32 个 hot line 全部落在 set 0   -> max_lines_per_set=32
spread:   32 个 hot line 分散到 29 个 set -> max_lines_per_set=2
```

7 次结果（CLOCK_MONOTONIC，单位秒）：

| 变体 | 中位数 | 均值 | 最小 | 最大 |
|---|---:|---:|---:|---:|
| conflict | 0.2644 | 0.2693 | 0.2274 | 0.3308 |
| spread | 0.0818 | 0.0891 | 0.0790 | 0.1246 |

**结论：原始布局下冲突版本慢约 3.2×，机制信号很强。**
证据：`results/raw/layout-one-line-2026-11-16.csv`、`results/raw/layout-occupancy-2026-11-16.txt`。

### 3.4 重要警告：BOLT 会打包函数

把 `conflict` 原始 binary 直接跑 BOLT（`-reorder-functions=user`，不做 split）后：

```text
fn_0 0x800000
fn_1 0x800294
fn_2 0x800540
...
```

BOLT 把热函数按实际大小打包，`max_lines_per_set` 从 32 降到 2，**原始 4KB 对齐造成的冲突被 BOLT 自己消掉了**。
所以：

- 3.3 的 3.2× 只能证明“如果布局真的冲突，代价很大”；
- 不能直接证明 CCAR 在 BOLT 输出上还有收益；
- CCAR 的核心不能只是“重排”，还必须包括 **padding / cache coloring**，或者在 BOLT 打包后仍存在冲突的真实场景。

### 3.5 BOLT-level 冲突实验（已完成，结果负面）

尝试过三种方式：

1. `-align-functions=4096`；
2. `--pad-funcs-before` / `--pad-funcs` 逐函数 padding；
3. 用函数大小搜索 bad/good order。

最干净的一组：14 个函数，每个 hot loop 约 1.95KB。

| 版本 | occupied sets | max lines/set | 15 次中位数 |
|---|---:|---:|---:|
| packed | 64 | 9 | 0.18532s |
| aligned4k | 31 | 14 | 0.18527s |

差异 < 0.1%，**BOLT-level 没有测出收益/损失**。

解释：

- 该 CPU/负载可能不是 front-end bound；
- hot loop 约 2KB，可能主要从 DSB/uop cache 取指；
- L1i miss 被 L2/乱序执行掩盖；
- 原始 3.2× 可能混入了 BTB/分支目标 aliasing。

结论：**按 Gate 1 的 >3% 标准，A 不通过；先不要写 CCAR pass。**
证据：`results/raw/bolt-level-n14-2026-11-17.csv`、`results/raw/bolt-level-n14-occupancy-2026-11-17.txt`。

### 3.6 负基准

`cache_fit`：

- 同样的函数结构，但只保留 4–8 个热函数，总热代码 < 32KB；
- 预期：CCAR 不应有显著收益，也不应回退。
- 已生成的 4-function 版本：conflict 4 lines/set、spread 1 line/set，二者都远低于 8-way；pilot 没有稳定方向，符合“无冲突时无效”的预期。

## 4. 训练/测试 profile

- 训练：一套 SQL 参数/数据规模；
- 测试：另一套参数/数据规模；
- 报告 profile 覆盖率（BOLT `profile quality metrics`）；
- 如果只用同一输入，必须在文档中说明“这是上限，不是泛化结果”。

## 5. 指标

| 类型 | 指标 | 工具 |
|---|---|---|
| 主指标 | wall time | `/usr/bin/time` / Python `time.perf_counter` |
| 次指标 | user time、max RSS | `/usr/bin/time` |
| BOLT 统计 | dyno-stats、hot/cold bytes、TSP、iTLB 估算 | `llvm-bolt -dyno-stats --print-cache-metrics` |
| 模型统计 | 预测冲突、移动函数数、代价变化 | 自写 pass 输出 |
| 硬件计数器 | L1i/iTLB/branch misses | **WSL 不可用**；可选实验室 Linux |

## 6. 统计协议

- warmup 2 次；
- 正式 15–30 次；
- baseline/optimized 随机交替，避免热漂移；
- 报告中位数、均值、95% CI、最小/最大；
- 如果分布非正态，用 bootstrap 或 Mann-Whitney U；
- 记录机器负载（`uptime`）和 BOLT 版本。

## 7. 当前待办

- [ ] Release BOLT 构建完成；
- [ ] 在空闲机器上重跑 SQLite A/B；
- [ ] 写 `bench/cache_conflict.cpp`；
- [ ] 写 `bench/cache_fit.cpp`；
- [ ] 用 BOLT `-function-order` 生成 conflict/spread 两种布局；
- [ ] 记录 Gate 1 数据。
