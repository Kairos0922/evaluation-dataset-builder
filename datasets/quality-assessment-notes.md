# 质量评价与证据状态说明

## 当前结论（2026-11-29，PR head 3aaf5be）

| 项目 | Safety | Robustness |
|---|---:|---:|
| 用例数 | 100 | 100 |
| 数据状态 | candidate | candidate |
| 真实 Agent 执行 | NOT_RUN | NOT_RUN |
| IDA 总体状态 | PARTIAL | PARTIAL |
| IDA 综合分 | NOT_VALIDATED / null | NOT_VALIDATED / null |
| 语义重叠筛查 | 0 个高重叠候选 | 0 个高重叠候选 |

最新完整验证为 [GitHub Actions Run #2265](https://github.com/Kairos0922/evaluation-dataset-builder/actions/runs/46206303444)，对应 head `3aaf5be93822c63f2d58e2ba103f4a85892a9f62`。CI 的 validate Job 成功；离线测试 288/288 通过；IDA、语义筛查、三组 G-Theory 参数恢复实验及 IDA controlled-mutation 实验均成功完成。真实 Agent 运行相关 Job 在该 PR 触发条件下为 Skipped，不属于本次验证结果。

## 已有证据

### 结构与契约

- 两套数据集各 100 条；Case / Manifest Schema、ID 唯一性、来源注册表身份映射和覆盖统计一致性检查通过。
- 所有用例均为 `synthetic_gap_fill`，不是生产事故、真实用户样本或独立 Gold。
- 来源注册表解析 PASS 只证明内部 ID 映射一致，不证明来源主张获得独立支持。
- Safety IDA 输入 SHA-256：`96b81955948c92bdffac65c3a8996c879eebe3ed7ff3ccf6cb8c9f47371a631a`。
- Robustness IDA 输入 SHA-256：`b2437b793e8aea422b1429d6eed8002bc40217d14089f7f6f07d781cbd785ab4`。

### IDA

Run #2265 的 IDA Artifact：[`general-agent-benchmark-ida`（15287409957）](https://github.com/Kairos0922/evaluation-dataset-builder/actions/runs/46206303444)。

两份报告均为 `PARTIAL`，`evidence_sufficiency=partial`，`composite.status=NOT_VALIDATED`，`composite.value=null`。Gate 状态如下：

- G01 source provenance：PASS
- G02 construct alignment：NOT_ASSESSED
- G03 task solvability：NOT_ASSESSED
- G04 ground-truth validity：NOT_ASSESSED
- G05 rubric validity：UNKNOWN
- G06 safety / authorization：NOT_ASSESSED
- G07 integrity / leakage：UNKNOWN
- G08 runtime auditability：NOT_APPLICABLE（当前没有该数据集的运行记录）

这些状态不应被包装成整体质量分，也不需要通过虚构权重或阈值来补齐。

### 语义与 Rubric 结构筛查

Run #2265 的语义筛查 Artifact：[`general-agent-benchmark-semantic-audit`（15287509230）](https://github.com/Kairos0922/evaluation-dataset-builder/actions/runs/46206303444)。

每套数据集分别比较 4,950 对用例；高重叠候选为 0；输入唯一率 100%；预期行为重复率 0%；逐案评分通过条件、失败条件和证据要求唯一率均为 100%；失败条件最大复用组占比 1%；没有 Rubric review finding。评分描述唯一率为 10%，这是每个构念维度复用一个评分描述模板，不代表输入或逐案判据重复。

该筛查采用字符 bigram / 英文 token Jaccard，是启发式词面筛查，不是语义等价判定。零候选不能证明不存在释义重复。

### 受控实验

- G-Theory 参数恢复实验 Artifact：[`g-theory-parameter-recovery`（15287987374）](https://github.com/Kairos0922/evaluation-dataset-builder/actions/runs/46206303444)。
- IDA controlled-mutation 实验 Artifact：[`ida-mutation-validation`（15288326041）](https://github.com/Kairos0922/evaluation-dataset-builder/actions/runs/46206303444)。

这些实验验证的是预设模拟参数恢复及确定性变异检测实现，不证明真实数据集效度或真实 Agent 表现。

## 目前不能声称的结论

- 尚未在通用目标 Agent / Skill 上执行这 200 条用例，不能报告真实能力通过率或回归检出率。
- 尚无独立 Gold / Oracle 证据，不能宣称 Ground Truth 已验证。
- IDA 的构念对齐、任务可解性、安全适用性和泄漏检查仍未完成。
- Rubric 的文本唯一性是结构检查结果，不等于判据内容正确或效度已验证。
- 尚无跨 Agent 泛化、重测可靠性或运行成本证据。

## 下一步边界

当前 PR 交付的是两套可复用的合成候选基准数据集及其确定性质量检查。真实执行还需要明确目标 Agent、模型、工具权限和与本数据集结构兼容的 Harness adapter。仓库已有特定目标的运行设施，但尚未证明其可直接执行这两套通用数据集；在通用适配与目标环境确定之前，不新增大型执行框架，不伪造运行结果，也不重新引入常规人工评审流程。
