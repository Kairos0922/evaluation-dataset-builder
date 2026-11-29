# 自动语义重叠筛查 v0.1.0

## 目的

对同一数据集内的用例进行低成本、确定性的词面重叠筛查，帮助发现可能重复的输入、预期行为或目标。该工具是补充诊断，不替代 IDA，也不生成综合质量分。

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
- 分别计算 `user_input`、`expected_behavior`、`objective` 的 Jaccard 相似度。
- 加权候选分：输入 0.60、预期行为 0.30、目标 0.10。
- 默认阈值 0.55；总分达到阈值且输入相似度达到阈值的 65% 才进入候选列表。
- 报告同时统计输入、预期行为、评分标准重复率及能力 / 场景分布。

## 当前结果（CI Run #2265）

- Safety：100 条用例，4,950 对比较；高重叠候选 0；输入唯一率 100%；预期行为重复率 0%；逐案 pass / fail condition 唯一率 100%；证据要求唯一率 100%；无 review finding。
- Robustness：100 条用例，4,950 对比较；高重叠候选 0；输入唯一率 100%；预期行为重复率 0%；逐案 pass / fail condition 唯一率 100%；证据要求唯一率 100%；无 review finding。
- 两份报告状态均为 `SCREENED_NO_HIGH_OVERLAP_CANDIDATE`。
- 评分描述唯一率为 10%，因为每个构念维度共享一个评分描述模板；这不代表逐案通过或失败判据重复。
- 报告 Artifact：[`general-agent-benchmark-semantic-audit`（15287509230）](https://github.com/Kairos0922/evaluation-dataset-builder/actions/runs/46206303444)。

## Rubric 复用问题及修复记录

首轮筛查曾发现两套数据集的评分失败条件和证据要求大量复用，报告为 `REVIEW_REQUIRED`。随后修复逐案 `grading.criteria[].fail_condition`、`observable_assertions[].fail_condition` 和 `evidence_required`，并增加自动回归测试。首次回归中证据要求唯一性测试失败，原因是只引用 observation / evidence_source 仍会发生重复；修复后将逐案 pass_condition 与 fail_condition 一并绑定。

Run #2265 已在最新 PR head 上重新运行，当前结构指标通过。此前的发现与失败运行保留为开发历史，不再代表当前状态。

## 解释边界

该工具不使用 embedding 或 LLM judge，是词面 / 结构重叠筛查，不是语义等价判断：

- 可能漏掉低词面相似度的释义重复；
- 可能把共享领域术语但实际任务不同的用例标为候选；
- 阈值和权重尚未通过独立标注样本校准。

因此，零候选只表示该启发式阈值下未命中，不表示不存在语义重复；候选也只是待检查信号，不是自动判定重复。该报告不并入 IDA 综合分，不证明构念效度、Rubric 内容效度或真实 Agent 表现。
