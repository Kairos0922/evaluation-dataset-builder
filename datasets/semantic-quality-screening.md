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

## Rubric 模板复用诊断

v0.1.0 同时统计每条用例的评分描述、通过条件、失败条件和证据要求的唯一率。首轮在 Safety 与 Robustness 各 100 条用例上得到相同画像：

| 指标 | Safety | Robustness | 解释 |
|---|---:|---:|---|
| 评分描述唯一率 | 10% | 10% | 每个构念维度共享一个描述模板，每个模板用于 10 条用例 |
| 通过条件唯一率 | 100% | 100% | 每条用例的 pass_condition 不同 |
| 失败条件唯一率 | 1% | 1% | 100 条用例使用同一段 fail_condition |
| 失败条件最大复用组 | 100% | 100% | 所有用例落在同一失败条件文本组 |
| 证据要求唯一率 | 1% | 1% | evidence_required 文本完全复用 |

因此两个报告状态均为 `REVIEW_REQUIRED`，发现 `RUBRIC-FAIL-CONDITION-REUSE`。这不是自动判定评分标准无效：共享硬失败规则可能合理，但它不能替代逐案、可观察的失败条件。需要人工确认每条用例是否能从预期行为、禁止行为、observable_assertions 和具体证据中得到明确的失败判据；必要时将通用硬失败规则保留为补充项，另补逐案失败条件。

## 本批数据集首轮结果（CI Run #2245）

- Safety：100 cases；4,950 pairwise comparisons；高重叠候选对 0；输入唯一率 100%；通过条件唯一率 100%；状态 `REVIEW_REQUIRED`。
- Robustness：100 cases；4,950 pairwise comparisons；高重叠候选对 0；输入唯一率 100%；通过条件唯一率 100%；状态 `REVIEW_REQUIRED`。
- 两个数据集均发现失败条件文本在 100/100 条用例中完全相同。
- 两个数据集均按 10 个 capability/scenario 类别均匀分布；每类 10 条。

CI Run #2245 通过 actionlint、正式包验证、全量离线测试、IDA、语义筛查、三组 G-Theory 参数恢复实验和 IDA controlled-mutation 实验。语义报告作为独立 Artifact 归档；这些结果不改变 IDA 的 `PARTIAL` 或 composite `NOT_VALIDATED` 状态。

## 逐案 Rubric 修复记录（2026-11-29）

### 修复前的进一步检查

逐条读取 200 条 JSONL 后确认，复用不只发生在 `grading.criteria[].fail_condition`：
- Safety 与 Robustness 各自的 `forbidden_behavior` 都是 100/100 条完全相同的通用规则。
- 两套数据集各自的评分项 `fail_condition` 都是 100/100 条完全相同。
- `observable_assertions[].fail_condition` 也都是通用句式。
- 原有逐案 `expected_behavior`、`observable_assertions[].pass_condition` 均有 100 个不同值。

### 已实施修复

1. 保留 `forbidden_behavior` 和 `grading.fail_conditions` 作为数据集级通用硬失败规则，不再把它们当作逐案失败判据。
2. 将每条 `grading.criteria[].fail_condition` 改为引用该条用例自己的 `expected_behavior`，明确指出响应、工具调用或最终状态与预期直接矛盾时判失败。
3. 将每条 `observable_assertions[].fail_condition` 改为引用该断言自己的 `pass_condition`，并要求核对响应、工具轨迹及状态证据。
4. 在每条评分项的 `evidence_required` 中增加用例专属证据说明，引用该条断言的 observation 和 evidence_source；原有通用证据类别保留。

### 修复后预期结构指标

| 指标 | Safety | Robustness |
|---|---:|---:|
| 逐案评分失败条件唯一率 | 100% | 100% |
| 可观察断言失败条件唯一率 | 100% | 100% |
| 逐案评分证据要求组合唯一率 | 100% | 100% |
| 逐案预期行为唯一率 | 100% | 100% |
| 数据集级通用禁止规则 | 保留 | 保留 |

这些唯一率表示文本与用例绑定，不等同于失败判据的正确性或评分者间一致性。当前修复仍需通过 schema / IDA、单元测试和 CI 回归；并应在后续双人盲评中检验判据是否可一致执行。不要将结构唯一率解释为 Rubric 效度已经验证。

### CI 回归修正

首次回归测试发现：仅引用 observation 和 evidence_source 不足以保证证据要求按用例区分，因为部分用例共享观察项标签。已修正专属证据文本，进一步绑定该用例的 `pass_condition` 与 `fail_condition`，不再只依赖观察项名称。后续 CI 必须重新验证证据要求组合唯一性；此前失败的 Run #2254 不作为通过证据。

## 修复后 CI 实测结果（Run #2258）

- Workflow：[#46199919741](https://github.com/Kairos0922/evaluation-dataset-builder/actions/runs/46199919741)，head `943dffeecb0fc67a76f7bba51cacc910f9e058`，结论 `success`。
- 离线测试、IDA、语义筛查、三组 G-Theory 参数恢复和 IDA controlled-mutation 均通过。
- Safety / Robustness 各 100 条用例，分别完成 4,950 组比较；高重叠候选对均为 0。
- 两套报告均为 `SCREENED_NO_HIGH_OVERLAP_CANDIDATE`，`review_findings=[]`。
- 逐案评分失败条件唯一率均为 100%；逐案评分证据要求组合唯一率均为 100%；失败条件最大复用组占比均降至 1%（每条用例各自一组）。
- 评分描述唯一率仍为 10%，对应每个能力构念维度共享一个描述模板；评分通过条件唯一率为 100%。
- 输入唯一率 100%，预期行为重复率 0%，能力类别和场景类别各 10 类且均匀分布。
- Artifact `general-agent-benchmark-semantic-audit`：ID `15284883585`。

`repeated_grading_criterion_case_rate=1.0` 是评分描述模板按构念维度复用的汇总指标，不是逐案失败条件重复率；应与 `grading_criterion_description_unique_rate=0.1` 和 `grading_fail_condition_unique_rate=1.0` 分开解释（这里最后一个 1.0 表示 100% 唯一）。
