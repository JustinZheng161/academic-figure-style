# Academic Figure Style

一套面向 Nature 系列及其他外文 SCI 期刊的图件绘制和验收工作流。没有适用于所有 SCI 期刊的统一版式；投稿前以目标期刊当前作者指南为准。先确定图要证明或解释什么，再选择数据编码；最终检查的是论文实际栏宽下的 PDF，而不是源文件缩略图。

- [SKILL.md](SKILL.md)：架构图、流程图、数据图及交付前检查。
- [数据图画法与数据来源](references/chart-recipes.md)：按研究问题择图，含 14 种画法的索引。
- [原创合成示例](examples/ternary-scatter.svg)：可编辑三元散点；生成脚本包含另外八种示例。
- [线字候选冲突脚本](scripts/line_text_audit.py)：将 SVG 的部分可编辑文字和线条分开渲染，提示检查位置。

## 复现

```bash
python -m pip install -r requirements.txt
python scripts/generate_chart_examples.py --output-dir build/examples
python scripts/draw_grouped_bars.py --output-dir build/examples
python scripts/line_text_audit.py build/examples/C02-Ternary-Scatter.svg build/overlap.png
python -m unittest discover -s tests -v
```

绘图脚本输出 SVG、PDF、PNG 和 CSV。省略 `--output-dir` 时仍写到脚本目录。合成样图的 PDF 页面宽度为 106.68 mm（分组柱图为 100 mm），不等同于目标期刊栏宽。相同依赖和字体环境下，固定样例可以反复生成用于对照。

线字脚本另需命令行可用的 Inkscape。它分别渲染可编辑 SVG 字形和可见描边，红色提示接触位置。它不识别转曲字、栅格文字或通过 `<use>` 复用的节点；任一掩膜为空时结果不确定。零接触不代表无压字，更不替代真实栏宽下的灰度校样和 PDF 目测。

MIT。仓库只发布原创指南、代码和合成示例；不含第三方论文图片、私人附件、私人链接或研究原始数据。
