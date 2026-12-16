# Academic Paper Workflow · 学术论文 Skill

一个入口，覆盖写作与语言、科研绘图、证据核验、手稿排版和独立模拟审稿。原绘图 Skill 已成为其中一个模块，原有脚本和合成示例继续保留。

## 使用

将本仓库作为一个 Skill 使用，保留 `SKILL.md`、`agents/` 和 `references/` 的相对位置。可让支持 Agent Skills 的助手读取 [SKILL.md](SKILL.md)，再指定本次任务，例如：

> 使用 academic-paper-workflow 检查引言与主图。先指出第一次阅读卡在哪里；只给意见，不改稿。

| 任务 | 指南 |
|---|---|
| 写作与语言 | [让读者先看懂问题](references/writing.md) |
| 科研绘图 | [按证据设计图版](references/figures.md) |
| 数据与文献 | [逐条核验来源与结论](references/evidence.md) |
| 手稿排版 | [Word、PDF 与投稿版本分离](references/format.md) |
| 项目管理 | [一个日志、一个当前入口和独立投稿史](references/project-management.md) |
| 独立模拟审稿 | [先冷读，再评分](references/review.md) |

[论文质量验收与八维评分](references/quality.md) 按稿型核对问题、方法、证据和结论。模拟评分不是期刊外审，不能代替数据、文献复核或实际录用判断。

## 参考图 → 配置 → 成图

[例图继承与独立视觉验收](references/figure-style-inheritance.md) · [配置字段与边界](references/configured-rendering.md) · [并排实图与复核记录](examples/reference-style/visual-review.md)

两套示例脚本都支持 `--style`，不是只保存配置模板。仓库示例只使用原创参考图与合成数据，不含用户原图。

## 复现绘图示例（可选）

详见[绘图进阶指南](references/figure-style-advanced.md)与[图形选型](references/chart-recipes.md)。

```bash
python -m pip install -r requirements.txt
python scripts/generate_chart_examples.py --output-dir build/examples
python scripts/draw_grouped_bars.py --style examples/reference-style/figure-style.json --output-dir build/examples
python scripts/render_reference_comparison.py --output build/comparison.png
python scripts/line_text_audit.py build/examples/C02-Ternary-Scatter.svg build/overlap.png
python -m unittest discover -s tests -v
```

线字碰撞脚本另需 Inkscape，只提示部分可编辑 SVG 文字与描边的接触，不能替代对实际栏宽 PDF 的检查。
仓库使用 [MIT 许可证](LICENSE)，仅包含通用指南、代码和合成示例，不公开任何私有稿件或研究数据。
