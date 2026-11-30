# Phase 3 扩展实验

- 日期：2026-11-24
- 目的：在冻结实现上增加泛化性证据，不改算法。

## 1. 4 线程 / 4 个 hot globals

负载：`bench/false_sharing_4threads.c`

- 4 个 8B volatile globals `g0..g3`；
- 4 个线程分别更新一个，pin 到 CPU 0..3；
- `.data` 末尾 4KB padding；
- 每个线程 25M 次更新。

BOLT 对齐后：

```text
g0 = 0x801000
g1 = 0x801040
g2 = 0x801080
g3 = 0x8010c0
```

20 次 A/B（reorder vs align）：

| 版本 | 中位数 | 均值 |
|---|---:|---:|
| reorder | 0.04192s | 0.04327s |
| align | 0.03922s | 0.03947s |

约 **6.44%**。

证据：`results/raw/false-sharing-4threads-2026-11-24.csv`

## 1.5 8 线程 / 8 个 hot globals

负载：`bench/false_sharing_8threads.c`

- 8 个 8B volatile globals `g0..g7`；
- 8 个线程分别更新，pin 到 CPU 0..7；
- 每线程 10M 次更新。

BOLT 对齐后：

```text
g0 = 0x801000
g1 = 0x801040
...
g7 = 0x8011c0
```

两轮各 20 次 A/B：

| 轮次 | reorder 中位数 | align 中位数 | 提升 |
|---|---:|---:|---:|
| 1 | 0.02221s | 0.01776s | **20.07%** |
| 2 | 0.02358s | 0.01808s | **23.33%** |

8 线程争用更强，收益显著高于 2/4 线程。

## 2. Cache-line 大小敏感性

同一 2 线程 benchmark，对齐大小 64/128/256，各 20 次：

| 对齐 | reorder 中位数 | align 中位数 | 提升 |
|---:|---:|---:|---:|
| 64 | 0.08061s | 0.07785s | 3.42% |
| 128 | 0.08052s | 0.07739s | 3.89% |
| 256 | 0.08103s | 0.07804s | 3.68% |

结论：

- 三种对齐都超过 2%；
- 64B 是标准 x86 cache line，作为默认值合理；
- 128/256 没有显著额外收益，且会增加数据膨胀。

## 3. 合并结论

- 优化不局限于单对 globals：4 线程/4 globals 收益更大（6.44%）；
- 64B 默认值稳健；
- 结果支持“false sharing 越严重，收益越大”的机制解释；
- 算法保持不变，Phase 1 冻结仍有效。

## 4. `.bss` 尝试（未纳入 patch）

尝试把 `.bss` 也纳入 ReorderData：

- `isSupported` 接受 `isBSS()`；
- `reorderContents` 对 NOBITS 写零填充；
- 用 `bench/false_sharing_bss.c` 做 4 线程验证。

结果：

```text
error: BSS section '.bss.hot' cannot have fixups
BOLT-ERROR: Emission failed.
```

BOLT 的 `.bss.hot` 不允许 relocation fixup；这需要更底层的 section 类型/重定位改造，超出当前范围。实验已回退，`.bss` 仍列为限制，不进入最终 patch。

## 5. 证据文件

- `results/raw/false-sharing-4threads-2026-11-24.csv`
- `results/raw/cacheline-64-2026-11-24.csv`
- `results/raw/cacheline-128-2026-11-24.csv`
- `results/raw/cacheline-256-2026-11-24.csv`
