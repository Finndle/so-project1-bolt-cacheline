# 提交说明

## 1. 代码 patch

文件：

```text
patch/0001-BOLT-data-align-prototype.patch
```

SHA256：

```text
2933971f5955d3d803ed6959e2722c4bf291d433f181367ec542b9c6470bac10
```

基线：

```text
llvm-project 5bd538799a5dccc133375554b279cb5f34e772d5
```

依据课程要求，固定使用 2026-11-02 当天的 LLVM 主线快照；
该 commit 是当天 14:06 的 main 最新提交，后续主线推进不改变本项目的实验基线。

应用：

```bash
cd /root/llvm-project
git apply --check /path/to/0001-BOLT-data-align-prototype.patch
git apply /path/to/0001-BOLT-data-align-prototype.patch
```

## 2. Docker

### 方式 A：从仓库构建（推荐）

```bash
cd SO-project1
docker build -f docker/Dockerfile -t bolt-data-align .
docker run --rm bolt-data-align
```

镜像内包含：

- `llvm-bolt` 可执行文件；
- BOLT runtime 静态库；
- `false_sharing_data.c` 负载及预编译 binary；
- 一键 profile、布局、A/B 和20次测量脚本。

启动后会自动运行并输出：

```text
reorder values: ...
align values:   ...
reorder median=... align median=... gain=...
```

### 方式 B：仓库内离线镜像

仓库内已附带压缩镜像：

```text
docker/bolt-data-align-slim.tar.gz
size: 63712541 bytes
SHA256: b9af23e0ef95d72da72e769b1a32904e204b021c20a98a9e9f28711ff1ac1059
```

加载：

```bash
docker load -i docker/bolt-data-align-slim.tar.gz
docker run --rm bolt-data-align:slimflat-final
```

这个镜像已经裁剪并 strip，约 60.8MiB，低于 GitHub 单文件 100MiB 限制；
仓库同时保留 Dockerfile 作为可重建方式。

## 3. 设计文档

```text
BOLT-cacheline-design.docx
BOLT-cacheline-design.pdf
```

正文10页、附录1页，共11页，包含：

- 问题描述；
- 优化设计；
- 实现细节；
- 实验验证；
- 局限性、有效性威胁和 AI 使用说明。

## 4. 提交链接

- GitHub：https://github.com/Finndle/so-project1-bolt-cacheline
- 仓库当前保持 **private**；提交前几分钟改为 **public**：
  `Settings → General → Danger Zone → Change repository visibility → Make public`。
- 改为 public 后，老师/助教无需登录即可访问；提交前再确认一次。

## 5. 快速自检

```bash
bash scripts/final-check.sh
```

通过标准：

- 文档链接有效；
- patch 可应用；
- Docker 可运行；
- 20次 A/B 提升 > 2%。
