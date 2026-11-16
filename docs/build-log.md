# BOLT 构建日志

> 每次构建记录：日期、环境、LLVM commit、CMake 参数、耗时、产物版本、失败原因。
> 不要只写“构建成功”；要能复现。

## 模板

```text
日期：
主机/容器：
OS：
CPU：
内存：
LLVM commit：
CMake 参数：
构建命令：
耗时：
build 目录大小：
llvm-bolt --version：
结果：成功/失败
失败日志/备注：
```

## 2026-11-16 · 首次环境检查（未构建）

- 主机：Windows FINN
- Docker daemon：未启动
- WSL：access denied
- 结论：未开始构建；先解决 Linux 环境。
- 详见：`docs/03-environment.md`

## 2026-11-16 18:39 · 验证已有 WSL 构建

- 主机/容器：Windows FINN + WSL2 `Ubuntu-22.04`
- OS：Ubuntu 22.04.5 LTS，内核 6.18.33.2-microsoft-standard-WSL2
- CPU：Intel Core i7-14650HX，WSL 可见 8 个逻辑 CPU
- 内存：11 GiB，swap 45 GiB
- 源码：`/root/llvm-project`
- LLVM commit：`5bd538799a5dccc133375554b279cb5f34e772d5`
- describe：`llvmorg-24-init-17531-g5bd538799a5d`
- CMake 关键项：
  - `CMAKE_BUILD_TYPE=Debug`
  - `LLVM_ENABLE_ASSERTIONS=ON`
  - `LLVM_ENABLE_PROJECTS=bolt`
  - `LLVM_TARGETS_TO_BUILD=X86`
  - `CMAKE_CXX_COMPILER=/root/llvm-install-debug/bin/clang++`
- 构建目录：`/root/llvm-project/build-bolt`
- build 目录大小：6.6G
- 二进制：
  - `/root/llvm-project/build-bolt/bin/llvm-bolt`（558 MB，Debug）
  - `/root/llvm-project/build-bolt/bin/perf2bolt`（symlink → llvm-bolt）
- 构建时间：2026-11-02 17:35（用户预先构建，命令未记录）
- 验证时间：2026-11-16 18:39
- `llvm-bolt --version`：

  ```text
  LLVM (http://llvm.org/):
    LLVM version 24.0.0git
    DEBUG build with assertions.
  BOLT revision 5bd538799a5dccc133375554b279cb5f34e772d5
  ```

- 结果：成功
- 备注：
  - 这是 Debug 构建，BOLT 自身运行会偏慢；正式实验前建议另建 Release + assertions 的 build。
  - `perf2bolt` 是 `llvm-bolt` 的符号链接，符合 LLVM 的安装方式。

## 2026-11-16 18:40 · 端到端 smoke test

- 脚本：`scripts/bolt-smoke.sh`
- 负载：`/root/l6_workload/workloads_bolt_target compute 300`
- 流程：baseline → `-instrument` → 运行生成 `/tmp/prof.fdata` → `-data` 优化 → 运行 optimized
- 结果：成功；instrumented 与 optimized 输出均为 `sum=15428277`
- 证据：`results/raw/bolt-smoke-2026-11-16.txt`
- BOLT 统计：10 个函数，7 个有 profile；block reorder 修改 2 个函数；hot/cold split 分离 464B hot / 897B cold
- 备注：运行时间太短（微秒级），不能用于性能结论；仅验证流程。

## 待填

- [ ] 构建 Release + assertions 的 BOLT（用于正式实验）
- [ ] Docker 镜像内构建
- [ ] 记录 Docker 构建耗时/镜像大小
