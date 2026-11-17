# 33 天执行计划（2026-11-17 → 2026-12-19）

> 目标提交日：2026-12-19；12-20 只做应急缓冲。
> 节奏：工作日 3–4h，周末 6–8h。每天结束前提交一次 git，并更新 `docs/decision-log.md`。
> 说明：Day 0（11-16 晚）已完成仓库、范围、候选方案、查新脚手架；Day 1 的环境验证/查新第一轮也已提前完成，见 `docs/day-01-2026-11-16.md`。
> **2026-11-17 更新：Gate 1 的 BOLT-level 实验对 A 不通过，暂停 CCAR，准备切 B。见 `docs/day-02-2026-11-17.md`。** 以下 11/17 之后的任务需要按新题目重排。

## Gate 总览

| Gate | 日期 | 通过条件 | 不通过 |
|---|---|---|---|
| G1 选题成立 | 11/22 | 查新无等价实现 + 微基准有冲突信号 + 至少 2 个真实负载 baseline 可跑 | 切 B |
| G2 原型可用 | 11/29 | pass 在 3 个 binary 上不崩；关闭开关行为不变；微基准有正信号 | 缩范围/切 B |
| G3 效果成立 | 12/06 | 至少 1 个真实负载 ≥0.5% 或机制很强；负负载无回退 | 切 B/重定位 |
| G4 交付完整 | 12/13 | patch + Docker + 文档 + 数据齐全，干净环境可复现 | 砍加分项，保 MVP |

---

## 第 1 周：环境、查新、baseline（11/17–11/22）

- [ ] **11/17 周二**：解决 Linux 构建路径（Docker Desktop / WSL / 实验室机器）；clone LLVM；pin commit；`ninja bolt` 首次构建。
  - 产出：`docs/bolt-commit.txt`、`docs/build-log.md`、可运行的 `llvm-bolt`。
- [ ] **11/18 周三**：在 pinned commit 上跑 `docs/02-novelty.md` 第 3 节全部命令；读 `CacheMetrics`/`ReorderFunctions`/`Aligner`；更新查新结论。
  - 产出：`docs/02-novelty.md` 填完“查新结论模板”。
- [ ] **11/19 周四**：准备 2 个真实负载（优先 SQLite、clang 固定语料）；带 `-Wl,-q` 构建；采集 profile；跑 baseline BOLT。
  - 产出：`scripts/profile.sh`、`scripts/optimize.sh`、`results/raw/baseline.csv`。
- [ ] **11/20 周五**：写清 CCAR 的问题、代价模型、选项、成功标准；找导师/师兄 review 30 分钟。
  - 产出：`docs/design.md` v0（问题/模型/算法/实验设计）。
- [ ] **11/21 周六**：写冲突微基准 `bench/cache_conflict.cpp` 和负基准 `bench/cache_fit.cpp`；构造可控的函数大小/set 映射。
  - 产出：两个微基准可编译、可运行。
- [ ] **11/22 周日**：测微基准 baseline；确认“冲突布局 vs 非冲突布局”的差异；**Gate 1 评审**。
  - 产出：`results/raw/microbench-baseline.csv`；Gate 1 记录。

## 第 2 周：原型实现（11/23–11/29）

- [ ] **11/23 周一**：实现 L1i 模型与热函数分析；打印每个 set 的热 line 数/超额；写单元测试。
  - 产出：analysis 可独立运行，统计可解释。
- [ ] **11/24 周二**：实现代价函数 + 局部搜索；先只输出顺序，不改 binary；加确定性 seed。
  - 产出：`--print-cache-order` 或等价调试输出。
- [ ] **11/25 周三**：接进 BOLT pass pipeline；用 `setIndex` 真正重排；跑通第一个 binary。
  - 产出：`--cache-conflict-refine` 首次生效。
- [ ] **11/26 周四**：修 correctness：符号/relocation/hot-cold/huge page/函数索引；加断言；跑 3 个 binary。
  - 产出：3 个 binary 输出可运行，功能输出一致。
- [ ] **11/27 周五**：微基准调参；做 `weight=0` 消融；确认无收益时保持原序。
  - 产出：首条“冲突代价 vs 运行时”曲线。
