# 09 · F 选题：writable data 的 cache-line 对齐

- 日期：2026-11-18
- 目标：用 BOLT 把 hot writable data 对齐到 cache line，减少 false sharing。
- 状态：**BOLT-level 已验证，中位数 2.75%–3.7%，超过 2% 目标。**

## 1. 实现

在 `ReorderData` 上新增：

```text
--reorder-data-code-refs
--reorder-data-cache-line-align
--reorder-data-cache-line-size=64
```

- `code-refs`：扫描热函数指令中的 data symbol 操作数，按基本块执行次数累加 hotness；
- `cache-line-align`：对 writable section 的 hot symbol 按 64B 对齐；
- 容量保护：对齐后超出 section 大小时回退原对齐，不 abort。

Patch：

```text
patch/0001-BOLT-data-align-prototype.patch
```

## 2. 原生实验：4.4%

`bench/false_sharing_data.c`：

- 两个 8B volatile globals `a`、`b`；
- 两个线程分别更新 `a`/`b`，用 `start_flag` 同步启动；
- 线程 pin 到 CPU 0 / 4；
- 20 次测量。

| 版本 | 中位数 | 均值 |
|---|---:|---:|
| adjacent（同一 cache line） | 0.0896s | 0.0897s |
| aligned（64B 分开） | 0.0857s | 0.0860s |

约 **4.4%**。

## 3. BOLT-level 实验：2.75%–3.7%

构建：

- 干净 Release BOLT：`/root/llvm-project/build-bolt2/bin/llvm-bolt`
- benchmark `.data` 末尾留 4KB padding，给 section 扩容留 slack；
- BOLT 把 `a`/`b` 放进同一个 `.data.hot` 页：`a=0x801000`、`b=0x801040`，64B 分开。

30 次 A/B（同一 BOLT pipeline，只差 cache-line-align）：

| 版本 | 中位数 | 均值 |
|---|---:|---:|
| BOLT reorder（不对齐） | 0.0791s | 0.0793s |
| BOLT cache-line align | 0.0762s | 0.0767s |

约 **3.7%**。

加入容量保护后复测 30 次：

| 版本 | 中位数 | 均值 |
|---|---:|---:|
| BOLT reorder | 0.0800s | 0.0801s |
| BOLT align | 0.0778s | 0.0776s |

约 **2.75%**，仍在 2% 以上。

Docker 内复现 20 次：

| 版本 | 中位数 |
|---|---:|
| reorder | 0.0831s |
| align | 0.0794s |

约 **4.55%**。

证据：

- `results/raw/false-sharing-bolt-clean-2026-11-18.csv`
- `results/raw/false-sharing-bolt-guard-2026-11-18.csv`
- `results/raw/false-sharing-2026-11-17.csv`

## 4. 正确性与边界

- `a`/`b` 输出值在 baseline 和优化版本一致；
- 选项默认关闭；
- 只对 writable section 的 hot data 做对齐；
- 容量不足时跳过对齐，不改变原布局；
- 有效场景：多线程、hot writable globals 存在 false sharing；
- 无效场景：单线程、只读数据、hot data 工作集很小。

## 5. 当前限制

- `.bss` 目前不被 `ReorderData` 支持（`isSupported` 只接受可读 data section）；
- SQLite 测试因 jump table 模式没有启用 data reorder；
- 还需要补 lit 测试、`-help` 文档、Docker 和正式设计文档。

## 6. 下一步

1. 给 `ReorderData` 增加 `.bss` 支持或明确限制；
2. 补 lit 测试；
3. 跑一个不含 jump table 的真实多线程负载；
4. 整理正式选项名和设计文档；
5. Docker + patch 收尾。

## 7. 结论

F 成立：

- 原生 4.4%；
- BOLT-level 2.75%–3.7%；
- 2% 目标已达到。

继续做 F，不再换题。
