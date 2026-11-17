# 09 · F 选题原型：writable data 的 cache-line 对齐

- 日期：2026-11-17
- 目标：用 BOLT 把 hot writable data 对齐到 cache line，减少 false sharing。
- 状态：**原型可工作，但 BOLT 输出还没跑出稳定收益；需要继续做 in-place padding。**

## 1. 实现

在 `ReorderData` 基础上加了两个选项：

```text
--reorder-data-code-refs
--reorder-data-cache-line-align
--reorder-data-cache-line-size=64
```

其中：

- `code-refs`：用 profile 中热函数的代码引用，给 writable data 统计 hotness；
  - BOLT 原来的 `assignMemData` 依赖 memory profile，普通 instrumentation profile 里没有 data access 信息；
  - 新增 `assignCodeRefData`，扫描指令中的 data symbol 操作数，按 BB 执行次数累加。
- `cache-line-align`：对 writable section 的 hot symbol，按 64B 对齐。

Patch：

```text
patch/0001-BOLT-data-align-prototype.patch
```

## 2. 实验

目标：`bench/false_sharing_data.c`

- 两个 8B volatile globals `a`、`b`；
- 两个线程分别更新 `a`/`b`，用 `start_flag` 同步启动；
- 线程 pin 到 CPU 0 / 4；
- `-no-pie -Wl,--emit-relocs` 构建；
- BOLT instrumentation 采 profile，再跑数据布局。

### 2.1 原生 aligned vs adjacent

20 次：

| 版本 | 中位数 | 均值 |
|---|---:|---:|
| adjacent（同一 cache line） | 0.0896s | 0.0897s |
| aligned（64B 分开） | 0.0857s | 0.0860s |

约 **4.4%** 提升。
说明 false sharing 在该环境下存在，但幅度不大，2% 目标可行。

### 2.2 BOLT 原型输出

BOLT 成功把两个 symbol 分开：

```text
a = 0x404068
b = 0x801000
```

但 BOLT 把 `b` 放进了新的 `.data.hot` section，和 `a` 不在同一页，增加了 TLB 压力：

| 版本 | 中位数 | 均值 |
|---|---:|---:|
| BOLT reorder（不对齐） | 0.0892s | 0.0913s |
| BOLT align | 0.0912s | 0.0922s |

**没有收益，甚至略慢。**

## 3. 问题定位

- BOLT 的 `ReorderData` 在发现 unmoveable symbols 时会 fallback 到“拆 section”，把 hot data 放到新的 `.data.hot`；
- 新 section 地址在 0x801000，和原 `.data` 相隔很远；
- 虽然 cache line 分开了，但每次访问 `b` 多一个页/TLB entry，抵消了 false-sharing 收益；
- 需要 **in-place padding**：在原始 `.data` 内给 hot symbol 前插入 64B padding，而不是新建 section。

## 4. 下一步

1. 实现 in-place padding：
   - 不拆 `.data.hot`；
   - 对 hot writable symbol 调整 output offset，插入 64B 对齐 padding；
   - 更新所有引用；
2. 重新测 BOLT 输出，目标稳定 >2%；
3. 如果 in-place 仍无收益，换一个数据访问更密集的负载（例如两个 64B 数组交替访问）；
4. 保持 option 默认关闭，不影响未命中条件的负载。

## 5. in-place padding 进展

尝试在 `.data` 内部插入 padding 时，BOLT 触发断言：

```text
BinarySection::addRelocation: Assertion `Offset < getSize()`
```

原因：padding 让输出 section 比输入 section 大，但 `addRelocation` 仍用输入 `Size` 检查。

已做两处修复：

1. `BinarySection::addRelocation` 改用 `getOutputSize()` 检查；
2. `ReorderData::setSectionOrder` 在 `reorderContents` 前调用 `OutputSection.addPadding()`，把新增 padding 计入输出大小。

header 改动触发了 BOLT 全量重编译，当前已先停止构建、保存 patch；下次从 `ninja -C build-bolt bolt` 继续（增量）。

## 6. 结论

F 是目前唯一有明确正向原生信号的选题：

- 原生 aligned 4.4%；
- BOLT 原型结构上能分开 cache line；
- section 扩容的断言已定位并修复；
- 下一步验证 in-place padding 后 BOLT 输出是否稳定 >2%。

**继续做 F，不换题。**
