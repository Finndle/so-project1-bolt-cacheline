# BOLT Cache-line-Aligned Writable Data Layout

> 课程项目：基于 LLVM BOLT 的 writable data cache-line 对齐优化。
> 状态：**已完成 BOLT-level 验证，Docker 可复现；2线程约4%，4线程5.8%–6.44%，8线程18%–27%。**
>
> 提交材料与一键运行说明见 [SUBMISSION.md](SUBMISSION.md)。
>
> 离线镜像：`docker load -i docker/bolt-data-align-slim.tar.gz && docker run --rm bolt-data-align:slimflat-final`。

## 1. 项目一句话

在 LLVM BOLT 的 `ReorderData` 上增加：

- **代码引用热度分析**：从热函数的 data 引用推导 writable data 的 hotness；
- **64B cache-line 对齐**：把 hot writable globals 分开到不同 cache line，减少 false sharing。

工作名：**F = Cache-line-aligned Writable Data Layout**。

## 2. 结果

### BOLT-level

| 实验 | reorder | align | 提升 |
|---|---:|---:|---:|
| 干净构建，30 次 | 0.0791s | 0.0762s | **3.7%** |
| 加容量保护，30 次 | 0.0800s | 0.0778s | **2.75%** |
| Docker 20 次 | 0.0831s | 0.0794s | **4.55%** |
| Phase 2 矩阵 30 次 | 0.0900s | 0.0863s | **4.00%**（CI 2.93–5.17） |
| clean-room Docker 20 次 | 0.0803s | 0.0769s | **4.22%** |
| 4 线程 / 4 globals 20 次 | 0.0419s | 0.0392s | **6.44%** |
| 8 线程 / 8 globals 20 次 | 0.0222s | 0.0178s | **20.07%** |

### 原生参考

| 版本 | 中位数 |
|---|---:|
| 相邻 globals | 0.0896s |
| 64B 对齐 | 0.0857s |

约 4.4%。

## 3. 优化设计

### 问题

BOLT 原来的 `ReorderData` 依赖 memory profile；普通 BOLT instrumentation profile 没有 data access 信息，导致 data hotness 为 `0/0 events`。

### 设计

1. `--reorder-data-code-refs`：
   - 扫描热函数指令中的 data symbol 操作数；
   - 按基本块执行次数累加 `BinaryDataCounts`。
2. `--reorder-data-cache-line-align`：
   - 对 writable section 的 hot symbol 按 64B 对齐；
   - 容量不足时回退到原对齐，避免 abort。
3. 默认关闭；不满足条件时保持原布局。

### 有效/无效场景

- 有效：多线程、hot writable globals 存在 false sharing；
- 无效：单线程、只读数据、hot data 工作集很小。

## 4. Docker

```bash
docker build -f docker/Dockerfile -t bolt-data-align:latest .
docker run --rm bolt-data-align:latest
```

镜像包含：

- patched `llvm-bolt`；
- `libbolt_rt_instr.a` / `libbolt_rt_hugify.a`；
- false-sharing benchmark；
- 一键 profile + A/B 脚本。

详见 [docker/README.md](docker/README.md)。

## 5. 目录

```text
.
├── README.md
├── bench/
│   └── false_sharing_data.c
├── docker/
│   ├── Dockerfile
│   ├── run.sh
│   ├── README.md
│   └── artifacts/          # patched llvm-bolt + BOLT runtime libs
├── docs/
│   ├── 00-scope.md
│   ├── 01-candidates.md
│   ├── 02-novelty.md
│   ├── 04-benchmarks.md
│   ├── 05-b-feasibility.md
│   ├── 06-c-feasibility.md
│   ├── 07-d-feasibility.md
│   ├── 08-new-directions.md
│   ├── 09-f-prototype.md
│   ├── decision-log.md
│   └── plan.md
├── patch/
│   └── 0001-BOLT-data-align-prototype.patch
├── tests/
│   └── reorder-data-cache-line-align.c
├── results/raw/
└── scripts/
```

## 6. 快速开始（WSL）

```bash
wsl -d Ubuntu-22.04
cd /mnt/e/first_year_master/system_optimize/SO-project1
source scripts/wsl-env.sh
bash scripts/run-data-align4.sh
```

## 7. 固定版本

- LLVM commit：`5bd538799a5dccc133375554b279cb5f34e772d5`
- BOLT：LLVM 24.0.0git
- 构建：Release + assertions，`/root/llvm-project/build-bolt2`

## 8. 已知限制

- 当前只支持 `.data`，`.bss` 不被 `ReorderData` 接受；
- benchmark 用 `.data` 尾部 4KB padding 提供 section slack；
- SQLite 因 jump table 模式没有启用 data reorder，尚未做真实负载验证；
- 尚未补 lit 测试。

## 9. 文档

- [最终报告](docs/final-report.md)
- [课程要求与交付物映射](docs/submission-mapping.md)
- **设计文档（提交版）**：[Word](deliverables/BOLT-cacheline-design.docx) / [PDF](deliverables/BOLT-cacheline-design.pdf)
- [设计文档 Markdown 源](docs/design.md)
- [时间线更新](docs/timeline-update.md)
- [提交检查清单](docs/submission-checklist.md)
- [课程要求核对](docs/requirements-audit.md)
- [Phase 1 冻结记录](docs/phase1-freeze.md)
- [Phase 3 扩展实验](docs/phase3-extensions.md)
- [答辩提纲](docs/presentation-outline.md)
- 可选答辩材料：[PPT](deliverables/BOLT-cacheline-defense.pptx) / [PDF](deliverables/BOLT-cacheline-defense.pdf)
- [交付 Rehearsal](docs/rehearsal-2026-11-30.md)
- [交付硬化记录](docs/hardening-2026-11-30.md)
- [12/05 Rehearsal](docs/rehearsal-2026-12-05.md)
- [Patch 审计](docs/patch-audit-2026-12-07.md)
- [12/08 Rehearsal](docs/rehearsal-2026-12-08.md)
- [发布检查 12/09](docs/release-check-2026-12-09.md)
- [time 原始输出](results/raw/time-evidence-2026-12-01.txt)
- [v1.0-rc1 Release Notes](docs/release-notes-v1.0-rc1.md)
- [F 原型与结果](docs/09-f-prototype.md)
- [设计候选](docs/01-candidates.md)
- [决策日志](docs/decision-log.md)
- [基准](docs/04-benchmarks.md)
- [Docker](docker/README.md)
