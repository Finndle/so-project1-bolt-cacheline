# Phase 1 冻结记录（2026-11-19）

## 1. 冻结对象

- 题目：**F — BOLT writable data cache-line 对齐**
- 算法实现：冻结，不再改 `ReorderData` 逻辑
- 允许的后续改动：
  - 文档、README；
  - 实验脚本；
  - 不影响语义的构建/路径修正；
  - 修复已证实 bug，但必须重新跑完整 A/B。

## 2. 冻结产物

| 产物 | 值 |
|---|---|
| BOLT binary SHA256 | `a8f58321efcd1761e52599f5753f9778aab56948d2345835acb46b5b78cc986d` |
| patch SHA256 | `af2c64844dd0ccc96ad97eb54ad11eb79f7a737625aea0eca98a650f4e2abd5b` |
| Docker image ID | `35323e3e3941`（直接构建）；clean-room `e9fe25ab3362` |
| Docker image size | 482MB；clean-room 462MB |
| LLVM/BOLT commit | `5bd538799a5dccc133375554b279cb5f34e772d5` |

## 3. 已验证项

- [x] 原生 adjacent vs aligned：约 4.4%；
- [x] BOLT-level：2.75%–3.7%，50 次样本 8.29%；
- [x] Docker：4.55%；
- [x] 功能输出一致；
- [x] 关闭 `code-refs` 时 `0/0 events`，布局不变；
- [x] compute-bound 负负载无数据布局变化；
- [x] 无 4KB padding 的小 `.data` 不 abort；
- [x] patch 在干净 worktree `git apply --check` 通过；
- [x] lit 测试手工 `FileCheck` 通过；
- [x] Docker build/run 成功。

## 4. 已知限制

- `.bss` 不支持（`BOLT-ERROR: Section .bss not supported`）；
- benchmark 用 4KB padding 提供 section slack；
- SQLite 因 jump table 模式没有启用 data reorder；
- 真实多线程服务负载未验证；
- 没有 PMU，无法报告硬 cache miss 计数；
- 未跑 `llvm-lit` 全量 BOLT test suite（本构建未启用 test suite）。

## 5. Freeze 决策

1. 不再增加 `.bss` 支持；
2. 不再调整对齐算法；
3. 后续只做：
   - Phase 2 的重复实验/消融；
   - 文档和 Docker 的清洁验证；
   - 最终 patch/tag。
4. 如发现 crash/错误结果，允许修复，但必须：
   - 更新 patch；
   - 重新跑 30 次 A/B；
   - 更新本文件。

## 6. 后续阶段

- 2026-11-22：创建 `v1.0-rc1` tag；

- Phase 2（11/23–11/29）：正式实验矩阵；
- Phase 3（11/30–12/06）：代码/文档定稿；
- Phase 4（12/07–12/13）：交付验证；
- Phase 5（12/10–12/14）：缓冲；
- 12/14 打最终tag，12/15提交。
