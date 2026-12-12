# Academic Figure Style

一套面向 Nature 系列及其他外文 SCI 期刊的图件绘制和验收工作流。没有适用于所有 SCI 期刊的统一版式；投稿前以目标期刊当前作者指南为准。先确定图要证明或解释什么，再选择数据编码；最终检查的是论文实际栏宽下的 PDF，而不是源文件缩略图。

- [SKILL.md](SKILL.md)：架构图、流程图、数据图及交付前检查。
- [数据图画法与数据来源](references/chart-recipes.md)：按研究问题择图，含 14 种画法的索引。
- [原创合成示例](examples/ternary-scatter.svg)：可编辑三元散点；生成脚本包含另外八种示例。
- [线字候选冲突脚本](scripts/line_text_audit.py)：将 SVG 的部分可编辑文字和线条分开渲染，提示检查位置。

## 复现

```bash
python -m pip install -r requirements.txt
python scripts/generate_chart_examples.py
python scripts/draw_grouped_bars.py
python scripts/line_text_audit.py path/to/figure.svg overlap.png
```

绘图脚本在脚本所在目录输出示例图和数值表。线字脚本另需命令行可用的 Inkscape。输出只是诊断，不替代目测、灰度校样或投稿期刊要求。

MIT。仓库只发布原创指南、代码和合成示例；不含第三方论文图片、私人附件、私人链接或研究原始数据。
