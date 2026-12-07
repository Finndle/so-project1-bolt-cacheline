# Patch 审计（2026-12-07）

## 1. 固定版本

- LLVM/BOLT commit：`5bd538799a5dccc133375554b279cb5f34e772d5`
- BOLT 构建：`/root/llvm-project/build-bolt2`，Release + assertions

## 2. Patch 内容

```text
bolt/include/bolt/Passes/ReorderData.h             |  2 +
bolt/lib/Passes/ReorderData.cpp                    | 56 +++++++++++++++++++++-
bolt/test/Inputs/reorder-data-cache-line-align.fdata | 2 +
bolt/test/reorder-data-cache-line-align.c          | 19 ++++++++
4 files changed, 78 insertions(+), 1 deletion(-)
```

SHA256：

```text
af2c64844dd0ccc96ad97eb54ad11eb79f7a737625aea0eca98a650f4e2abd5b
```

## 3. 干净 worktree 检查

在 `HEAD` 的临时 worktree 上：

```text
git apply --check patch/0001-BOLT-data-align-prototype.patch
PATCH_OK
```

patch 只包含：

- ReorderData 的 code-refs/对齐/容量保护；
- 一个 lit 测试；
- 测试 profile 输入。

没有 `.bss` 实验残留，也没有 BinarySection 的调试改动。

## 4. 二进制一致性

```text
build-bolt2/bin/llvm-bolt
docker/artifacts/llvm-bolt
```

两者 SHA256 相同：

```text
a8f58321efcd1761e52599f5753f9778aab56948d2345835acb46b5b78cc986d
```

## 5. 结论

patch 可应用到固定 BOLT commit，内容与 Docker artifact 一致，没有实验残留。

下一步：

1. 12/08 第二次交付 rehearsal；
2. 12/09 检查 GitHub tag/权限；
3. 12/14 打 `v1.0-submission`；
4. 12/15 提交。
