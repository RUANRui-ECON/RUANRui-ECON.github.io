# 更新研究解读和近期发表

新闻发布会论文的文字和图表数据都在 [index.md](../content/research/press-conferences/index.md)。首屏使用纯文字排版，不需要配图。修改后在项目根目录运行 `hugo server --disableFastRender`，打开 [本地预览](http://localhost:1313/research/press-conferences/)。

## 把新论文加入研究专题

先更新中英文简历里的题录，完整论文目录会同步更新。在 [中文专题](../data/research_showcase.json) 和 [英文专题](../data/research_showcase_en.json) 中，找到对应专题的 `papers` 数组，填入论文信息。每篇论文只选一种链接：

- 有独立解读页时，填 `"ref": "/research/monetary-policy"` 这样的站内路径；只有长摘要时，填对应的 `/posts/...` 路径。
- 直接跳转到期刊原文时，填 `"url": "https://doi.org/..."`，可参考 Applied Economics Letters 这篇论文。

加上 `"recent": 1` 就会同时出现在“研究”页的“近期发表”，数字越小越靠前。将旧论文移出“近期发表”只需去掉它的 `recent` 字段，专题和目录中的记录仍然保留。中英文的排序需保持一致。

## 给另一篇论文新增解读

1. 在 `content/research/` 下建一个英文短名目录，在其中新建 `index.md`。只复制下方示例，或参考新闻发布会论文。不要照搬它的 `showcaseKey`，这个字段只为已有三步示意图保留。
2. 填写展示标题、导语、正式题录、原文链接和正文。已有长摘要时把 `summary` 设为文章的源文件路径（省略 `content` 和 `/index.md`）。已在论文目录中关联这篇长摘要的条目会自动出现“研究解读”。没有长摘要时用 `catalog`，如中文简历发表论文中的中文第 [20] 条为 `cn20`，英文第 [4] 条为 `en4`。如果简历重新编号，请复核此字段。
3. 生成的网址为 `/research/目录短名/`。新增解读不会自动替换首页三篇精选。英文解读的标题和简介放在 `index.en.md`，内容和目录编号放在 `data/research_showcase_en.json` 中对应的 `studies` 条目，可参考 `monetary`。

```yaml
---
title: "用一句话说明研究问题"
description: "用一两句话介绍结论。"
paper:
  title: "论文正式标题"
  authors: ["第一作者", "第二作者"]
  journal: "期刊名"
  year: 2026
  volume: 1
  issue: 1
  pages: "1-20"
  citekey: Author2026
  url: "https://example.org/"
  # summary: "/posts/长摘要目录名"
  # catalog: cn17
findings:
  - title: "主要结果"
    text: "说明比较对象、时间和结果的量级。"
method:
  title: "数据与研究设计"
---

在这里用 Markdown 写研究方法。
```

## 图表和补充材料

英文期刊使用文章编号时，参考 [JCF](../content/research/risk-disclosure/index.md) 的 `article`、`bibauthors` 和 `gbauthors`，不需要填写期号和起止页码。

样本概览 `facts`、图表 `chart`、方法示例 `method.example`、问答 `method.questions`、政策启示 `implication` 都可以省略。每组 `series` 的数值与 `labels` 一一对应，数值放在引号内以保留小数位数。多组指标自动出现切换按钮。

默认横条图与 `type: columns` 竖向柱图使用非负值。若横条图包含负值，在 `chart` 中设置 `signed: true`，`scale` 是正负两端的绝对值上限。在每组 `series` 中可用 `muted: [2]` 将第三个估计值显示为斜纹（从 0 编号），并在图注说明显著性标准。若展示误差降幅，请同时标出原始系数、单位和比较基准。
