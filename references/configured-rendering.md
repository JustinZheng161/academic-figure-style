# 执行配置和可验证范围

项目可以从 [模板](figure-style-template.json) 开始，用实际参考图提取的参数替换空值。本仓库提供两个示例绘图入口：

```bash
python scripts/generate_chart_examples.py --style my-figure-style.json --output-dir build/examples
python scripts/draw_grouped_bars.py --style examples/reference-style/figure-style.json --output-dir build/reference
python scripts/render_reference_comparison.py --output build/comparison.png
python -m unittest discover -s tests -v
```

生成并排图的 `render_reference_comparison.py` 需要 Inkscape；两个绘图脚本本身不需要。无 `--style` 时保留已有示例默认。两脚本共享解析和字体解析逻辑。外部论文的图件并不会被自动分析；作者或审阅者必须实际看参考图并填写本项目配置。

| 键 | 实际作用 |
|---|---|
| `canvas.width_mm`、`canvas.aspect_ratio` | 两脚本 SVG/PDF/PNG 的物理版宽及宽高比（宽÷高） |
| `typography.family`、`typography.point_sizes` | 按实际安装字体绘制；支持 body、axis、legend、title、note、panel_label。仅用于相应渲染器拥有的文本角色，不能保证任意 Unicode 字符的字体覆盖 |
| `strokes.axis_pt`、`strokes.series_pt` | 坐标轴线宽；系列线宽用于轨迹线、分类柱边框与分组柱边框，不应无差别改变网格、阈值、误差条帽或其他标记 |
| `palette.semantic_colors` | ink、muted、class_a 至 class_d、probe_1 至 probe_4；各入口只使用自身需要的语义 |
| `palette.ramps` | 八图脚本中的 signed、effect、count、density 色带 |
| `axes.tick_direction` | 带坐标轴的图支持 in、out、inout |
| `layout.axes_bounds`、`layout.legend_y` | 分组柱图绘图区 `[左, 下, 宽, 高]` 与图例锚点，按画布比例 |
| `axes.category_label_rotation`、`axes.category_label_wrap` | 分组柱图标签角度与换行字符数 |

空值表示沿用默认；错拼字段、无效颜色、失配尺寸和不存在的字体会在绘图前报错。参考来源、偏离记录和模板中的部分布局参数由人工决定，不宣称自动继承；两个 `*-style-receipt.json` 文件列出有效设置、配置 SHA-256 和未消费的具体项目。示例负责证明接到配置后的真实效果，不能替代按不同论文的数据、版面和真实例图编写绘图代码。

[原创参考图→配置→并排验收](../examples/reference-style/visual-review.md) 与 [成图回归](../tests/test_configured_style.py) 不上传用户资产。测试检查 SVG 的实际字体、颜色和笔画，检查 PDF 的宽高和字体记录，检查 PNG 颜色像素，并比对配置变更前后 CSV 不变；自动检查不判定学术构图是否达标。
