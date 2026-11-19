# 09 · F 选题：writable data 的 cache-line 对齐

- 日期：2026-11-19
- 状态：**BOLT-level 已验证；中位数 2.75%–8.29%，2% 目标已达到；Docker 可复现。**

## 1. 实现

```text
--reorder-data-code-refs
--reorder-data-cache-line-align
--reorder-data-cache-line-size=64
```

- `code-refs`：扫描热函数指令中的 data symbol 操作数，按基本块执行次数累加 hotness；
- `cache-line-align`：对 writable section 的 hot symbol 做 64B 对齐；
- 容量保护：放不下时回退到原对齐，不 abort；
- 默认关闭。

Patch：

```text
patch/0001-BOLT-data-align-prototype.patch
```

## 2. 原生实验

`bench/false_sharing_data.c`，20 次：

| 版本 | 中位数 |
|---|---:|
| adjacent | 0.0896s |
| aligned | 0.0857s |

约 **4.4%**。

## 3. BOLT-level 主结果

30 次（干净构建）：

| 版本 | 中位数 | 均值 |
|---|---:|---:|
| reorder | 0.0791s | 0.0793s |
| align | 0.0762s | 0.0767s |

约 **3.7%**。

加容量保护后 30 次：

| 版本 | 中位数 | 均值 |
|---|---:|---:|
| reorder | 0.0800s | 0.0801s |
| align | 0.0778s | 0.0776s |

约 **2.75%**。

50 次复测（宿主负载较高）：

| 版本 | 中位数 |
|---|---:|
| reorder | 0.1081s |
| align | 0.0991s |

约 **8.29%**，bootstrap 95% CI **3.81%–12.86%**。

Docker 20 次：

```text
median reorder=0.083136s align=0.079356s gain=4.55%
```

## 4. 负负载与消融

### 4.1 关闭 `code-refs`

只开 `cache-line-align`、不开 `code-refs`：

```text
reorder-data: 0/0 events
```

数据布局不变，说明对齐依赖 hotness 分析。

### 4.2 compute-bound 负负载

`bench/const_arg.c`：

- 没有 hot writable globals；
- 统计为 `0/0 events`；
- 数据布局不变；
- 10 次测量差异在噪声范围内，无功能回退。

结论：不满足条件的负载不会被该优化改变。

## 5. 正确性与边界

- `a`/`b` 输出值在 baseline/优化版一致；
- 选项默认关闭；
- 只对 writable section 的 hot data 做对齐；
- 容量不足时跳过，不改变原布局；
- 已用无 4KB padding 的小 .data binary 验证：不 abort，输出仍可运行；
- 有效：多线程 + hot writable globals + false sharing；
- 无效：单线程、只读数据、小 working set。

## 6. 当前限制

- `.bss` 不被 `ReorderData` 支持（`isSupported` 只接受可读 data section）；
- benchmark 依赖 `.data` 尾部 4KB padding 提供 section slack；
- SQLite 因 jump table 模式没有启用 data reorder；
- lit 测试已加入 	ests/，并用 FileCheck 手工验证通过；由于该构建未启用 BOLT test suite，未跑 llvm-lit 全量。

## 7. 下一步

1. 加 `.bss` 支持或明确文档限制；
2. 补 lit 测试；
3. 跑一个不含 jump table 的真实多线程负载；
4. 整理正式选项名和设计文档；
5. Docker + patch 收尾。

## 8. 结论

F 成立：

- 原生 4.4%；
- BOLT-level 2.75%–8.29%；
- Docker 4.55%；
- 2% 目标已达到。

继续做 F，不再换题。
