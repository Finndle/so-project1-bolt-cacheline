# 交付 Rehearsal（2026-12-08）

## 1. 本地 clone + Docker

从本地仓库 clone 到临时目录，构建：

```text
bolt-data-align:rehearsal-1208
```

20 次 A/B：

```text
median reorder=0.081040s
median align=0.077794s
gain=4.00%
```

功能输出一致：

```text
reorder values: 1249999975000001 1249999975000002
align values:   1249999975000001 1249999975000002
```

证据：`results/raw/docker-rehearsal-2026-12-08.txt`

## 2. GitHub 远端

再次尝试远端 clone，5 分钟仍停在 `.git`，pack 未传输，已停止。

此前远端 clean-room 结果仍有效；本次用本地 clone 代替。

## 3. 结论

12/08 交付 rehearsal 通过：

- Docker build/run 正常；
- 功能输出一致；
- 20 次 A/B 提升 4.00%；
- 当前 HEAD 可复现。

剩余：

1. 12/09 检查 GitHub tag/权限；
2. 12/10–12/14 freeze；
3. 12/14 打 `v1.0-submission`；
4. 12/15 提交。
