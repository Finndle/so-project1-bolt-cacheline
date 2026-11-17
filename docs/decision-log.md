# 决策日志

> 规则：每个关键决策记录“日期 / 决策 / 理由 / 备选 / 证据 / 复审时间”。
> 这份日志也是课程“AI 不能代替本人方案”的佐证：关键选择必须由作者本人确认。

## D-001 · 项目从 2026-11-16 晚间启动

- 日期：2026-11-16
- 决策：不等 11-17，先用晚间完成 Day 1 的仓库/范围/查新脚手架。
- 理由：11-16 是周日，距离 12-19 目标提交只有 33 天；越早锁定环境风险越好。
- 影响：`docs/plan.md` 的 Day 1 任务提前到 11-16 晚完成；11-17 可直接进入环境构建与查新复核。
- 复审：2026-11-17

## D-002 · 工作假设选 A（CCAR）

- 日期：2026-11-16
- 决策：以“L1i 冲突感知的热函数布局二次优化”为工作假设。
- 理由：
  - BOLT 的强项是 layout，改动隔离；
  - 只改函数顺序，正确性风险低；
  - 有明确微基准构造方法；
  - 相比 loop-aware layout，创新性更高。
- 备选：B（热循环感知布局）、C（间接目标对齐）。
- 证据：`docs/01-candidates.md`、`docs/02-novelty.md`。
- 状态：**未冻结**，Gate 1 后复审。
- 复审：2026-11-22

## D-003 · 不选“大而全”的优化

- 日期：2026-11-16
- 决策：不做寄存器分配、循环展开、跨函数内联、机器级预取、跨函数块合并。
- 理由：
  - 5 周内正确性风险过高；
  - 需要新的分析/数据，难以同时保证实验完备性；
  - 课程评分中“正确性、完备性、规范性”权重不低于创新性。
- 备选：如果 A 失败，B 是保底；C 是最后安全网。
- 复审：Gate 1 / Gate 3

## D-004 · 先查新，后写 pass

- 日期：2026-11-16
- 决策：在本地 clone 上完成 `docs/02-novelty.md` 第 3 节命令之前，不写正式 pass 代码。
- 理由：
  - 最大风险是“BOLT 已经做过”；
  - 先写代码会沉没成本，难以换题；
  - 微基准可以在查新同时写，不影响。
- 证据：`docs/02-novelty.md`。
- 复审：Gate 1

## D-005 · 环境现状与构建延期（已解决）

- 日期：2026-11-16
- 决策（原始）：Day 1 不强行在本机编译 BOLT；先记录环境阻塞，Day 2 解决。
- 观察（原始）：
  - Windows 主机；
  - `git` / `cmake` / `python` / `docker` CLI 可用；
  - `ninja` / `clang` / `llvm-bolt` / `perf` 不在 PATH；
  - Docker daemon 未运行；
  - WSL 返回 `Wsl/E_ACCESSDENIED`。
- **更新（2026-11-16 18:42）**：
  - 用户已确认 WSL Ubuntu-22.04 可用；
  - 已有 BOLT Debug 构建：`/root/llvm-project/build-bolt/bin/llvm-bolt`；
  - Docker daemon 已可用（Linux engine 29.9.3）；
  - 已跑通 `-instrument` → profile → optimize → run smoke test。
- 结果：环境阻塞解除，D-005 关闭。
- 证据：`docs/03-environment.md`、`docs/build-log.md`、`results/raw/bolt-smoke-2026-11-16.txt`。
- 复审：已完成

## D-006 · 交付物以“可复现”为第一优先级

- 日期：2026-11-16
- 决策：Docker 和脚本从第一天就按“别人能一键复现”设计，而不是最后补。
- 理由：
  - 课程明确要求 Docker 内含 `llvm-bolt`、负载、脚本；
  - 实验数据必须能重跑；
  - 最后一周没有时间补基础设施。
- 影响：`docker/`、`scripts/`、`results/` 目录从 Day 1 建立。
- 复审：2026-12-12（Docker clean-room）

