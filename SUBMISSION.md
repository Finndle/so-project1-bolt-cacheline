# 提交说明

## 1. 代码 patch

文件：

```text
patch/0001-BOLT-data-align-prototype.patch
```

SHA256：

```text
af2c64844dd0ccc96ad97eb54ad11eb79f7a737625aea0eca98a650f4e2abd5b
```

基线：

```text
llvm-project 5bd538799a5dccc133375554b279cb5f34e772d5
```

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
docker build -t bolt-data-align .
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
size: 63715386 bytes
SHA256: e71be966469e7de40b74f514bacd8ccf668cbaa11b34c9ff007440d8becac5d8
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
deliverables/BOLT-cacheline-design.docx
deliverables/BOLT-cacheline-design.pdf
```

12页，包含：

- 问题描述；
- 优化设计；
- 实现细节；
- 实验验证；
- 局限性、有效性威胁和 AI 使用说明。

## 4. 提交链接

- GitHub：https://github.com/Finndle/so-project-bolt-layout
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
