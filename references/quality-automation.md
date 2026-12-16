# Python 证据链预检

在已获准检查的本地冻结包内运行，只读取清单和声明的文件。需要 Python 3.10+，不装依赖，不联网，不执行输入中的代码。路径限定为清单所在目录内的相对文件；不跟随越界的符号链接。校验失败退出 1，记具体原因；通过不得写成稿件放行。

```bash
python scripts/evidence_check.py path/to/manifest.json
python -m unittest discover -s tests -p "test_evidence_check.py" -v
```

清单结构示意（哈希处必须替换为自己冻结文件的真实 SHA-256）：

```json
{
  "schema": "evidence-v1",
  "files": [
    {"id": "D1", "kind": "data", "path": "values.csv", "sha256": "实际文件的 SHA-256"},
    {"id": "R1", "kind": "citation", "path": "source.pdf", "sha256": "实际文件的 SHA-256"}
  ],
  "claims": [
    {"id": "C1", "verification": "numeric", "evidence": [{"file": "D1", "locator": "amount列，第2–4行"}]},
    {"id": "C2", "verification": "manual", "evidence": [{"file": "R1", "locator": "第4页，图2"}]}
  ],
  "checks": [
    {"claim": "C1", "file": "D1", "column": "amount", "op": "mean", "expected": "4.0", "tolerance": "0.001"}
  ]
}
```

- **机器查**文件类型枚举、清单 ID 唯一、文件存在且内容哈希匹配、主张指向已核文件、数值检查绑定该主张已引源。CSV 必须为 UTF-8、唯一列头、行完整；指定列要有有效十进制值。仅支持 `count/sum/mean/min/max`，`count`是指定列的合法数值行数，不能代独立样本量。对筛选或换算后的指标，先私下冻结相应输出表并人工核筛选；检查器不擅自删除缺失值或另做清洗。
- **人查**源是否授权、采集是否真实、页/节定位是否准确、计算口径与解释、引文支持程度、图和统计或理论方法是否成立。SHA-256 只说明文件和已记摘要相同，不证明原件真实或不敏感。报告要区分复算量和仅做了链接检查的主张；复杂统计、外部源核验和适用红线按原模块另做。测试数据全部合成。
