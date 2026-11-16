# Docker 复现环境（设计稿，尚未构建验证）

> 状态：Day 1 设计稿。Docker daemon 当前未运行，尚未执行 `docker build`。
> 目标：课程提交时，评审只需 `docker build` + `docker run` 就能复现主结果。

## 1. 设计目标

- 镜像内包含：
  - 用**本项目 patch** 构建的 `llvm-bolt`、`perf2bolt`；
  - 测试负载（微基准 + 至少一个真实负载）；
  - `profile.sh`、`optimize.sh`、`measure.sh`、`run_all.sh`。
- 固定 LLVM commit，保证 patch 可 apply。
- 多阶段构建：builder 编译，runtime 只保留运行所需文件。
- 镜像尽量小，但允许包含 `perf`、Python、编译负载所需的工具链。

## 2. 计划中的 Dockerfile 结构

```dockerfile
# syntax=docker/dockerfile:1.7
FROM ubuntu:24.04 AS builder

ARG LLVM_COMMIT=<PINNED_COMMIT>
ARG DEBIAN_FRONTEND=noninteractive

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential cmake ninja-build git python3 \
    ca-certificates curl xz-utils \
 && rm -rf /var/lib/apt/lists/*

# 只取需要的 source，减少 clone 体积
RUN git clone --filter=blob:none https://github.com/llvm/llvm-project.git /src/llvm-project \
 && cd /src/llvm-project && git checkout ${LLVM_COMMIT}

COPY patch/ /src/patch/
RUN cd /src/llvm-project && git apply /src/patch/*.patch

RUN cmake -G Ninja -S /src/llvm-project/llvm -B /build \
      -DCMAKE_BUILD_TYPE=Release \
      -DLLVM_ENABLE_ASSERTIONS=ON \
      -DLLVM_ENABLE_PROJECTS=bolt \
      -DLLVM_TARGETS_TO_BUILD=X86 \
      -DLLVM_ENABLE_TERMINFO=OFF \
 && ninja -C /build bolt

FROM ubuntu:24.04 AS runtime

ARG DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends \
    binutils python3 linux-tools-common \
    sqlite3 time ca-certificates \
 && rm -rf /var/lib/apt/lists/*

COPY --from=builder /build/bin/llvm-bolt /usr/local/bin/
COPY --from=builder /build/bin/perf2bolt /usr/local/bin/
COPY . /work
WORKDIR /work

ENTRYPOINT ["/bin/bash"]
CMD ["/work/docker/run_all.sh"]
```

> 注意：`linux-tools-common` 在容器里不一定有匹配内核的 `perf`。如果 `perf` 不可用，实验脚本必须支持 BOLT instrumentation 的 fallback，并在文档里说明。

## 3. 构建与运行（待验证）

```bash
# 在项目根目录
docker build -f docker/Dockerfile \
  --build-arg LLVM_COMMIT="$(cat docs/bolt-commit.txt)" \
  -t ccar-bolt:latest .

docker run --rm -it \
  -v "$PWD/results:/work/results" \
  ccar-bolt:latest \
  /work/docker/run_all.sh
```

Windows PowerShell:

```powershell
docker build -f docker/Dockerfile `
  --build-arg LLVM_COMMIT=(Get-Content docs/bolt-commit.txt) `
  -t ccar-bolt:latest .

docker run --rm -it `
  -v "${PWD}/results:/work/results" `
  ccar-bolt:latest `
  /work/docker/run_all.sh
```

## 4. 镜像内脚本约定

| 脚本 | 作用 |
|---|---|
| `scripts/profile.sh` | 用 `perf` 或 BOLT instrumentation 采集 profile |
| `scripts/optimize.sh` | 跑 baseline BOLT 和 CCAR BOLT |
| `scripts/measure.sh` | A/B 重复测量，输出 CSV |
| `scripts/analyze.py` | 统计中位数/CI，生成图表 |
| `docker/run_all.sh` | 一键跑微基准 + 真实负载 + 汇总 |

## 5. 待办

- [ ] 确认 Docker daemon 可用；
- [ ] 选定并写入 `docs/bolt-commit.txt`；
- [ ] 首次 `docker build`，记录构建时间/镜像大小；
- [ ] 验证 `perf` 是否在容器内可用；
- [ ] 加 `docker/run_all.sh` 和健康检查；
- [ ] 在干净机器上从零构建一次。

## 6. 备选方案

如果 Docker 在评审环境不可用：

- 提供 `scripts/bootstrap-ubuntu.sh`，在 Ubuntu 22.04/24.04 上一键安装依赖并构建；
- 提供预构建的 `llvm-bolt` 二进制（Release，静态链接或注明 glibc 版本）；
- 在 README 写明“推荐 Docker，裸机脚本是 fallback”。
