# Docker 复现环境

## 1. 内容

镜像包含：

- patched `llvm-bolt`（LLVM 24.0.0git，Release + assertions）；
- `libbolt_rt_instr.a` / `libbolt_rt_hugify.a`；
- false-sharing 测试负载 `bench/false_sharing_data.c`；
- `docker/run.sh`：编译负载、采集 profile、生成 reorder/align 两个 binary、20 次 A/B。

仓库根目录同时提供压缩镜像 `docker/bolt-data-align-slim.tar.gz`，推荐直接加载。

## 2. 加载离线镜像

```bash
docker load -i docker/bolt-data-align-slim.tar.gz
docker run --rm bolt-data-align:slimflat-final
```

Apple Silicon Mac 需要指定 amd64：

```bash
docker run --rm --platform linux/amd64 bolt-data-align:slimflat-final
```

## 3. 从 Dockerfile 构建

```bash
docker build -f docker/Dockerfile -t bolt-data-align:latest .
docker run --rm bolt-data-align:latest
```

镜像大小约 482MB。默认使用 mirrors.aliyun.com 加速 apt；如果在其他网络环境，可覆盖：

```bash
docker build --build-arg APT_MIRROR=archive.ubuntu.com \
  -f docker/Dockerfile -t bolt-data-align:latest .
```

## 4. 输出与核对

启动后会自动运行并输出：

```text
reorder values: ...
align values:   ...
reorder median=... align median=... gain=...
```

核对项：

- 两版最终值一致；
- reorder 的 hot symbol 间距约 16B，align 约 64B；
- 20 次 A/B 中位数 align 低于 reorder。

当前仓库保留的 Docker 记录：

- `results/raw/docker-tail-2026-12-01.txt`
- `results/raw/docker-f-hardening-2026-11-30.txt`
- `results/raw/docker-slim-final2-2026-12-10.txt`
- `results/raw/docker-f-remote-clean-2026-11-23.txt`

## 5. 说明

- 镜像使用预编译的 patched `llvm-bolt`，不是每次从 LLVM 源码重编；
- 源码 patch 在 `patch/0001-BOLT-data-align-prototype.patch`；
- 运行时需要 `/usr/local/lib/libbolt_rt_instr.a`，Dockerfile 已复制；
- 测试负载依赖 `.data` 末尾的 4KB padding 给 alignment 留 section slack；
- 当前只支持 `.data`，`.bss` 尚未支持。
