# Academic Paper Workflow · 学术论文 Skill

**从选题、查文献和研究设计，到写作、绘图、独立审稿、选刊、返修与录用归档。** 一个 Skill 按任务加载对应模块，不要求一次跑完整个流程。项目最初是 `academic-figure-style`；科研绘图现为整个工作流中的一个模块。

A reader-first academic workflow for research design, evidence checks, manuscript writing, reproducible figures, simulated peer review, journal selection, revision, and archiving.

## 按任务开始

让支持 Agent Skills 的助手读取 [SKILL.md](SKILL.md)，保留 `agents/`、`references/` 的相对路径。需要运行绘图示例时，再保留 `scripts/` 和 `examples/` 并安装依赖。

> 使用 academic-paper-workflow 检查引言和主图。先指出同行第一次阅读在哪一处断线，再列要核的证据。只检查，不改稿。

| 你要做什么 | 从这里开始 |
|---|---|
| 阶段验收、定点回退、专家交接与分歧复核 | [阶段总控](references/stage-control.md) |
| 纯数学、工程技术、人工智能、自然、社会、人文或综述 | [七类研究路线](references/paper-routes.md) |
| 逐篇精读、提取知识或规划数据与代码共享 | [精读与共享](references/literature-and-sharing.md) |
| 统计设计、报告及文件哈希与 CSV 复算 | [统计分析](references/statistical-analysis.md) · [机器预检](references/quality-automation.md) |
| 判断题目值不值得做、梳理文献、设计研究 | [学术全周期](references/research-lifecycle.md) |
| 核对数据、统计、推导和引用 | [证据核验](references/evidence.md) |
| 写标题、摘要、正文或结论 | [写作与语言](references/writing.md) |
| 画图、继承例图、检查实际成图 | [科研绘图](references/figures.md) · [例图继承](references/figure-style-inheritance.md) |
| 冷读、模拟编辑初筛、独立审稿 | [独立审稿](references/review.md) · [编辑初筛](references/editorial-screen.md) |
| 按范围、预算、收录和速度排序期刊 | [期刊选择](references/journal-selection.md) |
| 准备投稿包、逐条返修或诊断拒稿 | [投稿与返修](references/research-lifecycle.md#p1期刊决策与正式反馈) · [真实反馈校准](references/external-review-calibration.md) |
| 检查 Word/PDF，区分当前稿、历史轮次和实际投稿件 | [手稿排版](references/format.md) · [项目与投稿归档](references/project-management.md) |

## 本地质量预检

[用法和验收边界](references/quality-automation.md)：用 Python 标准库核对证据清单、SHA-256 和声明的 CSV 比对。只检查已有文件和简单派生量，不运行用户脚本，不替代专业复核。

机制启发：[SCI-Skills](https://github.com/DT-wanf/SCI-Skills/tree/dbb59f586d9d9763813a1884b4dbdc77916abb43)（上游 Apache-2.0）。本仓的七类路线、验收规则和 Python 检查器独立编写，未引入上游代码或依赖；本仓 MIT 不变。

## 写作、审稿和选刊用三套标准

- **写作**：以读者为中心，要求准确、逻辑、清晰、凝练、自然。
- **审稿**：学术价值、原创性、正确性、可信性、完整性、可读性、适配性。正式整稿交付前先做信息隔离冷读。18 条论文红线优先于分数；[八维评分](references/quality.md)只用于完成度，不推算分区、录用率或真实编辑决定。
- **选刊**：先核预算、收录、合规与重大出版风险，再比较近期同题、同稿型论文。核清首次决定与录用时间的区别，以及所选出版路线的实际费用。匹配优先于分区；候选按顺序安排，不一稿多投。

凑不齐的证据和不能核实的信息要标明。准备稿件、内部审稿和归档都不等于获得投稿授权。正式投稿历史保存实际提交件、期刊决定和往来邮件，与内部模拟审稿分开。

## 例图到成图：可运行的绘图示例

[参数说明](references/configured-rendering.md) · [配置模板](references/figure-style-template.json) · [并排成图和复核记录](examples/reference-style/visual-review.md) · [图形选型](references/chart-recipes.md)

脚本通过 `--style` 读取配置，可改变实际输出的配色、字体、线宽和版宽。不自动识别例图；先看实际参考、提取参数，再用真实成图验收。回归测试检查 SVG、PDF、PNG 及配置变更前后数据是否保持一致；布局和学术表达仍需实际看图。

```bash
python -m pip install -r requirements.txt
python scripts/generate_chart_examples.py --output-dir build/examples
python scripts/draw_grouped_bars.py --style examples/reference-style/figure-style.json --output-dir build/examples
python -m unittest discover -s tests -v
```

以下两步可选，需要 Inkscape：

```bash
python scripts/render_reference_comparison.py --output build/comparison.png
python scripts/line_text_audit.py build/examples/C02-Ternary-Scatter.svg build/overlap.png
```

线字检查只提示部分可编辑 SVG 文字与描边的接触，不替代按最终栏宽检查 PDF。

[MIT 许可证](LICENSE)。公开仓库仅包含通用指南、代码、原创示意和合成数据，不含用户参考图、私有稿件、研究数据或期刊往来邮件。
