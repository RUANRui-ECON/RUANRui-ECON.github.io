# C 方案 GitHub Pages Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [x]`) syntax for tracking.

**Goal:** 将用户选定的校园大图、深绿色 C 方案应用到原 Hugo 项目，交付可由用户直接 push 的版本。

**Architecture:** 继续使用 Hugo 与现有 GitHub Actions，所有资料直接从 content 读取。共享校园版式覆盖页面模板；研究目录从完整简历生成。保留文章与分类网址，不以 Sites 静态副本作为内容源。

**Tech Stack:** Hugo Extended 0.128.0、Go templates、CSS、原生 JavaScript、Python 标准库验证。

**Spec:** 用户已选择的 C 方案，及本次“本地修改后由用户 push 到 GitHub”的要求。

## Global Constraints

- 修改指定原工作目录；不推送、不提交，不改动用户现有简历正文。
- 保留 content 的全部文件与附件，保留既有 URL。
- 不修改 themes/LoveIt 内部文件；通过项目模板覆盖。
- GitHub Actions 继续部署 public；构建版本保持 Hugo Extended 0.128.0。
- Sites 子项目、部署归档、临时预览不纳入原仓库提交。

## Review Focus

- 论文正文图片和 PDF 必须能访问，图片不依赖旧主题 lazyload 脚本。
- 中文标题锚点、简历长表格、手机目录不能造成页面横向溢出。
- 全部 22 篇原文和完整简历的文字与源文件应保留。
- 论文筛选不能遗漏英文论文，工作论文另列，沿用源状态。
- CI 使用的旧版 Hugo 必须能编译，新模板不依赖 Python 生成步骤或本机路径。

### Task 1: 共享版式与页面

**Files:** assets/campus/；layouts/partials/campus/；原页面覆盖模板；config.toml。

**Interfaces:** 所有页面仍定义 content block，由新 baseof 输出；文章链接直接使用 Page.RelPermalink；正文使用 Page.Content；简历从 /about 的 RawContent 读取。

- [x] 添加针对 C 方案结构、原文与链接的构建检查，确认旧布局不能满足新方案。
- [x] 接入校园图、肖像、导航、研究、教学、文章与简历页面。
- [x] 完整构建，检查全部站内链接、锚点、图片与 PDF。

### Task 2: GitHub 构建与交付

**Files:** .github/workflows/hugo.yml；.gitignore；README.md；tests/site-contracts.ps1；tests/verify_site.py。

**Interfaces:** CI 构建产物仍在 public；验证脚本仅依赖 Python 标准库，不加入新的生产构建依赖。

- [x] 忽略 Sites 子项目和临时产物；保持原 Git 仓库配置与用户修改。
- [x] 使用 Hugo Extended 0.128.0 生产构建，并对仓库部署子路径做一次检查。
- [x] 检查手机显示、论文筛选、文章分类和原文图片；交付预览和修改说明，由用户 push。

## Execution ledger

- Ruling: 用户明确要在给定路径修改后自行 push，因此在当前目录修改，保留原有未提交简历，不创建其他工作树或代为提交。
- Baseline: 本机 PATH 的 Hugo 为 0.140.2；在受限环境启动发生 DLL 错误，正常权限可启动。最终验证使用 CI 固定的 0.128.0 Extended。

- Verification: Hugo Extended 0.128.0 在原域名与 /profile/ 子路径下均构建成功；76 个 HTML、23 个正文页、2104 个页面/样式引用均通过验证。
- Preservation: content 50 个原始文件的 SHA-256 与任务开始前快照一致，包括用户已有的简历修改。旧 public 产物未改动。
- Review: 独立代码审查发现两项问题：Windows 非 bundle 配图路径、未来 publishDate 的校验优先级。均已修复；对应严格 URL 检查及 7 个发布日期单元测试通过，浏览器确认配图加载。
- Browser: 桌面首页图片正常；手机简历无页面横向溢出，7 张表格在容器内滚动；论文与文章分类/搜索正常。
- Delivery: 当前 main 工作区保留未提交改动，未执行 commit 或 push。Sites 与临时产物已忽略。
- 2026-10-22：用户授权自动 commit 与 push。提交前再次通过固定版本完整构建、7 项发布日期测试和 2104 处引用检查；将 C 方案与用户既有简历更新一并提交，正常推送 origin/main。
