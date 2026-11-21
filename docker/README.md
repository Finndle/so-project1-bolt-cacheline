# Docker 复现环境

## 1. 内容

镜像包含：

- patched `llvm-bolt`（LLVM 24.0.0git，Release + assertions）；
- `libbolt_rt_instr.a` / `libbolt_rt_hugify.a`；
- false-sharing 测试负载 `bench/false_sharing_data.c`；
- `docker/run.sh`：编译负载 → 采 profile → 生成 reorder/align 两个 binary → 20 次 A/B。

## 2. 构建

```bash
docker build -f docker/Dockerfile -t bolt-data-align:latest .
```

镜像大小约 **482MB**。

默认使用 mirrors.aliyun.com 加速 apt；如在其它网络环境，可覆盖：

`ash
docker build --build-arg APT_MIRROR=archive.ubuntu.com -f docker/Dockerfile -t bolt-data-align:latest .
`

## 3. 运行

```bash
docker run --rm bolt-data-align:latest
```

输出包括：

- `llvm-bolt --version`；
- 数据 symbol 地址：
  - reorder：`a=0x801000`、`b=0x801010`（同一 cache line）；
  - align：`a=0x801000`、`b=0x801040`（64B 分开）；
- 20 次 A/B 与中位数。

在本机 Docker 上实测：

```text
median reorder=0.083136s align=0.079356s gain=4.55%
```

从干净 `git clone` 构建的 clean-room 镜像（`bolt-data-align:cleanroom`，462MB）：

```text
median reorder=0.080251s align=0.076867s gain=4.22%
```

完整输出：

- `results/raw/docker-f-run-2026-11-18.txt`

## 4. 说明

- 镜像内使用预编译的 patched `llvm-bolt`，不是每次从 LLVM 源码重编；
- 源码 patch 在 `patch/0001-BOLT-data-align-prototype.patch`；
- 运行时需要 `/usr/local/lib/libbolt_rt_instr.a`，Dockerfile 已复制；
- 测试负载依赖 `.data` 末尾的 4KB padding 给 alignment 留 section slack；
- 当前只支持 `.data`，`.bss` 尚未支持。
