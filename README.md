# 阮睿的个人主页

采用校园大图与深绿色的 C 方案。站点继续使用 Hugo，资料直接读取 `content/` 中的 Markdown，GitHub Actions 在 main 分支更新后构建并部署 GitHub Pages。

## 日常维护

- 简历、论文目录与工作论文：`content/about/index.md`。研究页从简历自动生成发表论文与工作论文列表。
- 文章与附件：`content/posts/`。保留现有文件夹和文件名即可保持原网址。
- 首页研究展示：三个研究专题与三篇图解，内容集中在 `data/research_showcase.json`；原论文目录继续从简历生成。
- 专题与图解页面：`content/research/`，使用原生 Hugo 模板。图示在 `layouts/partials/campus/showcase/`，交互和样式在 `assets/campus/showcase.js`、`showcase.css`。
- 研究主题、课程分类：文章中的 `research_topics`、`courses`、`categories`。
- 导航与身份信息：`config.toml`；版式与脚本：`layouts/partials/campus/` 和 `assets/campus/`。

## 本地检查

使用 **Hugo Extended 0.128.0**，与 GitHub Actions 保持一致。生产构建无需 Python 包或 Node.js 依赖。

```powershell
hugo server --disableFastRender
```

生成并检查生产版本（验证仅需 Python 标准库）：

```powershell
hugo --minify --cleanDestinationDir
python -X utf8 tests/verify_site.py --root public
```

也可执行 `./tests/site-contracts.ps1 -Hugo <hugo.exe路径>`，检查结果写入临时目录并在结束后清理。

## 推送与部署

推送源文件到 main 分支后，现有 `.github/workflows/hugo.yml` 会构建、检查内容与站内链接，再部署 GitHub Pages。GitHub 仓库 Pages 设置应继续选择 GitHub Actions。原 `baseURL` 和文章网址保持不变。

`sites/` 是单独的 Sites 版本，包含嵌套仓库和临时部署归档，已忽略，不随本项目推送。`.preview-campus/` 是本次本地检查目录，也已忽略。历史跟踪的 `public/` 文件本次未改动；后续不要手工提交构建产物，部署使用 Actions 的新构建。

所有正文、附件和本次开始前已有的简历修改均保留。部分原始 Markdown 的排版由 Hugo 原生渲染；页面层补齐脚注锚点并修正一处重复展示标题，不改写研究内容。
