# v1.0-rc1 / v1.0-rc2 Release Notes

- 日期：2026-11-22
- 状态：Release Candidate，代码/算法自 Phase 1 起冻结
- 提交目标：2026-12-15

## 1. 交付内容

- BOLT patch：
  - code-refs data hotness；
  - writable data 64B cache-line 对齐；
  - 容量保护；
  - lit 测试。
- Docker：
  - `docker/Dockerfile`；
  - `docker/run.sh`；
  - patched `llvm-bolt` + runtime libs。
- 文档：
  - `docs/design.md`；
  - `docs/09-f-prototype.md`；
  - `docs/phase2-experiments.md`；
  - `docs/phase1-freeze.md`；
  - `docs/submission-checklist.md`。

## 2. 关键结果

| 实验 | 结果 |
|---|---:|
| 原生 aligned vs adjacent | 约 4.4% |
| BOLT 30 次 | 约 3.7% |
| BOLT 容量保护后 30 次 | 约 2.75% |
| Phase 2 矩阵 30 次 | 约 4.00%（CI 2.93–5.17） |
| Docker 20 次 | 约 4.55% |
| clean-room Docker 20 次 | 约 4.22% |
| 4 线程 / 4 globals | 约 6.44% |
| 8 线程 / 8 globals | 约 20.07%–23.33% |

机制结论：

- 单纯 `reorder` 无收益；
- 必须 `code-refs` + cache-line 对齐；
- 无 hot writable data 时布局不变。

## 3. 产物哈希

| 产物 | 值 |
|---|---|
| patch SHA256 | `af2c64844dd0ccc96ad97eb54ad11eb79f7a737625aea0eca98a650f4e2abd5b` |
| BOLT binary SHA256 | `a8f58321efcd1761e52599f5753f9778aab56948d2345835acb46b5b78cc986d` |
| clean-room image | `bolt-data-align:cleanroom` / `e9fe25ab3362` / 462MB |
| LLVM commit | `5bd538799a5dccc133375554b279cb5f34e772d5` |

## 4. 验证命令

```bash
# patch
git apply --check patch/0001-BOLT-data-align-prototype.patch

# Docker
docker build -f docker/Dockerfile -t bolt-data-align:latest .
docker run --rm bolt-data-align:latest
```

## 5. 已知限制

- `.bss` 不支持；
- 依赖原 section 有足够 slack；
- SQLite 因 jump table 模式未启用 data reorder；
- 未验证真实多线程服务；
- 无 PMU，无法报告硬 cache miss；
- Dockerfile 默认使用阿里云 apt 镜像，可用 `APT_MIRROR` 覆盖；
- clean-room 已从 GitHub 远端 clone 复核：`bolt-data-align:remote-clean`，20 次 A/B 约 4.05%。

## 6. 后续

- Phase 3：最终 patch/文档清理；
- Phase 4：远端 clone + Docker 复核；
- Phase 5：12/14 tag，12/15 提交；
- tag：`v1.0-rc1`。

## 7. 最终检查（2026-11-23）

- `scripts/final-check.sh` 通过；
- clean-room 镜像再次运行：`median reorder=0.079253s align=0.076364s gain=3.65%`；
- 证据：`results/raw/final-check-2026-11-23.txt`。

## 8. GitHub 远端 clean-room（2026-11-23）

- 从 `https://github.com/Finndle/so-project1-bolt-cacheline.git` 远端 clone；
- 远端 clone 构建镜像：`bolt-data-align:remote-clean`；
- 20 次 A/B：`median reorder=0.083142s align=0.079771s gain=4.05%`；
- 证据：`results/raw/docker-f-remote-clean-2026-11-23.txt`。

## 9. v1.0-rc2（2026-11-26）

新增 Phase 2.5 扩展实验：

- 4 线程 / 4 globals：约 6.44%；
- 8 线程 / 8 globals：约 20.07%–23.33%；
- cache-line size 64/128/256：3.42%–3.89%。

tag：`v1.0-rc2`。

## 10. v1.0-rc3（2026-12-03）

- 设计文档扩展到12页（摘要、章节重构、相关工作、有效性威胁、未来工作、参考文献）；
- 加入裁剪后的真实终端截图；
- 4/8线程长负载实验；
- 布局开销与原始样本附录；
- final-check：median reorder=0.081200s align=0.078421s gain=3.42%。

tag：1.0-rc3。
