# BOLT L1i 冲突感知热函数布局（CCAR）

> 课程项目工作区。当前状态：**Day 1 环境与查新已完成，选题尚未最终冻结**。
> 最终题目必须在第 1 周 Gate 1 通过“微基准 + 真实负载 baseline”后确认。

## 1. 项目一句话

在 LLVM BOLT 现有 `cdsort` 的调用图/页局部性排序之上，增加一个 **L1i set conflict（指令缓存组冲突）代价模型**，只对热函数做受约束的二次重排；只有预测冲突显著下降时才应用新顺序，否则保持原布局。

工作名：**CCAR = Cache-Conflict-Aware Refinement**。

## 2. 截止时间

- 课程要求：**2026-12-20 之前**提交。
- 项目目标：**2026-12-19（周六）完成提交**，12-20 只做应急缓冲。
- 当前日期：2026-11-16。

## 3. 当前环境状态

已确认：

- WSL2 **Ubuntu-22.04.5** 可用；
- 已有 BOLT Debug 构建：
  - `/root/llvm-project/build-bolt/bin/llvm-bolt`
  - LLVM `24.0.0git`，BOLT revision `5bd538799a5d`
  - source commit：`5bd538799a5dccc133375554b279cb5f34e772d5`
- Docker daemon 可用：Linux engine 29.9.3；
- `-instrument` → profile → optimize → run 的 smoke test 已跑通；
- **WSL 没有暴露 PMU**：`perf stat -e cycles,instructions` 不可用，profile 必须用 BOLT instrumentation。

记录：

- [`docs/bolt-commit.txt`](docs/bolt-commit.txt)
- [`docs/build-log.md`](docs/build-log.md)
- [`docs/03-environment.md`](docs/03-environment.md)
- smoke 证据：`results/raw/bolt-smoke-2026-11-16.txt`

## 4. 目录结构

```text
.
├── README.md
├── docs/
│   ├── 00-scope.md          # 范围、约束、成功标准
│   ├── 01-candidates.md     # 候选方案与评分
│   ├── 02-novelty.md        # BOLT 主线查新记录
│   ├── decision-log.md      # 关键决策与理由
│   ├── plan.md              # 33 天执行计划
│   ├── reading-list.md      # BOLT 源码/论文阅读清单
│   ├── 03-environment.md    # 构建环境审计
│   ├── build-log.md         # 构建日志
│   ├── bolt-commit.txt      # pinned LLVM/BOLT commit
│   └── day-00-2026-11-16.md # Day 0 记录
├── scripts/
│   ├── check-env.ps1        # Windows 环境自检
│   ├── check-env.sh         # Linux/Docker 环境自检
│   ├── wsl-env.sh           # WSL 内 BOLT 路径/版本
│   ├── wsl-probe.sh         # 只读环境/查新探测
│   ├── bolt-smoke.sh        # 端到端 BOLT smoke test
│   └── cache-metrics-smoke.sh
├── docker/                  # 镜像与复现环境（设计稿）
├── bench/                   # 微基准与真实负载脚本（待建）
├── patch/                   # 最终 git patch（待生成）
└── results/                 # 原始数据与图表（待填）
```

## 5. 快速开始（WSL）

```bash
# 1. 进入 WSL
wsl -d Ubuntu-22.04

# 2. 加载项目环境
cd /mnt/e/first_year_master/system_optimize/SO-project1
source scripts/wsl-env.sh
bolt_check

# 3. 端到端 smoke test
bash scripts/bolt-smoke.sh

# 4. 查新
bash scripts/wsl-probe.sh
```

正式实验前建议再建一个 **Release + assertions** 的 BOLT；当前是 Debug 构建。

## 6. 重要文档

- [项目范围](docs/00-scope.md)
- [候选方案](docs/01-candidates.md)
- [查新记录](docs/02-novelty.md)
- [决策日志](docs/decision-log.md)
- [33 天计划](docs/plan.md)
- [阅读清单](docs/reading-list.md)
- [构建环境审计](docs/03-environment.md)
- [构建日志](docs/build-log.md)
- [Day 0 完成记录](docs/day-00-2026-11-16.md)
- [Day 1 完成记录](docs/day-01-2026-11-16.md)
- [基准负载设计](docs/04-benchmarks.md)

## 7. 当前下一步

1. 写冲突微基准 `bench/cache_conflict.cpp` 和负基准 `bench/cache_fit.cpp`；
2. 用 `-instrument` 采 profile，跑 baseline BOLT；
3. 准备至少 2 个真实负载（SQLite / clang 固定语料）；
4. Gate 1：确认微基准能测出冲突信号，或切换到备选方案 B；
5. Gate 1 通过后再写正式 pass 代码。

## 8. 学术规范

本项目按课程要求执行：AI 可用于查资料、读源码、调试、生成测试骨架和文档润色，但**不直接把 AI 生成的优化方案或代码作为最终成果**。所有关键设计、实验和结论需由作者本人验证，并记录在 `docs/decision-log.md`。
