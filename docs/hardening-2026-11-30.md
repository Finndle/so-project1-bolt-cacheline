# 交付硬化记录（2026-11-30）

## 1. 目的

提前执行时间线中 12/02–12/04 的硬化任务：

- 从 GitHub 远端重新 clone；
- 构建新的 Docker 镜像；
- 多轮验证，确认无回退。

## 2. 远端 clone

```bash
git clone --depth 1 --single-branch \
  https://github.com/Finndle/so-project1-bolt-cacheline.git
```

- 成功；
- commit：`bddd6ff docs: fill 12/01-12/09 hardening window`；
- 包含 52MB patched `llvm-bolt`。

## 3. Docker 构建

```text
bolt-data-align:hardening
ID: b36101cac617
Size: 462MB
```

构建使用远端 clone，不是本地工作区。

## 4. 结果

### 首轮 20 次

```text
median reorder=0.082736s
median align=0.079380s
gain=4.06%
```

### 连续 3 轮

| 轮次 | 提升 |
|---|---:|
| 1 | 5.00% |
| 2 | 3.78% |
| 3 | 4.58% |

功能输出一致。

证据：

- `results/raw/docker-f-hardening-2026-11-30.txt`
- `results/raw/hardening-rounds-2026-11-30.txt`

## 5. Patch 审计

- patch SHA256 未变：
  `af2c64844dd0ccc96ad97eb54ad11eb79f7a737625aea0eca98a650f4e2abd5b`
- 只包含 `ReorderData` + lit 测试；
- `.bss` 实验已回退，不在 patch 中；
- 干净 worktree `git apply --check` 通过。

## 6. 结论

- GitHub 远端 clone → Docker build → A/B 全链路通过；
- 3 轮结果 3.78%–5.00%，无回退；
- 12/02–12/04 硬化任务提前完成；
- 后续只做答辩/文档/final tag。
