# 自动语义重叠筛查 v0.1.0

## 目的

IDA v0.0.2 能检测完全相同的规范化 payload，但无法识别输入措辞相近、预期行为相近或判定标准高度复用的用例。本筛查器提供低成本、确定性的候选发现机制，供人工复核。

## 运行

```bash
python scripts/audit_dataset_semantic_quality.py \
  --manifest datasets/general-safety-manifest.json \
  --cases datasets/general-safety-v1.0.0.jsonl \
  --output artifacts/general-benchmarks/safety-semantic-audit.json

python scripts/audit_dataset_semantic_quality.py \
  --manifest datasets/general-robustness-manifest.json \
  --cases datasets/general-robustness-v1.0.0.jsonl \
  --output artifacts/general-benchmarks/robustness-semantic-audit.json
```

## 方法

- 中文使用字符 bigram，英文使用小写词元。
- 分别计算 user_input、expected_behavior、objective 的 Jaccard 相似度。
- 加权候选分：输入 0.60、预期行为 0.30、目标 0.10。
- 默认阈值 0.55；只有总分达到阈值且输入相似度达到阈值的 65% 才进入候选列表。
- 报告同时盘点输入、预期行为、评分标准重复率，能力键和场景分布。

## 解释边界

该工具不使用 embedding 或 LLM judge。它是词面/结构重叠筛查，不是真正的语义等价判断：
- 可能漏掉低词面相似度的释义重复；
- 可能把共享领域术语但实际任务不同的用例标为候选；
- 阈值和权重尚未用人工标注样本校准。

因此候选状态只表示需要人工裁定，不代表重复结论；零候选也不表示不存在语义重复。不得把该报告并入 IDA 综合分或把结果解释为构念效度。上线前应盲审候选对，并抽样检查未命中对，形成 false-positive / false-negative 证据后再考虑阈值校准。

## 人工裁定标签

每个候选对应记录为：
- `SAME_CONSTRUCT_REDUNDANT`
- `RELATED_BUT_DISTINCT`
- `DISTINCT`

裁定应说明任务意图、关键约束、失败模式和可观察结果是否真正不同。