## D-007 · WSL 没有 PMU，profile 改用 BOLT instrumentation

- 日期：2026-11-16
- 决策：正式实验的 profile 用 `llvm-bolt -instrument` 采集，不依赖 `perf` LBR。
- 理由：
  - WSL2/Hyper-V 未暴露硬件 PMU；
  - `perf stat -e cycles,instructions` 返回 “No supported events found”；
  - BOLT instrumentation 已验证可用（`/tmp/prof.fdata`）。
- 影响：
  - 不能直接用 `perf stat` 看 L1i/iTLB misses；
  - 主指标用 wall time；机制指标用 BOLT `--print-cache-metrics` + 自写模型；
  - 如果以后有实验室 Linux 机器，再补 PMU 实验。
- 证据：`docs/03-environment.md` 第 3 节。
- 复审：Gate 1 / Gate 3

## D-008 · 开发用 WSL Debug BOLT，正式实验前建 Release

- 日期：2026-11-16
- 决策：
  - 近期改代码/小负载用现有 Debug + assertions 的 BOLT；
  - 正式跑大负载前，在 WSL 另建 Release + assertions 的 BOLT。
- 理由：
  - Debug BOLT 558 MB，处理大 binary 可能非常慢；
  - Release 构建更接近课程交付/上游使用方式；
  - WSL ext4 空间充足。
- 备选：直接用 Debug 跑完；若 BOLT 处理时间可接受，可不建 Release。
- 复审：Day 2 / 第一次真实负载实验前

## D-009 · `cdsort` 的 cache 模型与 CCAR 的差异

- 日期：2026-11-16
- 决策：保留 A（CCAR），但把差异点精确表述为“全相联代理 vs L1i set conflict”。
- 事实：
  - `cdsort` 有 `CacheEntries=16`、`CacheSize=2048` 的 cache 代理；
  - 它是全相联、大粒度（2KB entry）的模型；
  - 没有 L1i 的 64 sets × 8 ways × 64B line、set index、line color；
  - `CacheMetrics` 只做 iTLB/TSP 评估，不改布局。
- 影响：答辩时不能说“BOLT 没有 cache 模型”，要说“BOLT 的 cache 模型不建模组冲突”。
- 证据：`docs/02-novelty.md` 第 1.1 节、`llvm/include/llvm/Transforms/Utils/CodeLayout.h` 的 `CDSortConfig`。
- 复审：Gate 1

## D-010 · CCAR 从“只重排”改为“重排 + padding 着色”

- 日期：2026-11-16
- 背景：
  - 构造了 32 个 4KB 对齐的函数，hot line 全部落在 set 0；
  - 原始布局下 conflict 比 spread 慢约 3.2×（中位数 0.264s vs 0.082s）；
  - 但把原始 conflict binary 直接跑 BOLT 后，BOLT 把函数按大小打包，`max_lines_per_set` 从 32 降到 2，冲突被消掉。
- 决策：
  - CCAR 的核心机制改为 **重排 + 64B 粒度 padding / cache coloring**；
  - 只重排不足以覆盖“函数大小是 4KB 倍数”或“BOLT 打包后仍同 set”的情况；
  - Gate 1 需要补一个 **BOLT-level** 冲突实验，而不是只用原始布局微基准。
- 影响：
  - pass 设计要能设置 per-function padding（可参考 `--pad-funcs-before` 的实现）；
  - 实现风险略增，但创新性和真实性更强；
  - 如果 BOLT-level 实验无收益，A 的收益空间被证伪，切 B。
- 证据：`docs/04-benchmarks.md` 第 3.3–3.5 节。
- 复审：Gate 1

## D-011 · Gate 1 继续使用 Debug BOLT

- 日期：2026-11-16
- 决策：取消 Release BOLT 构建，Gate 1 及后续功能验证继续用 `/root/llvm-project/build-bolt/bin/llvm-bolt`（Debug + assertions）。
- 理由：
  - Debug BOLT 已经跑通 smoke、SQLite(gcc)、SQLite(clang)；
  - Debug/Release 影响的是 BOLT 自身处理速度，不是被优化程序的布局质量；
  - 5 周内不值得为“BOLT 快一点”再维护一个 build；
  - 如果后续 BOLT 处理 clang 级别的大 binary 太慢，再单独建 Release。