- [ ] **11/28 周六**：跑第一个真实负载；对比开关关/开；记录预测冲突与实测 `L1-icache-load-misses`。
  - 产出：`results/raw/real-1.csv`。
- [ ] **11/29 周日**：重构、补 lit test 骨架、midpoint demo；**Gate 2 评审**。
  - 产出：可演示原型 + Gate 2 记录。

## 第 3 周：实验、消融、无回退（11/30–12/06）

- [ ] **11/30 周一**：扩到 3 个真实负载；检查 profile 覆盖率、stale profile、采样量。
  - 产出：3 个负载稳定可跑。
- [ ] **12/01 周二**：15 次 A/B 随机交替；统计中位数、95% CI、effect size。
  - 产出：主结果 v1。
- [ ] **12/02 周三**：敏感性分析：L1i 大小/ways/line、冲突权重、最大移动距离、迭代次数。
  - 产出：敏感性表 + 图。
- [ ] **12/03 周四**：无回退测试：开关关闭、负负载、功能回归、`--check-encoding`。
  - 产出：`docs/no-regression.md`。
- [ ] **12/04 周五**：code review、clang-format、`ninja check-bolt`、补 lit 测试。
  - 产出：测试全绿。
- [ ] **12/05 周六**：重跑真实负载；冻结原始 CSV；记录机器/内核/CPU/cache 参数。
  - 产出：`results/raw/` 完整。
- [ ] **12/06 周日**：**Gate 3 评审**：真实增益是否够？是否切 B？
  - 产出：Gate 3 记录 + 决策。

## 第 4 周：固化、文档、Docker（12/07–12/13）

- [ ] **12/07 周一**：冻结核心算法；砍掉未完成 stretch；不再加新想法。
  - 产出：feature freeze。
- [ ] **12/08 周二**：强化 correctness：assert/ASAN、无 profile、stripped binary、异常输入。
  - 产出：无 crash，边界测试记录。
- [ ] **12/09 周三**：最终实验矩阵；3 次独立 session；数据冻结。
  - 产出：`results/final/`。
- [ ] **12/10 周四**：生成图表、消融、case study。
  - 产出：`results/figures/`。
- [ ] **12/11 周五**：写设计文档全文（问题/设计/实现/实验/局限/复现）。
  - 产出：`docs/design.md` v1。
- [ ] **12/12 周六**：Docker 干净环境重建；从零跑通 `run_all.sh`；修依赖/路径。
  - 产出：clean-run log + 镜像说明。
- [ ] **12/13 周日**：patch 清理、commit message、README、license；**Gate 4**。
  - 产出：release candidate。

## 第 5 周：审查、提交（12/14–12/19）

- [ ] **12/14 周一**：按评分 rubric 自审；请同学/师兄 review；列问题清单。
  - 产出：review notes。
- [ ] **12/15 周二**：修文档/代码问题；smoke test。
  - 产出：rc2。
- [ ] **12/16 周三**：最终全量验证；记录环境/日志；确认 Docker 从零可复现。
  - 产出：final logs。
- [ ] **12/17 周四**：code freeze；`git format-patch`；打 tag；上传 GitHub/网盘；隐身窗口测链接。
  - 产出：submission candidate。
- [ ] **12/18 周五**：**提前提交**；确认回执/权限。
  - 产出：submitted。
- [ ] **12/19 周六**：截止日只做应急修复；再次确认提交状态。
  - 产出：final confirmation。
- [ ] **12/20 周日**：缓冲，不依赖。

---

## 每日固定动作（15 分钟）

1. 早上写今天要验证的**一个假设**；
2. 晚上记录：跑了什么、数据在哪、结论是什么、明天做什么；
3. `git add -A && git commit -m "..."`；
4. 更新 `docs/decision-log.md`（如果有决策）；
5. 如果当天数据推翻假设，明确写“停止/转向”的理由。

## 每周固定动作

- 周一：检查本周 Gate 是否可达；
- 周三：检查实验数据是否够支撑结论；
- 周五：清理未提交改动，更新 README；
- 周日：写周报，更新 plan 的勾选状态。

## 进度落后时的裁剪顺序

1. 砍 padding / cache coloring；
2. 砍 BTB 第二维；
3. 砍第二个微架构；
4. 砍到 2 个真实负载；
5. 仍不够 → 切备选 B，保 patch + Docker + 文档。
