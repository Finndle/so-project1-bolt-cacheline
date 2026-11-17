# 08 · 新方向拓展与快速可行性结论

- 日期：2026-11-17
- 背景：A/B/C/D 全部被实验否定后，又快速试了 4 个 BOLT 主线缺口。
- 结论：**没有找到 4 周内低风险、可测的题目；需要导师介入定题。**

## 1. E：常量实参特化（call-site constant specialization）

### 想法

BOLT 有 ICP、Inliner，但没有“对 hot direct call 的常量实参做特化”：
- 调用点前有 `mov $imm, %edi/%esi/...`；
- 克隆/内联被调函数，把常量传播进去，折叠分支；
- 有效于配置开关、模式参数、固定 flag 的 hot 调用；
- 无效于实参非常量或 callee 已经内联。

### 快速证据

SQLite(clang) 的 objdump 里，直接调用前 8 条指令内有小常量实参的调用点：

```text
constant-arg call sites: 3477
by arg: arg2=2015, arg3=705, arg1=460, arg4=297
```

示例：

```text
sqlite3_log(..., 0x15, ...)
valueToText(..., 1, ...)
sqlite3StrAccumEnlarge(..., 1, ...)
```

但源码级微基准（`bench/const_arg.c`）显示：

```text
generic=0.4029
specialized=0.4166
```

特化版本没有更快，因为分支预测已经很好、调用开销很小。
真正要有效，必须找到“分支难预测/callee 较大”的调用点，且实现克隆/内联的成本很高。
**4 周内实现风险高，暂不作为首选。**

## 2. F：writable data 的 cache-line 对齐

### 想法

BOLT `ReorderData.cpp` 有一个明确 TODO：

```text
// TODO
// add option for cache-line alignment (or just use cache-line when section
// is writable)?
```

可加选项：

```text
--reorder-data-cache-line-align
```

把 hot writable globals 对齐到 64B，减少 false sharing。

### 快速证据

- 写了一个 pthread false-sharing 微基准：两个相邻全局变量分别由两个线程更新；
- 原生 `aligned(64)` vs 相邻：只有约 **5%** 差异；
- BOLT `-reorder-data=.data` 在合成 binary 上统计为 `0/0 events`，因为本地 globals 没有可用于统计的 relocation，BOLT 不会移动它们；
- 要让它工作，需要额外的引用分析，不只是加 alignment。

**结论：有 TODO 支撑，但 BOLT 数据重排基础设施对本地符号支持不足；4 周内实现风险中高，收益不确定。**

## 3. G：x86 常量大小 memcpy 特化

### 想法

BOLT 已有 `-inline-memcpy`，但 x86 路径统一用 `rep movsb`；可对常量大小 2/4/8/16 生成直接 mov 序列。

### 快速证据

- SQLite(clang) 中 `memcpy` 调用 335 个，其中能静态识别常量大小的只有 **17 个**，且多为 208/496/4832 等大尺寸；
- 微基准 `call memcpy` vs 手工 mov：没有稳定收益（glibc memcpy 已很快）。

**结论：不成立。**

## 4. H：tail call 转换（call+ret → jmp）

### 快速证据

SQLite(clang) 中 `call` 后紧跟 `ret` 的模式：**0 个**。
编译器已经做了 sibling call optimization。

**结论：不成立。**

## 5. 汇总

| 方向 | 快速结论 |
|---|---|
| E 常量实参特化 | 调用点多，但收益未证明，实现风险高 |
| F writable data 64B 对齐 | 有 TODO，BOLT 本地符号支持不足，收益约 5% |
| G 常量大小 memcpy | 只有 17 个站点，无稳定收益 |
| H tail call 转换 | 0 个候选 |

## 6. 建议

到这一步，继续“想到一个点就写两天”性价比很低。建议：

1. 把 A–H 的负结果整理成一页，找导师/师兄定题；
2. 如果导师要求必须做 BOLT，优先问是否有**实验室已有的 BOLT 题目/横向项目**；
3. 如果没有，考虑 F，但先让导师确认“BOLT 数据布局”是否算课程要求的优化；
4. 不要再选“纯代码布局微调”，因为 A/B/C 已证明在该 CPU/负载上测不出稳定收益。

## 7. 当前环境

- BOLT 源码已恢复干净；
- Debug BOLT 已重新构建；
- 原型 patch 保留在 `patch/`；
- 没有后台任务。