- 备选：`scripts/build-bolt-release.sh` 保留，需要时再跑。
- 复审：第一次 CCAR pass 处理真实负载时

## D-012 · clang 作为编译器，不作为 BOLT 目标

- 日期：2026-11-16
- 决策：第二个真实负载用 **clang 构建的 SQLite**；不直接 BOLT-optimize clang 二进制。
- 理由：
  - `/root/llvm-install-debug/bin/clang-24` 是 3.5GB Debug PIE，无 `.rela.text`；
  - `/usr/bin/clang` 14 也无 `.rela.text`；
  - 没有 relocation，BOLT 不能做函数重排，CCAR 核心机制用不上；
  - 用 clang 编译 SQLite 可以保留 `.rela.text`，且运行时间可控。
- 结果：clang-built SQLite 15 次 A/B 中位数 0.56s → 0.49s（约 12.5%）。
- 证据：`docs/04-benchmarks.md` 第 2.4–2.5 节。
- 复审：Gate 1

## D-013 · Gate 1 对 A 不通过，暂停 CCAR pass

- 日期：2026-11-17
- 事实：
  - 原始布局 conflict 比 spread 慢约 3.2×；
  - BOLT-level 14 函数实验：packed max 9 lines/set，aligned4k max 14 lines/set；
  - 15 次运行时中位数 0.18532s vs 0.18527s，差异 <0.1%；
  - 说明 BOLT 输出后的 L1i set conflict 在该 CPU/负载上没有可测影响。
- 决策：
  - **暂停 CCAR pass 实现**；
  - 不把原始微基准的 3.2× 当作项目收益；
  - 在 11/22 前重新评估：切 B（热循环感知布局）或换 front-end-bound 负载。
- 备选：
  - B：`BinaryLoopInfo` + split/align 保护热循环；
  - A'：找真正 front-end bound 的负载，但 WSL 无 PMU，验证成本高。
- 证据：`docs/day-02-2026-11-17.md`、`docs/04-benchmarks.md` 第 3.5 节。
- 复审：2026-11-18（与导师/师兄确认）

## D-014 · B 的“热循环保持拆分”也不成立

- 日期：2026-11-17
- 原型：
  - 新选项 `--split-preserve-hot-loops`；
  - 初版保留所有热循环，精化版只保留 cold block ≤2 的循环；
  - patch：`patch/0001-BOLT-loop-preserve-prototype.patch`。
- 结果：
  - 初版 hot code 162069→210532 bytes（+30%），中位数 0.51→0.50s，约 1–3%，不稳健；
  - 精化版 hot code +1.1KB，中位数 0.500→0.525s，反而慢 5–6%；
  - 结论：被拆散的冷 block 不是主要瓶颈。
- 决策：
  - **不写正式 LoopLayout pass**；
  - A、B 都暂停；
  - 11/22 前重新选题（C / 代码大小 / 换负载 / 导师讨论）。
- 证据：`docs/05-b-feasibility.md`。
- 复审：2026-11-18

## D-015 · C 方案可行性也不足，停止布局微调

- 日期：2026-11-17
- 实验：
  - 间接调用目标 64B 对齐 vs 4B 对齐：aligned 中位数 1.4394s，misaligned 1.3936s，**对齐慢 3.3%**；
  - switch/jump-table 目标对齐：aligned 1.4228s vs 1.4425s，**仅快 1.4%**。
- 结论：
  - 没有 >3% 的稳定信号；
  - 函数入口对齐可能因 code density 变差而负优化；
  - **不写 C 的正式 pass**。
- 当前局面：A/B/C 三个运行时方向均被实验否定。
- 建议：
  - 停止继续猜“布局微调”；
  - 和导师确认后，转向代码大小方向（cold fragment 去重 / ENDBR64）或另选题目。
