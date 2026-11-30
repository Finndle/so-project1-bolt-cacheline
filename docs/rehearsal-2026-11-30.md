# 交付 Rehearsal（2026-11-30）

## 1. 目的

按最终提交标准，完整走一遍：

1. 仓库状态；
2. patch 可应用性；
3. Docker clean-room；
4. 结果复现；
5. 文档/tag。

## 2. 仓库状态

- `origin/main`：`0e8cfc6 docs: add defense presentation outline`
- 工作区干净；
- tags：
  - `f-phase1-freeze`
  - `v1.0-rc1`
  - `v1.0-rc2`

## 3. Patch

```text
patch/0001-BOLT-data-align-prototype.patch
SHA256 af2c64844dd0ccc96ad97eb54ad11eb79f7a737625aea0eca98a650f4e2abd5b
```

干净 worktree：

```text
git apply --check
PATCH_OK
```

## 4. Docker clean-room

使用已有 clean-room 镜像：

```text
bolt-data-align:cleanroom
e9fe25ab3362
462MB
```

20 次 A/B：

```text
median reorder=0.088680s
median align=0.085521s
gain=3.56%
```

功能输出一致。

证据：`results/raw/final-check-2026-11-30.txt`

## 5. GitHub 远端

- 2026-11-23 已从 GitHub 远端 clone 并构建 `bolt-data-align:remote-clean`，结果 4.05%；
- 2026-11-30 再次远端 clone 时网络 reset，未能重复；
- 代码/文档自 745c0c3 后只有文档变更，远端验证仍有效。

## 6. 交付 checklist

- [x] patch 可应用；
- [x] Docker build/run；
- [x] 功能输出一致；
- [x] clean-room 复现；
- [x] 设计文档；
- [x] 答辩提纲；
- [x] 结果 CSV；
- [x] GitHub 仓库；
- [ ] 最终 `v1.0-submission` tag（12/17）；
- [ ] 12/18 正式提交。

## 7. 结论

交付 rehearsal 通过；剩余只有最终 tag 和提交动作。
