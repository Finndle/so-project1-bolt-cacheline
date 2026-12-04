# 提交检查清单

## 必需交付物

- [x] 代码 patch：`patch/0001-BOLT-data-align-prototype.patch`
- [x] Docker：`docker/Dockerfile`、`docker/run.sh`、`docker/artifacts/`
- [x] 设计文档：`docs/design.md`
- [x] 实验结果：`results/raw/` 下的 CSV / 日志
- [x] BOLT 版本固定：`docs/bolt-commit.txt`

## Patch 检查

- [x] `git apply --check` 在干净 LLVM worktree 上通过；
- [x] 只修改 `ReorderData.h/.cpp` + 新增 lit 测试；
- [x] 新选项默认关闭；
- [x] git apply --check 在干净 LLVM worktree 上通过；
- [x] 在最终 LLVM commit 上重新 build（当前 build-bolt2 已使用该 patch）；
- [ ] 如果提交前修改 patch，重新跑一次微基准。
- [x] 小 .data 无 padding 场景不 abort（容量保护已验证）。

## Docker 检查

- [x] `docker build` 成功；
- [x] `docker run` 成功；
- [x] 镜像内含 `llvm-bolt` 与 BOLT runtime libs；
- [x] 功能输出一致；
- [x] 20 次 A/B 输出；
- [x] 从本地干净 clone 重新 build（2026-11-21，Alibaba apt mirror）；
- [x] 从 GitHub 远端 clone 重新 build（2026-11-23，`bolt-data-align:remote-clean`，4.05%）；
- [ ] 记录镜像 digest。

- [x] BOLT 版本口径已确认：按项目开始时最新版；
- [x] AI 使用规则已确认：AI 辅助选题，作者审核/调研/参与。

## 文档检查

- [x] 问题描述；
- [x] 优化设计；
- [x] 实现细节；
- [x] 实验验证（原生、BOLT、Docker、负负载、消融）；
- [x] 局限性（`.bss`、section slack、jump table、无真实服务负载）；
- [x] 复现命令。

## 提交前

- [ ] 工作区干净；
- [ ] GitHub 链接可访问；
- [ ] tag `v1.0-submission` 指向最终 commit；
- [ ] README 中链接指向 tag，而不是 `main`；
- [ ] 如果仓库是 private，确认老师/助教可访问；
- [ ] 12/14 打最终tag，12/15提交；12/16–12/20只做应急。
