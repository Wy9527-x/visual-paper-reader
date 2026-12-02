# 第一次把 Visual Paper Reader 发布到 GitHub（Mac / Windows）

你已经有 GitHub 账号，许可证已决定采用 MIT。推荐使用 **GitHub Desktop**；第一次上传时，请从下面两条路线中**选择一条**，不要先建网页仓库又使用桌面软件“Publish repository”创建同名仓库。

## 第 0 步：准备项目文件

1. 解压 `visual-paper-reader-v0.1.0.zip`，获得 `visual-paper-reader` 文件夹。
2. 确认里面有 `SKILL.md`、`README.md`、`LICENSE`、`assets/`、`scripts/`、`references/`。
3. 执行 [5 分钟上手指南](quickstart.zh-CN.md)，确保样例生成器能工作。
4. **检查 GitHub 上传内容**：无私人 PDF、账号密码、API Key、未经许可的原图或专有字体文件。

## 路线 A（最适合新手）：GitHub Desktop 直接创建并公开仓库

1. 安装 https://desktop.github.com/ ，打开并登录 GitHub。
2. 选择 `File → Add Local Repository...`，指定解压后的 `visual-paper-reader` 文件夹。
3. 如果提示它还不是 Git 仓库，点击 `Create a Repository Here`（这会在该文件夹创建本地 Git 仓库）。
4. 在 Changes 页查看文件，Commit Summary 填 `Initial public preview: Visual Paper Reader v0.1.0`。
5. 点击 `Commit to main`（保存一个版本快照）。
6. 点击 `Publish repository`。Name 填 `visual-paper-reader`，确认**没有勾选** `Keep this code private`，点击 Publish。
7. 菜单 `Repository → View on GitHub`，检查网页仓库是否公开、文件结构是否完整。

**完成这条路线后，无须再执行路线 B。**

## 路线 B（如果你已经通过 GitHub 网页建了仓库）

1. 在 https://github.com/new 创建一个名叫 `visual-paper-reader` 的 Public 仓库。
2. 可以创建带有 README 的仓库；但本包已有 README 和 LICENSE，不要让两个版本互相覆盖。
3. 在 GitHub Desktop 选择 `File → Clone Repository`，从 GitHub 账号中选择刚建的仓库并克隆到电脑。
4. 把解压包**内部所有文件与目录**复制进克隆出的仓库目录。如果有冲突，优先使用本包的 README / LICENSE（但保留 `.git` 文件夹，不要删除）。
5. 回到 GitHub Desktop，在 Changes 查看新增文件并 `Commit to main`。
6. 点击 `Push origin` 把本地提交上传到现有的 GitHub 仓库。

## 上传后：检查 GitHub Actions

1. 打开仓库的 `Actions` 标签，查看 CI workflow。
2. CI 会测试 Python 3.10 / 3.11 / 3.12、校验 SKILL.md、构建示例 HTML 并校验结构。
3. 只有 CI 全部通过才建议发布 Release。首次公共仓库可能需要启用 Actions。

## 可选：GitHub Pages 在线演示

1. 仓库 `Settings → Pages`，选择 `Deploy from a branch`。
2. 选择 `main`、`/docs` 文件夹，点击 Save。
3. 部署完成后访问 GitHub 提供的 URL；其默认首页是仓库里的 `docs/index.html`。
4. 该页面是原创的虚构演示，不包含 VLN-AR 论文或未经授权的原图。

## 发布第一个版本 v0.1.0

1. 打开 GitHub 仓库主页右侧的 `Releases → Draft a new release`。
2. 新建 Tag：`v0.1.0`。
3. Release Title：`Visual Paper Reader v0.1.0 — Public Preview`。
4. Release Notes 说明当前已支持 JSON-to-HTML、章节内嵌配图和自测；**PDF 学术理解需要 AI Agent 提供**。
5. 确认没有敏感文件及版权问题，然后 `Publish release`。

## 必学的 Git 名词

- **Repository**：代码仓库，就是你项目的公开文件夹。
- **Commit**：给文件变更保存一个版本快照。
- **Push**：把本地版本同步到 GitHub。
- **Branch**：并行开发线；`main` 通常是主线。
- **Release**：给某个稳定版本加标签，并发布下载入口。
- **Fork / Pull Request**：其他人复制仓库、修改后申请把改动合并回来。

官方教程：https://docs.github.com/en/desktop/overview/creating-your-first-repository-using-github-desktop
