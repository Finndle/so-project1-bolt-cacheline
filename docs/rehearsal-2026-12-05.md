# 交付 Rehearsal（2026-12-05）

## 1. 本地检查

`scripts/final-check.sh` 通过：

- 文档链接全部有效；
- patch/binary 哈希正确；
- clean-room 镜像可运行；
- 20 次 A/B：

```text
median reorder=0.081988s
median align=0.078935s
gain=3.72%
```

证据：`results/raw/final-check-2026-12-05.txt`

## 2. GitHub 远端

尝试从 GitHub 重新 clone：

```text
fatal: unable to access ... Failed to connect to github.com port 443
```

本次网络未通，未能重新 clone。

此前 2026-11-23 已从 GitHub 远端 clone 并构建
`bolt-data-align:remote-clean`，20 次 A/B 约 4.05%；之后代码只有文档变更，
远端验证仍然有效。

## 3. 当前 tag

- `v1.0-rc1`
- `v1.0-rc2`
- `v1.0-rc3`
- `v1.0-rc4`

最终 `v1.0-submission` 计划 12/14 创建。

## 4. 结论

本地交付链路通过；远端 clone 因网络暂缓，不阻塞 12/15 提交。
