# 课程要求与交付物映射

| 课程要求 | 本项目对应内容 | 证据 |
|---|---|---|
| 基于主线最新 BOLT | LLVM commit `5bd538799a5dccc133375554b279cb5f34e772d5` | `docs/bolt-commit.txt` |
| 主线没有的新优化 | `ReorderData` 新增 code-refs 热度 + cache-line 对齐；主线只有 memory-profile 驱动的 `-reorder-data`，且仅有 TODO 注释、无实现/选项 | `patch/0001-BOLT-data-align-prototype.patch` |
| BOLT 选项控制 | `--reorder-data-code-refs`、`--reorder-data-cache-line-align`、`--reorder-data-cache-line-size` | `bolt -help`；`docs/design.md` |
| 明确有效负载 | 多线程 + hot writable globals + false sharing | `docs/phase2-experiments.md`、`docs/phase3-extensions.md` |
| 明确无效负载 | 单线程、只读数据、小 working set、无 hot writable data | `docs/09-f-prototype.md` 负负载 |
| 代码实现 | `ReorderData.h/.cpp` + lit 测试 | patch、`tests/` |
| 实验数据证明效果 | 2 线程 2.75%–4.0%；4 线程 6.44%；8 线程 20.07%–23.33%；Docker 3.78%–4.55% | `results/raw/`、`docs/final-report.md` |
| 不满足条件无功能/性能回退 | 选项默认关闭；容量不足回退；compute-bound 负负载布局不变 | `docs/09-f-prototype.md`、`docs/phase2-experiments.md` |
| 代码 patch | 可应用到固定 BOLT commit | `patch/0001-BOLT-data-align-prototype.patch` |
| Docker | patched `llvm-bolt` + runtime libs + benchmark + `run.sh` | `docker/` |
| 设计文档 | 问题、设计、实现、实验、局限性 | `deliverables/BOLT-cacheline-design.docx`、`.pdf`；`docs/design.md` 为 Markdown 源 |
| 创新性 | 代码引用热度 + cache-line 对齐组合；主线无此策略 | patch、设计文档 |
| 正确性 | 输出值一致；lit 测试；容量保护 | `tests/`、`results/raw/` |
| 优化效果 | 见上，CI 下界 >2% | 结果 CSV |
| 完备性 | 原生/BOLT/Docker/clean-room/远端 clone/负负载/消融 | `docs/`、`results/` |
| 规范性 | 固定 commit、patch、可复现脚本、文档 | 仓库结构 |

## 提交方式

- GitHub：`https://github.com/Finndle/so-project-bolt-layout`
- 分支：`main`
- 最终 tag：待 12/17 创建 `v1.0-submission`

## 说明

- 答辩 PPT 不是课程硬性要求，仅作为可选材料保留；
- 主要交付物是 patch、Docker、设计文档三件套。
