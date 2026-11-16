# 03 · 构建环境审计

- 日期：2026-11-16 18:42（更新）
- 主机：Windows `FINN`
- 目的：确认 BOLT 构建/实验环境，提前暴露“最后一周才发现跑不起来”的风险。

## 1. 当前结果

| 项目 | 状态 | 说明 |
|---|---|---|
| Windows | OK | PowerShell 5.1 |
| git | OK | 2.47.0 |
| cmake | OK | 4.3.1（Windows）；WSL 内 3.31.6 |
| Python | OK | 3.12.4（Anaconda） |
| Docker CLI | OK | 29.9.3 |
| **Docker daemon** | **OK** | Linux engine 29.9.3，Docker Desktop 4.99.0 |
| **WSL** | **OK** | Ubuntu-22.04.5，内核 6.18.33.2 |
| WSL `ninja` | OK | 1.10.1 |
| WSL `clang` | OK | 14.0.0（系统）；另有 `/root/llvm-install-debug/bin/clang++` 24.0.0git |
| WSL `perf` | 部分可用 | 二进制存在，但 **WSL 没有暴露 PMU**，`cycles/instructions` 不支持 |
| **llvm-bolt** | **OK（已有 Debug 构建）** | `/root/llvm-project/build-bolt/bin/llvm-bolt` |
| hyperfine | 缺失 | 用 Python/`time` 或 Docker 内安装 |

## 2. 已确认的 BOLT 版本

```text
LLVM (http://llvm.org/):
  LLVM version 24.0.0git
  DEBUG build with assertions.
BOLT revision 5bd538799a5dccc133375554b279cb5f34e772d5
```

- 源码：`/root/llvm-project`
- commit：`5bd538799a5dccc133375554b279cb5f34e772d5`
- build：`/root/llvm-project/build-bolt`，6.6G
- 二进制：`/root/llvm-project/build-bolt/bin/llvm-bolt`（558 MB，Debug）
- `perf2bolt`：`llvm-bolt` 的 symlink

详细记录见 `docs/build-log.md`，commit 见 `docs/bolt-commit.txt`。

## 3. 关键限制：WSL 没有 PMU

已尝试：

```bash
sysctl -w kernel.perf_event_paranoid=1
perf stat -e cycles,instructions true
```

结果：

```text
Error:
No supported events found.
The cycles event is not supported.
```

原因：WSL2/Hyper-V 没有把硬件 PMU 暴露给 guest。
影响：

- 不能用 `perf record -e cycles:u -j any,u` 采 LBR profile；
- 不能用 `perf stat` 直接看 `L1-icache-load-misses`、`iTLB-load-misses`；
- **profile 改用 BOLT `-instrument`**；
- 性能主指标用 wall time / `clock_gettime`；
- 机制指标用 BOLT `--print-cache-metrics` 和自写模型统计；
- 如果以后有实验室 Linux 机器，再补硬件计数器实验。

## 4. 磁盘

```text
C: 38.6 GB free / 194.2 GB
D: 74.1 GB free / 657.2 GB
E: 47.3 GB free / 100.0 GB   <- 当前项目盘
WSL ext4: 约 1006.85 GB，已用 20.6%
```

LLVM + BOLT 的 Debug build 已占 6.6G；如果另建 Release build，预计再占 5–10G。
WSL 的 ext4 空间充足；Windows 侧 E 盘只放项目文档和小结果，不放 build。

## 5. 三条构建路径的最终选择

### 路径 A：WSL2 Ubuntu-22.04（当前开发环境，已打通）

用途：

- 日常改代码、跑小负载、快速验证；
- 用 `-instrument` 采 profile；
- 用 `llvm-bolt` 生成优化 binary。

优点：

- 已构建好 BOLT；
- 文件系统在 ext4，编译快；
- 可以运行 Linux ELF 负载。

限制：

- 没有 PMU，不能做硬件计数器实验；
- `perf` 只能用于 wall-clock 或软件事件（如果支持）。

### 路径 B：Docker Desktop（最终交付环境）

用途：

- 构建课程要求的 Docker 镜像；
- 在干净容器里复现 patch + 负载 + 脚本；
- 评审环境的标准入口。

状态：Docker daemon 已可用（Linux engine 29.9.3）。
注意：Docker 容器同样可能没有 PMU，不能假设 `perf stat` 可用。

### 路径 C：实验室 Linux 机器/服务器（可选，补 PMU）

用途：

- 如果课程/导师要求硬件性能计数器数据；
- 在真实 CPU 上做 `perf stat` 的 L1i/iTLB 验证；
- 补一组“机制证据”。

待确认：

- 是否有 SSH/账号；
- CPU 型号、L1i/L2/L3、`perf_event_paranoid`；
- 能否安装/运行 `llvm-bolt`。

## 6. 建议决策

1. **开发与功能验证走 WSL2**；
2. **最终 Docker 交付走 Docker Desktop**；
3. **PMU 实验作为可选的路径 C**，不阻塞主计划；
4. 正式实验前，建议在 WSL 里再建一个 **Release + assertions** 的 BOLT，避免 Debug 版处理大 binary 太慢。

## 7. 下一步（Day 1 剩余 / Day 2）

- [x] 确认 WSL 可用；
- [x] 确认 Docker daemon 可用；
- [x] 记录 BOLT 版本/commit；
- [x] 跑通 `-instrument` → profile → optimize → run 的 smoke test；
- [x] 保存 smoke 证据到 `results/raw/`；
- [ ] 建 Release + assertions 的 BOLT；
- [ ] 写 `docker/Dockerfile` 第一版；
- [ ] 跑真实负载 baseline；
- [ ] 写冲突微基准，完成 Gate 1。

## 8. 环境检查脚本

Windows：

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/check-env.ps1
```

WSL / Linux：

```bash
bash scripts/check-env.sh
```

WSL 项目环境：

```bash
source scripts/wsl-env.sh
bolt_check
```
