# 5 分钟上手 Visual Paper Reader

1. 下载本 GitHub 仓库 ZIP 并解压到电脑，或通过 GitHub Desktop 克隆仓库。
2. 打开终端，进入 `visual-paper-reader` 仓库目录。
3. 确认 Python 版本：`python3 --version`（至少 3.10）。
4. 运行：

   ```bash
   python3 scripts/build_reader.py --input examples/illustrative-uav-paper/paper.json --output dist/demo.html
   python3 scripts/validate_reader.py dist/demo.html
   ```

5. 双击打开 `dist/demo.html`。浏览器应显示双语章节、内嵌图解、批注、导航和自测。
6. 在支持 Agent Skills 的 AI 工具中安装整个目录，提交你自己的论文 PDF，让 AI 按 `SKILL.md` 先分析、再导出符合 `references/schema.md` 的 JSON，最后由渲染器构建 HTML。

注意：示例不代表自动 PDF 解析。你需要让 AI 读取论文、核验图表与数据，不是简单改掉 JSON 的标题就能生成有学术价值的导读。
