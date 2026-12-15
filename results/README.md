# 实验数据索引

## 主实验

| 数据 | 文件 |
|---|---|
| 2线程四组消融，30轮 | `raw/false-sharing-matrix-2026-11-19.csv` |
| 4线程短负载 | `raw/false-sharing-4threads-2026-11-24.csv` |
| 8线程短负载第一轮 | `raw/false-sharing-8threads-2026-11-25.csv` |
| 8线程短负载第二轮 | `raw/false-sharing-8threads-2-2026-11-25.csv` |
| 单线程100轮 | `raw/one-thread-100-2026-12-10.txt` |

## 参数与边界

| 数据 | 文件 |
|---|---|
| 64B/128B/256B 敏感性 | `raw/cacheline-64-2026-11-24.csv` 等 |
| 72B/73B/160B 容量边界 | `raw/small-section-2026-12-11.txt` |
| 最终自检 | `raw/final-check-2026-12-14.txt` |

## Docker

| 数据 | 文件 |
|---|---|
| Docker 尾部输出 | `raw/docker-tail-2026-12-01.txt` |
| hardening | `raw/docker-f-hardening-2026-11-30.txt` |
| 离线镜像最终运行 | `raw/docker-slim-final2-2026-12-10.txt` |
| 远端 clean-room | `raw/docker-f-remote-clean-2026-11-23.txt` |

## 实验记录

- `phase2-experiments.md`：2线程主实验、四组消融、对照负载和置信区间；
- `phase3-extensions.md`：4/8线程、长负载和 cache-line 敏感性。

## 说明

- `raw/` 保留主要实验的原始测量数据；部分扩展实验通过报告中的逐轮样本、终端截图及汇总结果提供依据；
- 部分早期候选方案和重复日志已归档，不随提交版本发布；
- 结果受宿主负载和频率影响，表中的数值是特定环境下的中位数。
