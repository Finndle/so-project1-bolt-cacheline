# 发布检查（2026-12-09）

## 1. 远端

- `origin`：`https://github.com/Finndle/so-project1-bolt-cacheline.git`
- 远端 HEAD：`2f9a13bd316cdd9ed96246a581cadd877764c65f`
- 本地 HEAD：`2f9a13b test: add 12/08 delivery rehearsal`

`git ls-remote origin HEAD` 成功，当前网络下可读取远端。

## 2. Tag

远端已有：

```text
f-phase1-freeze
v1.0-rc1
v1.0-rc2
v1.0-rc3
v1.0-rc4
```

最终 `v1.0-submission` 计划 12/14 创建。

## 3. 仓库大小

```text
.git           35MB
llvm-bolt      52MB
```

GitHub 对单文件超过 50MB 会提示，但低于 100MB 硬限制；二进制已成功推送。

## 4. 权限

当前仓库保持 **private**，已通过 GitHub API 复核：

```text
full_name: Finndle/so-project1-bolt-cacheline
private: true
```

提交前几分钟再改为 public：

```text
Settings → General → Danger Zone → Change repository visibility → Make public
```

改为 public 后，老师/助教不需要登录即可访问。

## 4.1 仓库内镜像

`docker/bolt-data-align-slim.tar.gz` 已推送到仓库：

```text
size: 63715386 bytes
SHA256: e71be966469e7de40b74f514bacd8ccf668cbaa11b34c9ff007440d8becac5d8
```

GitHub 只给出“大于推荐 50MB”的提示，未拒绝；低于 100MB 硬限制。

## 5. 剩余

1. 12/10–12/14：只修文档/链接；
2. 12/14：打 `v1.0-submission`；
3. 12/15：提交；
4. 12/16–12/20：只做应急。
