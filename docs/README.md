# 文档索引

## 设计与背景

- `02-novelty.md`：与 BOLT 主线的差异说明；
- `03-environment.md`：构建与运行环境；
- `bolt-commit.txt`：固定的 LLVM 基线；
- `decision-log.md`：选题和方案取舍记录。

## 实验记录

- `phase2-experiments.md`：主实验、消融和对照负载；
- `phase3-extensions.md`：4/8线程、长负载和 cache-line 敏感性。

## 历史候选

- `05-b-feasibility.md` 至 `08-new-directions.md`：早期候选方案的可行性验证，
  用于说明为什么最终选择 cache-line 对齐。正式实现和结论以设计文档为准。

本目录保留部分历史设计与实验记录，其中涉及的早期候选方案、探索脚本及中间数据已归档。
正式提交材料、复现方式和结论以仓库根目录 README 与设计报告为准。
