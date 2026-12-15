# BOLT Cache-line-Aligned Writable Data Layout

系统优化课程项目1：在 LLVM BOLT 的 `ReorderData` 上增加可选的 writable data cache-line 对齐优化。

## 1. 提交材料

| 材料 | 文件 | 说明 |
|---|---|---|
| 代码 Patch | `patch/0001-BOLT-data-align-prototype.patch` | 实现、选项和 lit 测试 |
| Docker 镜像 | `docker/bolt-data-align-slim.tar.gz` | 含 `llvm-bolt`、测试负载和一键脚本 |
| 设计文档 | `51290713114 葛逸涛 系统优化课程项目1设计报告.pdf` | 11页，问题/设计/实现/实验/局限性 |

设计文档正文10页、附录1页，包含问题描述、优化设计、实现细节、实验验证、
局限性、有效性威胁和 AI 使用说明；Word 版本为 `51290713114 葛逸涛 系统优化课程项目1设计报告.docx`。

## 2. Docker 一键复现

推荐直接加载仓库内离线镜像：

```bash
git clone https://github.com/Finndle/so-project1-bolt-cacheline.git
cd so-project1-bolt-cacheline

docker load -i docker/bolt-data-align-slim.tar.gz
docker run --rm bolt-data-align:slimflat-final
```

如果使用 Apple Silicon Mac，需要加 `--platform linux/amd64`：

```bash
docker run --rm --platform linux/amd64 bolt-data-align:slimflat-final
```

离线镜像约60.8MiB，SHA256：

```text
b9af23e0ef95d72da72e769b1a32904e204b021c20a98a9e9f28711ff1ac1059
```

也可以从 Dockerfile 构建：

```bash
docker build -f docker/Dockerfile -t bolt-data-align .
docker run --rm bolt-data-align
```

运行结束会输出：

```text
reorder values: ...
align values:   ...
reorder median=... align median=... gain=...
```

检查点：

- 两版最终值一致；
- reorder 的 hot symbol 间距约16B，align约64B；
- 20轮中位数 align 低于 reorder。

## 3. 优化简介

BOLT 的 `ReorderData` 可按 profile 重排数据，但主线只有普通对齐。多线程程序里两个独立 writable globals 落在同一64B cache line 时，会互相拖慢。

本项目增加：

- `--reorder-data-code-refs`：从热函数代码引用推导 data hotness；
- `--reorder-data-cache-line-align`：对 writable hot data 做64B对齐；
- `--reorder-data-cache-line-size`：对齐大小，默认64。

默认关闭。容量不足时，整个 section 关闭对齐，避免越界或部分 padding 残留。

## 4. 实验结果

WSL2 Ubuntu 22.04，8 vCPU，BOLT 固定为 2026-11-02 的 LLVM 主线快照 `5bd538799a5d`。

| 负载 | 提升 |
|---|---:|
| 2线程，30轮 | 4.06% |
| 4线程短负载 | 6.44% |
| 4线程长负载（5轮） | 5.80% |
| 8线程短负载 | 20.07% / 23.33% |
| 8线程长负载（5轮） | 27.32% |
| Docker clean-room | 3.37%~5.00% |

单线程 hot globals 100轮未观察到可测性能回退；compute-bound 负载布局不变。
更完整的原始数据见 [results/README.md](results/README.md)。

## 5. Patch 应用

基线：2026-11-02 的 LLVM 主线快照 `5bd538799a5dccc133375554b279cb5f34e772d5`。

```bash
cd /root/llvm-project
git apply --check /path/to/0001-BOLT-data-align-prototype.patch
git apply /path/to/0001-BOLT-data-align-prototype.patch
```

Patch SHA256：

```text
2933971f5955d3d803ed6959e2722c4bf291d433f181367ec542b9c6470bac10
```

正式补丁只有 `0001-BOLT-data-align-prototype.patch`。

## 6. 仓库结构

```text
.
├── README.md
├── 51290713114 葛逸涛 系统优化课程项目1设计报告.docx
├── 51290713114 葛逸涛 系统优化课程项目1设计报告.pdf
├── patch/
├── docker/
│   ├── Dockerfile
│   ├── run.sh
│   ├── bolt-data-align-slim.tar.gz
│   └── artifacts/
├── bench/                  # 正式实验负载和边界用例
├── scripts/                # 复现、测量和检查脚本
├── results/
│   ├── README.md           # 数据索引
│   ├── phase2-experiments.md
│   ├── phase3-extensions.md
│   └── raw/                # 核心实验原始数据
└── figures/                # 报告图片
```

## 7. 实验环境与限制

- Docker 镜像用于一键复现核心优化实验；
- `scripts/` 中的扩展实验脚本保留开发环境配置，独立运行前需设置 `BOLT` 并生成相应测试负载；
- 扩展实验重新运行时输出到 `results/rerun/`，不覆盖 `results/raw/` 的原始记录；
- 只覆盖 `.data`；`.bss` 暂不支持；
- 实验以人工构造的 false-sharing 微基准为主，缺少成功真实应用验证；
- 没有 PMU，未直接测量 cache 一致性事件；
- Mac 跨架构运行只用于验证输出一致性，性能数字不与 WSL 原生结果直接比较。

这些限制在设计文档第5章有详细说明。

## 8. 快速自检

```bash
bash scripts/final-check.sh
```

开发环境中的自检项：

- 文档链接有效；
- patch 可应用；
- Docker 可运行；
- 20次 A/B 中位数有正向提升。

性能数字会受 CPU、虚拟化环境和系统调度影响；程序输出一致、布局生效比固定百分比更重要。
