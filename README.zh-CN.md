# Visual Paper Reader｜学术论文可视化精读 Skill

**把论文变成容易理解的图文知识体系，而不是简单地把英文翻译成中文。**

[English README](README.md) · [在线演示](https://wy9527-x.github.io/visual-paper-reader/) · [下载 v0.1.1](https://github.com/Wy9527-x/visual-paper-reader/releases/tag/v0.1.1) · [离线示例页面](docs/index.html)

## 实际页面预览

下图是生成器产生的**英中对照 + 中文批注 + 紧跟正文的教学配图**，示例全部为原创虚构内容。

![章节内嵌图片的实际预览](assets/preview/inline-figure.png)

[桌面总览截图](assets/preview/desktop.png) · [手机图文预览](assets/preview/mobile-reading.png)

## 项目定位

Visual Paper Reader 是基于 **Agent Skills 开放标准** 的学术论文阅读工作流，配备可运行的 HTML 生成工具。其目标是帮助 AI 阅读论文后生成：

- 研究问题、作者论点与实验证据的完整论证骨架；
- 英文分析性重述（或合规短引文）+ 流畅中文意译 + 可展开逐段批注；
- 每一节讲到哪里，相关**原图或技术重绘图就放在哪里**；
- 可复查来源的 SVG 架构图、算法流程、实验统计图、版本差异；
- 适合桌面与手机阅读的单文件 HTML。

它继承已经确认的 **Visual Paper Reader 2.2** 排版基准：白/浅灰 Apple-inspired 编辑风格、适度紧凑留白、中文译文约 15px，英文 Lora 约 15px、中文批注约 12.5px。

## 文件分工

`SKILL.md` 告诉 AI **怎样阅读和分析论文**；`references/` 给出技术与版权规范；`scripts/build_reader.py` 只负责**将已完成的结构化分析 JSON 渲染为 HTML**；`assets/` 存放稳定可复用的网页模板；`examples/` 是原创示例。

> **不是一键自动解析 PDF 的工具。** 跨平台的共同部分是 `SKILL.md` 工作规范与纯 Python 渲染器。PDF 阅读、图像理解、图片裁剪和分析需要执行 Skill 的 AI Agent 具备相关工具与权限。

## 先运行示例（不需要 API Key）

在电脑上安装 Python 3.10 或更高版本，在仓库根目录打开终端运行：

```bash
python3 scripts/build_reader.py \
  --input examples/illustrative-uav-paper/paper.json \
  --output dist/demo.html
python3 scripts/validate_reader.py dist/demo.html
```

用 Chrome / Safari 等浏览器打开 `dist/demo.html`。示例是**虚构的教学演示，不是已发表学术论文，也不包含真实实验数据**。

## 自己的论文如何使用？

将论文 PDF 发给支持本地 Skill 和文件工具的 AI Agent，使用类似提示：

> 请调用 Visual Paper Reader Skill 精读这份论文。先识别文章的研究问题、方法、论文原图和实验结果；逐节生成英文分析性重述、中文意译和论证批注；原图和技术解释图要放在相关文字下方；所有结论注明原始页码和证据。最后生成一个单文件 HTML，保留 2.2 的协调中文排版。

Agent 需要遵循 `references/schema.md` 形成 `paper.json`，再运行生成器。不要让模型把没有核对的实验结果填进去。

## 如何安装 Skill？

### 在 Codex 中使用（macOS / Linux）

把整个仓库克隆到 Codex 的用户 Skill 目录，即可在不同项目中使用：

```bash
mkdir -p ~/.agents/skills
git clone https://github.com/Wy9527-x/visual-paper-reader.git \
  ~/.agents/skills/visual-paper-reader
```

安装后，在 Codex 中附上论文 PDF，并输入：

```text
$visual-paper-reader 请精读这篇论文，核验原图与实验数据，生成中英对照、带中文批注的单文件 HTML。每张解释图放在对应文字下方，并注明来源与页码。
```

Codex 会自动发现新增 Skill；如果没有出现，重启 Codex。也可以直接对 Codex 说：

> 请用 $skill-installer 安装 GitHub 仓库 Wy9527-x/visual-paper-reader 的根目录（路径为 .），Skill 名称设为 visual-paper-reader。

保持安装目录没有未提交修改时，可用下面的命令更新：

```bash
git -C ~/.agents/skills/visual-paper-reader pull --ff-only
```

安装位置与发现规则见 [Codex 官方文档](https://learn.chatgpt.com/docs/build-skills)。生成器需要 Python 3.10 或更高版本；仅渲染示例不需要 API Key。

### 其他 AI 平台

不同 AI 平台的安装方法不完全相同。Agent Skills 标准只统一**Skill 文件格式**，不保证所有产品接受同一个安装命令。请参见 [`references/platform-compatibility.md`](references/platform-compatibility.md)。

## 首次上传 GitHub 的流程

已经写好逐步骤教程：[GitHub 开源首次发布指南](docs/github-first-publish.zh-CN.md)。你可以选择 GitHub Desktop，无须第一天就熟悉 Git 命令行。

## 版权提示

本仓库不附带 VLN-AR 原论文 PDF、原始图表或受限字体。你自己的研究论文也需要确认允许再分发哪些内容；**公开网页 != 自动获得图表重分发许可**。许可证 MIT 仅覆盖本项目原创代码与文档。

## 开源阶段

当前是 **v0.1.1 预览版**：具备一个可运行、可校验的初始生成系统和示例。后续可以增加更强的 PDF 图表定位、受控翻译和多平台自动安装，但不应把这些视为本版本已交付能力。

### 论文原图的强制检查（v0.1.1）

真正的作者原图与自绘 SVG 分开计数。已有可访问的论文原图时，必须放在对应解释段落下面，不能用教学重绘代替。若版权不允许打包图片，可使用 `remote_image` + 已核实的 HTTPS 原始图片链接，**查看原图需要联网**。运行 `python3 scripts/validate_reader.py dist/paper.html --min-original-figures 1`，并按照具体论文提高验收数量。

本版 `--min-original-figures` 统计 `remote_image` 生成的原图标记；本地 `image` 仍支持内嵌，但暂不计入该检查。图片是否确为作者原图、链接能否访问，需要执行 Skill 的 AI 核实，渲染器不会自动鉴别来源。
