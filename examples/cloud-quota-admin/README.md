# 示例交付包：cloud-quota-admin

这是一个**完整交付包**的参照样例，用来演示 v0.1.0 的交付契约长什么样。所有业务规则、编号和接口都是合成数据。

## 这个示例能证明什么

- 交付契约（X0–X11）是可满足的，不是纸面要求。
- 一个包可以在**没有任何一条状态高于证据**的情况下交付：8 条用例里 7 条 `candidate`、1 条 `needs_info`，全部 `DESIGN_ONLY`。
- `needs_info` 的写法：稳定缺口 ID + 受影响结论 + 所需证据 + 责任角色。

## 这个示例不能证明什么

- **不证明** Builder 生成的数据集具备测量效力。
- **不证明**判定契约正确：它们未经独立评审。
- **不证明**用例覆盖了真实任务分布：覆盖率是设计覆盖率。
- **不构成**任何真实运行证据：全部用例 `execution_status = DESIGN_ONLY`。

## 校验

```bash
python scripts/check_deliverable.py \
  --cases examples/cloud-quota-admin/cases.jsonl \
  --manifest examples/cloud-quota-admin/manifest.json \
  --source-map examples/cloud-quota-admin/source-map.json \
  --coverage-matrix examples/cloud-quota-admin/coverage-matrix.json \
  --quality-report examples/cloud-quota-admin/quality-report.md \
  --output artifacts/deliverable-check.json
```

期望结果：`overall_status: PASS`，0 个失败项，生成结果见 `deliverable-check.json`。

## 文件

| 文件 | 内容 |
|---|---|
| `cases.jsonl` | 8 条用例 |
| `manifest.json` | 数据集清单（含「不支持的用途」） |
| `source-map.json` | 3 条来源注册记录 |
| `coverage-matrix.json` | 5 个覆盖项 |
| `quality-report.md` | 六段式质量报告 |
| `deliverable-check.json` | 契约检查结果 |
