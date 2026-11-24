# Phase 2 实验矩阵（2026-11-19 / 2026-11-21）

## 1. 目的

在 Phase 1 冻结的 binary/patch 上，分离：

- BOLT 普通数据重排（`reorder`）；
- code-refs 热度 + cache-line 对齐（`align`）；
- 只有对齐、没有热度（`alignonly`）；
- 不做数据重排的 baseline（`base`）。

## 2. 配置

- BOLT：`/root/llvm-project/build-bolt2/bin/llvm-bolt`
- binary SHA256：`a8f58321...`
- patch SHA256：`af2c6484...`
- profile：`/tmp/prof.fdata`，由同一个 `adjacent` instrumentation 生成；
- 每个版本运行 30 次，按 `base, reorder, align, alignonly` 顺序交错；
- 指标：程序内部 CLOCK_MONOTONIC wall time。

## 3. 数据布局

| 版本 | `a` | `b` | 说明 |
|---|---:|---:|---|
| base | 0x404080 | 0x404088 | 原始相邻 |
| reorder | 0x801000 | 0x801010 | 数据重排，同一 cache line |
| align | 0x801000 | 0x801040 | 64B 分开 |
| alignonly | 0x404080 | 0x404088 | 无 hotness，布局不变 |

## 4. 结果

30 次交错测量：

| 版本 | 中位数 | 均值 |
|---|---:|---:|
| base | 0.08972s | 0.09033s |
| reorder | 0.08999s | 0.09121s |
| align | 0.08634s | 0.08641s |
| alignonly | 0.09021s | 0.09032s |

相对变化：

- `reorder` vs `base`：约 -0.3%，无收益；
- `align` vs `reorder`：约 4.06%；
- `align` vs `base`：约 3.77%；
- `alignonly` vs `base`：约 -0.55%，噪声，无效果。

`align` vs `reorder` 的 bootstrap 95% CI（中位数提升）：

```text
4.00% [2.93%, 5.17%]
```

## 5. 结论

1. 单纯做数据重排（`reorder`）不够，热 data 仍可能在同一 cache line；
2. cache-line 对齐必须依赖 code-refs 热度：
   - 没有热度时 `alignonly` 的布局完全不变；
3. 两者结合后，主结果稳定在 3.8%–4.1%，CI 下界 > 2%；
4. Phase 1 冻结的 binary 与 patch 可复现该结果。

## 6. 证据

- `results/raw/false-sharing-matrix-2026-11-19.csv`
- `results/raw/false-sharing-bolt-50-2026-11-19.csv`
- `results/raw/false-sharing-bolt-guard-2026-11-18.csv`

## 6.5 SQLite 真实负载尝试

尝试用 `-jump-tables=basic` 让 SQLite 的 data reorder 生效，但 BOLT 仍然输出：

```text
BOLT-INFO: forcing -jump-tables=move as PIC jump table was detected
BOLT-WARNING: jump table support must be basic for data reordering to work.
```

因此 SQLite 的 data reorder 被跳过，无法作为本优化的真实负载证据；已记录为限制，不阻塞微基准结论。

## 7. Clean-room Docker

已完成（2026-11-21）：

- 从本地仓库 `git clone` 出干净目录；
- 使用 `mirrors.aliyun.com` 加速 apt 后，`docker build` 成功；
- clean-room 镜像：`bolt-data-align:cleanroom`，ID `e9fe25ab3362`，462MB；
- 20 次 A/B：`median reorder=0.080251s align=0.076867s gain=4.22%`；
- 数据布局：`a=0x801000, b=0x801010`（reorder）/`b=0x801040`（align）；
- 功能输出一致。

证据：`results/raw/docker-f-cleanroom-2026-11-21.txt`
