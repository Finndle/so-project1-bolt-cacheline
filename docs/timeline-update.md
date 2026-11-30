# 时间线更新（2026-11-30）

## 1. 当前进度

- Phase 1：已完成（11/19）；
- Phase 2：已完成（11/29）；
- Phase 2.5：已完成（11/26）；
- Phase 3：主体已完成（12/01）；
- 当前提前量：约 1 周。

提前不等于停等，12/01–12/08 安排为**低风险硬化窗口**。

## 2. 修订后的阶段

| 阶段 | 时间 | 内容 |
|---|---|---|
| Phase 1 | 11/19–11/22 | 冻结 F |
| Phase 2 | 11/23–11/29 | 主实验、消融、负负载 |
| Phase 2.5 | 11/24–11/30 | 4/8 线程、cache-line 敏感性 |
| Phase 3 | 12/01–12/08 | 最终文档 + 交付硬化 |
| Phase 4 | 12/09–12/14 | 远端复核、rehearsal |
| Phase 5 | 12/15–12/18 | 修问题、code freeze、提交 |
| **提交** | **12/18** | 不变 |

## 3. 12/01–12/09 具体安排

### 12/01（已完成）

- 最终报告 `docs/final-report.md`；
- Phase 3 标记完成；
- 推送 main。

### 12/02

- 从 GitHub 远端重新 clone；
- 用最新 Dockerfile 构建 `bolt-data-align:final-check`；
- 运行 20 次 A/B，确认 >2%。

### 12/03

- 在干净 LLVM worktree 上再次 `git apply --check`；
- 检查 patch 是否只含 `ReorderData` + lit 测试；
- 确认没有 `.bss` 实验残留。

### 12/04

- 跑 3 轮 final-check（不同宿主负载）；
- 记录 median/CI；
- 与已有结果对比，确认没有回退。

### 12/05

- 准备答辩 slides；
- 按 `docs/presentation-outline.md` 做一次 10 分钟试讲；
- 演示 `docker run --rm bolt-data-align:latest`。

### 12/06

- 文档链接检查：README、design、final-report、phase3-extensions；
- 更新结果表格；
- 检查 GitHub 仓库大小/tag/README 首页。

### 12/07

- 交付 rehearsal：
  - 远端 clone；
  - Docker build/run；
  - 检查 `v1.0-rc2` 与最终文档；
- 记录 rehearsal 结果。

### 12/08

- RC freeze：
  - 不再改代码/文档；
  - 只允许修链接/错别字；
  - 生成 `v1.0-submission` candidate 说明。

### 12/09

- Phase 4 开始：
  - 远端复核；
  - 提交材料整理；
  - 12/14 前完成 submission candidate。

## 4. 低风险原则

12/01–12/08 只做：

- 复现；
- 文档；
- 演示；
- 链接/哈希检查；
- 修明显错误。

不做：

- 新优化；
- `.bss` 支持；
- 大改 Docker；
- 重新设计实验。

## 5. 裁剪顺序

如果时间不够，按顺序砍：

1. 额外演示材料；
2. 多轮 final-check；
3. 真实负载；
4. `.bss` 支持（已证明不可行）；
5. 只保留微基准 + Docker + 设计文档。

## 6. 关键风险

- GitHub 网络不稳定，push/clone 可能失败；
- Docker 基镜像拉取慢，需要 `APT_MIRROR`；
- `.bss` 不支持；
- 真实服务负载未验证；
- 52MB binary 接近 GitHub 推荐单文件上限。

## 7. 结论

12/01–12/09 不是空档，而是**交付硬化窗口**：

- 12/01–12/04：复现与验证；
- 12/05–12/06：答辩与文档；
- 12/07–12/08：rehearsal 与 freeze；
- 12/09 起进入正式交付。