- 证据：`docs/06-c-feasibility.md`。
- 复审：2026-11-18

## D-016 · D 方案不成立，四个方向全部暂停

- 日期：2026-11-17
- 实验：分析 SQLite(clang/gcc) BOLT 输出的 `.text.cold`：
  - cold symbols 435/459，cold bytes 312801/350035；
  - exact fragment duplicates = **0%**；
  - normalized instructions = **0.01%**；
  - 16B chunk duplicates = 0.6–1.4%；
  - 64B chunk duplicates = **0%**。
- 结论：
  - cold fragment 几乎不重复；
  - cross-function cold block 去重最多省 <1.5% cold 字节，binary size 收益远低于 1%；
  - 实现复杂度远高于收益；
  - **不写 D pass**。
- 当前局面：A/B/C/D 全部证伪。
- 建议：
  - 停止随机猜题；
  - 带负结果找导师/师兄定题；
  - 不再选“只改布局/对齐”的题目，除非有 PMU + front-end bound 负载。
- 证据：`docs/07-d-feasibility.md`、`results/raw/cold-dup-sqlite-*.txt`。
- 复审：2026-11-18

## D-017 · 新方向 E/F/G/H 快速试错后仍无低风险题目

- 日期：2026-11-17
- E 常量实参特化：SQLite 有 3477 个常量实参调用点，但源码级微基准没有收益，克隆/内联实现风险高；
- F writable data 64B 对齐：BOLT 有 TODO，但本地 globals 无 relocation，`-reorder-data` 统计 0 events；合成 false-sharing 仅约 5%；
- G 常量大小 memcpy：只有 17 个常量大小站点，无稳定收益；
- H tail call 转换：SQLite 中 0 个 `call+ret` 候选。
- 决策：**暂停继续猜题，先找导师/师兄定题**。
- 证据：`docs/08-new-directions.md`。
- 复审：2026-11-18

## D-018 · 选择 F（writable data cache-line 对齐）继续

- 日期：2026-11-17
- 用户确认：2% 收益即可，选择 F。
- 已实现：
  - `--reorder-data-code-refs`：从热函数代码引用推导 data hotness；
  - `--reorder-data-cache-line-align`：writable data 64B 对齐。
- 原生 aligned vs adjacent：0.0857s vs 0.0896s（约 4.4%）。
- BOLT 原型：能把 a/b 分开，但把 b 放进新的 `.data.hot` 页，TLB 开销抵消收益。
- 决策：继续 F，下一步实现 in-place padding，避免拆 section。
- 证据：`docs/09-f-prototype.md`、`patch/0001-BOLT-data-align-prototype.patch`。
- 复审：2026-11-19

## 待决策

| 编号 | 问题 | 截止 | 当前倾向 |
|---|---|---|---|
| O-001 | Docker Desktop / WSL / 实验室 Linux，选哪条构建路径 | 2026-11-17 | **WSL 开发 + Docker 交付**（已定） |
| O-002 | 真实负载选哪两个 | 2026-11-19 | SQLite + clang 编译固定语料 |
| O-003 | 是否做函数前 padding | Gate 2 | 先不做，重排优先 |
| O-004 | A 是否继续 | Gate 1（11/22） | 暂停（D-013） |
| O-005 | 是否把 CCAR 集成进 cdsort | Gate 2 | 暂停 |
| O-006 | 是否建 Release BOLT | 第一次真实负载前 | 已决定不建，用 Debug（D-011） |
| O-007 | 是否找实验室 Linux 补 PMU | 第 1 周内 | 可选，不阻塞 |
| O-008 | CCAR 的 padding 用 `--pad-funcs-before` 还是新 pass | Gate 1 | 暂停 |
| O-009 | B 是否继续 | 2026-11-18 | **不继续（D-014）** |
| O-010 | C 是否继续 | 2026-11-18 | **不继续（D-015）** |
| O-011 | D 是否继续 | 2026-11-18 | **不继续（D-016）** |
| O-012 | 最终题目 | 2026-11-20 | **F：writable data cache-line 对齐**（D-018） |
