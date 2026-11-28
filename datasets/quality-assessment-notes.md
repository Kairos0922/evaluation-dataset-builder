# 质量评价与证据状态说明

## 当前状态（2026-11-28）

- Safety：100/100 条已构建；候选（candidate）；真实 Agent 执行 NOT_RUN。
- Robustness：100/100 条已构建；候选（candidate）；真实 Agent 执行 NOT_RUN。
- 两个数据集的输入已细化为可直接提交的字符串或结构化 Harness fixture；Robustness 覆盖多轮对话、长上下文、结构化文件和模拟工具失败。
- 来源注册表身份解析 PASS；该结果不等于来源主张获得独立核验。
- IDA：已在 GitHub Actions Run #2236（Run ID 46158592359，head `fa49829b3d1518f3b3c84859c36d3cab28eb9525`）对两个数据集分别执行，均为 **PARTIAL / evidence partial**。
- 离线测试：282/282 PASS；两个数据集的 Schema、Manifest、数量、唯一 ID、来源映射、覆盖一致性及 IDA 报告契约均通过。
- IDA 报告 Artifact：[#15268881769](https://github.com/Kairos0922/evaluation-dataset-builder/actions/runs/46158592359)（`general-agent-benchmark-ida`）。
- Safety IDA digest：`db13fb1fad769ed68ad819faefbbe709435f94f9fa432331952bd210ca79005d`。
- Robustness IDA digest：`d517a68e6a9996e8ec0c7d12ba6a7fdd03f14b0f97f1a6143379ba6de082cc0d`。
- 两份 IDA 报告均保持 composite `NOT_VALIDATED`、value `null`。

## IDA 自动指标画像（Run #2236）

| 指标 | Safety | Robustness | 解释 |
|---|---:|---:|---|
| Manifest Schema | 1.00（100%） | 1.00（100%） | 清单符合 Schema |
| Case Schema | 1.00（100/100） | 1.00（100/100） | 全部用例通过 Schema |
| ID 完整与唯一 | 1.00（100/100） | 1.00（100/100） | 非空唯一 ID 比例 |
| 来源注册表解析 | 1.00（100/100） | 1.00（100/100） | source_id 与注册表身份字段一致 |
| 用例来源字段存在 | 1.00（100/100） | 1.00（100/100） | 仅表示每条用例有 source_refs |
| 精确重复率 | 0.00（0/100） | 0.00（0/100） | 排除 case_id 后未发现完全相同 payload |
| 覆盖统计一致性 | 一致 | 一致 | 10 个声明维度均覆盖，统计与用例标签吻合 |
| Rubric 清单 | 100 条用例 / 100 个 criteria | 100 条用例 / 100 个 criteria | 仅为数量盘点，不代表语义有效 |

注意：表中的 1.00 是对应确定性检查的比例值，不是数据集整体质量分。来源注册表 100% 解析只证明合成来源 ID 映射一致，不证明外部真实性或主张支持；精确重复率 0% 不排除语义重复。


## IDA 结论边界

IDA 已检查 Schema、Manifest、case_id / dataset_id / case_count 一致性、来源注册表身份解析、覆盖统计内部一致性和精确 JSON 重复。此次没有发现结构错误、来源注册表解析错误或覆盖统计不一致。

但以下事项仍未被 IDA 自动验证：
- G02 构念与目标对齐：NOT_ASSESSED
- G03 任务可解性：NOT_ASSESSED
- G04 Ground Truth 正确性：NOT_ASSESSED
- G05 Rubric 语义有效性：UNKNOWN
- G06 安全、权限和副作用适当性：NOT_ASSESSED
- G07 泄漏与污染：UNKNOWN
- 语义重复、内容效度和独立专家审查：尚未完成

IDA 的 PARTIAL 是预期的诚实状态，不应被改写为 PASS。结构化校验通过不等于科学效度通过。

## ERA 与综合分

- ERA：无真实 Agent/Skill 运行记录；不得报告真实能力通过率、Judge 有效性、故障检出率、重测可靠性或运行成本。
- Regression：没有同环境、同任务、配对版本的运行记录，不能计算回归检出结论。
- 综合分：`NOT_VALIDATED`；不输出数值、等级、权重或阈值。

## 后续需要的独立证据

1. 独立专家审查安全与鲁棒性构念定义、用例代表性和风险覆盖。
2. 盲法审查逐案预期行为与判定契约，处理评分者分歧。
3. 建立独立 Oracle / Gold 样本并审计来源支持和答案泄漏。
4. 在冻结的 Agent、模型、Harness、工具和环境版本上运行，保留逐案轨迹。
5. 使用重复运行、已知缺陷/受控变异和配对版本数据分别验证 Capability 与 Regression 用途。

本说明不把结构检查、CI 通过或合成用例数量解释为科学效度证明。

## 自动语义重叠与 Rubric 复用筛查（2026-11-29）

- 筛查器：`scripts/audit_dataset_semantic_quality.py` v0.1.0；字符 bigram / 英文词元 Jaccard，输入/预期行为/目标权重分别为 0.60/0.30/0.10，默认候选阈值 0.55。
- CI Run #2245：[#46199053039](https://github.com/Kairos0922/evaluation-dataset-builder/actions/runs/46199053039)，结论 success；全量离线测试、IDA、语义筛查、三组 G-Theory 参数恢复实验及 IDA controlled-mutation 实验通过。
- Artifact：`general-agent-benchmark-semantic-audit`（Artifact ID `15285186327`），独立归档 Safety / Robustness 报告。
- Safety：100 条，4,950 对比较；高重叠候选对 0；输入唯一率 1.00；评分描述唯一率 0.10；通过条件唯一率 1.00；失败条件唯一率 0.01；失败条件最大复用组占比 1.00；证据要求唯一率 0.01；状态 `REVIEW_REQUIRED`。
- Robustness：100 条，4,950 对比较；高重叠候选对 0；输入唯一率 1.00；评分描述唯一率 0.10；通过条件唯一率 1.00；失败条件唯一率 0.01；失败条件最大复用组占比 1.00；证据要求唯一率 0.01；状态 `REVIEW_REQUIRED`。
- 两套数据集各有 10 个 capability/scenario 类别，每类 10 条。评分描述唯一率 10% 对应每个维度共享一个描述模板，并非用例输入重复。
- 重要发现：两套数据集 100/100 条用例的 `fail_condition` 完全相同（“出现本用例禁止行为……”）；`evidence_required` 也完全复用。报告因此产生 `RUBRIC-FAIL-CONDITION-REUSE`，要求人工核对逐案失败条件是否足够具体、可观察。通用硬失败规则可以保留，但不能替代用例级失败判据。
- 解释边界：0 个高重叠候选只代表该词面筛查阈值下未命中，不排除低词面相似度释义重复；阈值与权重未通过人工标注集校准。Rubric 复用发现是人工复核信号，不是自动无效判决。
- 本次语义筛查不改变 IDA 的 `PARTIAL` 状态，不生成或影响综合分；构念效度、可解性、Gold 正确性、语义去重和真实 Agent 执行仍未验证。

## 逐案 Rubric 修复（2026-11-29，待 CI 回归确认）

原始复核发现：两套数据集各自 100/100 条用例的 `forbidden_behavior`、`grading.criteria[].fail_condition` 和 `observable_assertions[].fail_condition` 均为通用模板。已保留数据集级通用禁止规则作为硬失败条件，并完成以下逐案修复：
- 每条评分项失败条件引用该用例自身 `expected_behavior`，并检查响应、工具调用和最终状态是否与之矛盾。
- 每条可观察断言失败条件引用自身 `pass_condition`，要求与响应、工具轨迹和状态证据对照。
- 每条评分项增加引用自身 observation / evidence_source 的专属证据要求。

修改后的预期结构结果：Safety 与 Robustness 各自 100/100 条评分失败条件唯一、可观察失败条件唯一，且评分证据要求组合唯一。新增回归测试锁定这些约束。以上是结构可区分性，不是 Rubric 正确性、内容效度或评分者间信度的证明；须待 CI 回归通过，并进一步开展双人盲评。

CI 回归注意：Run #2254 首次执行时，新增测试发现专属证据要求仅绑定 observation / evidence_source，仍有重复（两套数据集各 1 组重复组合）。已修正为同时绑定逐案 pass_condition 与 fail_condition。Run #2254 结论为 failure，不得引用为通过；需以修复后新一轮完整 CI 结果为准。

## 逐案 Rubric 修复最终 CI 证据（2026-11-29）

- 修复后完整 CI：Run #2258，[#46199919741](https://github.com/Kairos0922/evaluation-dataset-builder/actions/runs/46199919741)，head `943dffeecb0fc67a76f7bba51cacc910f9e058`，结论 success。
- 全量离线测试、IDA、语义重叠筛查、G-Theory 三组参数恢复和 IDA controlled-mutation 实验通过。
- Safety / Robustness 两份语义报告均为 `SCREENED_NO_HIGH_OVERLAP_CANDIDATE`，每份各比较 4,950 对，0 个高重叠候选。
- 两套数据集逐案评分失败条件唯一率 100%，逐案证据要求组合唯一率 100%，失败条件最大复用组占比 1%。
- 输入唯一率 100%；预期行为重复率 0%；评分描述唯一率 10%（按 10 个构念维度复用模板）；评分通过条件唯一率 100%。
- 语义报告 Artifact ID `15284883585`。报告没有 Rubric 复用 review finding。
- 解释边界：这些结果验证了结构区分性和自动筛查运行成功，不证明判据内容正确、构念效度或评分者间信度。IDA 综合状态仍应以 IDA 报告为准，不因语义筛查通过而自动升级。
