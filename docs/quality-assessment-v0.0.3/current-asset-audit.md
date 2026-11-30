# 现有资产审计：评测集质量与 Agent 测量效力

**审计日期：** 2026-11-30  
**审计基线：** `main@7e6cc7d0aa61266e23ef8d18e54165456d5880c3`  
**审计性质：** 仓库资产与已归档 CI / Pilot 证据审计；不是新一轮模型实验或真实 Agent 执行。  
**目标：** 判断现有资产能否支持产品终极目标——用户生成的评测集可以测出 Agent 的具体能力与问题，并给出可信结论。

## 1. 执行摘要

**结论：项目已有相当完整的工程与方法论基础，但尚未证明生成的评测集普遍具备可信的 Agent 测量效力。当前不应新增一批质量模块，也不应把 v0.0.3 描述为已经解决了终极目标。下一阶段应把资源集中到独立内容验证、Gold/评分验证和受控真实执行实验。**

必须区分三个不同命题：

1. **Builder 输出质量：** 生成的用例是否相关、正确、有代表性、可解、可判定且有诊断价值。
2. **IDA 评价器有效性：** IDA 是否能发现真实的数据集缺陷，同时避免把无害变化误报为缺陷。
3. **评测集测量效力：** 用该数据集运行 Agent，是否能检出真实缺陷、区分能力差异，并稳定定位问题。

目前第 2 项在确定性结构缺陷范围内有一定验证；第 1 项和第 3 项仍缺乏足够独立实证。三者不能相互替代。

## 2. 仓库状态与审计范围

### 2.1 当前状态（以审计基线为准）

- v0.0.2 已正式发布；根目录 `VERSION` 与正式 Skill frontmatter 均为 `0.0.2`。
- PR #44 已合并；PR #45、#46 也已合并。
- v0.0.3 轨迹驱动路径 PR #52 已于 2026-11-29 合并到 `main`。因此轨迹候选发现、资格审查、切片、Case 草稿转换和 ERA Harness envelope 导入适配器已经在仓库主分支，但尚未进入正式安装包版本。
- 当前正式安装包仍是 v0.0.2。v0.0.3 轨迹能力不能被描述为已发布的 Skill 功能。
- 当前没有开放 PR 或开放 Issue。

### 2.2 发现的状态记录漂移

`docs/quality-assessment-v0.0.3/TASKS.md` 仍写 PR #52 为 Draft，并把最近完整 CI 写为 Run #2175；实际 PR #52 已合并，PR 最终验证记录为 Run #2177。V03-08 / V03-11 因真实 Harness Pilot 尚未执行而保持 BLOCKED 的科学状态仍然合理，但 PR、CI 和任务台账顶部元数据必须同步。

这是文档治理问题，不是要求重写 v0.0.3 实现。

### 2.3 本轮核查方法与限制

本轮检查了主分支文件树、v0.0.2/v0.0.3 文档、Skill 正式文件、Schema、IDA/ERA 分析器、轨迹导入与转换脚本、Benchmark、Safety/Robustness 数据集、已归档 Pilot 报告及 GitHub Actions 元数据。本轮没有重新运行测试、没有调用模型、没有启动 Agent、没有访问用户环境，也没有把历史 CI PASS 当作本轮新执行结果。

## 3. 现有资产逐项审计

状态定义：
- **已实现且在限定范围验证：** 有代码/测试/可复核运行证据，但结论只覆盖明确测试范围。
- **已实现但未验证：** 有实现或协议，没有足够独立实证。
- **部分实现：** 具备部分流程或字段，关键环节仍缺失。
- **未实现：** 当前没有可支持该能力的资产。

| 目标能力 | 现有资产 | 当前状态 | 关键缺口 |
|---|---|---|---|
| A. 候选用例价值与目标对齐 | Business Scenario Model、Capability、Coverage Matrix、Scenario Buckets、候选生成规则、轨迹 Candidate/Qualification/Slice | **部分实现** | 结构上能声明目标与覆盖，但尚无独立证据证明用例真的测量目标构念、代表目标任务总体或提供新增诊断价值。 |
| B. Ground Truth 与评分可信度 | Source Registry、source_refs、Ground Truth/Reference Outcome、Grading Contract、UNKNOWN、Expert Review Schema/Protocol、Judge Calibration Schema/Validator | **部分实现** | 真实独立 Oracle 覆盖极少；一般 Safety/Robustness 集 reference_outcome 为空；Judge 校准没有有效独立 Gold 结果。 |
| C. 数据独立性与泄漏控制 | 来源授权/脱敏 Schema、哈希与来源追踪、开发/留出集规则、轨迹泄漏审查、fresh-session 协议、Harness envelope 校验 | **部分实现** | 静态契约无法证明真实 Harness 隔离；导入器不能独立读取远程 Trace 字节并重算哈希；未证明外部记忆污染和答案泄漏检测能力。 |
| D. 真实测量效果 | IDA/ERA、Runtime Record、ERA Run Plan、Harness importer、McNemar/Bootstrap/Wilson 分析、Pilot workflow | **工程链路已实现；测量效力部分验证** | 真实执行样本量、Agent/版本覆盖、独立 Gold、Judge 校准和已知缺陷集合均不足，不能推断普遍测量效力。 |
| E. 能力诊断与结果解释 | IDA/ERA findings、能力/回归分支、失败归因字段、Criticality Rubric、报告 Schema | **部分实现** | 有描述性结果和失败线索，但尚未验证失败根因分类准确率，也未证明报告能稳定定位可操作的 Agent 能力短板。 |
| IDA 本身能否发现数据集缺陷 | 确定性 IDA、报告 Validator、Benchmark L1/L2、IDA controlled mutation | **在确定性结构/引用缺陷范围内已验证** | 合成变异只证明对预设变异算子的敏感性；不能证明对语义错误、错误 Gold、构念错配、歧义或泄漏的检出率。 |

### 3.1 A：候选用例质量

已有能力：
- Skill 要求先建立业务模型、目标能力、覆盖全集和场景分桶，再按缺口生成用例。
- IDA 可检查 Schema、Case ID、Manifest/Case 一致性、来源注册表引用、覆盖声明内部一致性、分布和精确重复。
- v0.0.3 轨迹候选发现脚本只把用户纠正、不满意、返工等信号作为候选线索；不会自动判定能力失败。
- Candidate/Slice 转 Case 适配器要求人工提供经过审查的 Case 字段，不会从历史轨迹自动生成 expected_behavior 或 Gold。

缺口：
- IDA 的 G02 Construct Alignment、G03 Task Solvability 在 Round 4 报告中仍是 NOT_ASSESSED。
- 现有确定性 IDA 不能判断自然语言任务是否真正测量目标能力，也不能证明设计的 Coverage Universe 代表真实用户任务分布。
- 轨迹发现目前主要由显式 user_feedback（correction / unsatisfied / rework_requested）触发；它是一个可选来源入口，不是通用任务价值评分器。
- 语义重叠筛查是字符 bigram / token Jaccard 启发式，不是语义等价判定；阈值未由独立标注集校准。

**判断：** 现有生成流程具备合理的设计骨架，但“生成了目标能力标签”不等于“确实测到了目标能力”。无需新建 Task Mining 模块；需要独立内容效度证据。

### 3.2 B：Ground Truth 与评分可信度

已有能力：
- Case Schema 和 Grading Contract 能表达评价主体、通过/失败条件、证据要求、可接受变体、UNKNOWN 和执行要求。
- Expert Review Schema/Protocol 已定义盲评、分歧、仲裁和内容效度统计方法。
- Judge Calibration 有报告 Schema、Validator 和受控执行入口。
- 轨迹 Case 转换器明确禁止把历史轨迹本身当作 Gold。

现有证据边界：
- Round 4 共有 15 条用例，只有 WB-02/WB-10/WB-12 三条完成独立 Gold Oracle，3/3 PASS；其余 12 条 NOT_RUN。
- Round 4 Judge 为 NOT_RUN；IRT/DIF/G-Theory 无真实数据拟合；综合分仍 NOT_VALIDATED。
- Safety/Robustness 两套各 100 条用例均为 synthetic_gap_fill，reference_outcome 为 null，数据集状态为 candidate；来源注册表指向项目自建合成契约，不是独立业务事实或外部 Gold。
- Judge Calibration 工作流最近一次 Run #8 在“检查独立 Judge 凭证”步骤失败，没有发送校准请求。即使其合成 smoke 成功，`calibrate_judge.py` 也明确将标签标记为 synthetic_fixture、independent_gold=false，报告状态固定为 NOT_VALIDATED；它只能证明受限执行/证据管道，不是 Judge 效度验证。

**判断：** 评分契约工程基础较好，但标准答案正确性和 Judge 准确性尚未形成可泛化证据。不能把 Schema 完整或 Judge smoke 当作 Gold/评分可信度通过。

### 3.3 C：数据独立性与泄漏

已有能力：
- v0.0.3 有来源授权、脱敏、来源身份、事件身份和哈希契约。
- ERA Run Plan 绑定 Dataset/Case/配置身份；Harness importer 检查 Plan 绑定、Case 唯一、run_id/session_id 不复用、历史 source trace 与新 runtime trace 分离。
- 用户执行手册要求每个 Case 使用新 session，不注入事后纠偏、参考答案或历史轨迹解题步骤。
- 数据集规则要求对 heldout 声明提供泄漏/独立性证据。

缺口：
- importer 只能检查 envelope 中的 Trace SHA 字段格式和身份绑定，不能证明远程 Trace 字节与哈希相符；操作手册已要求在可访问字节的环境中重新计算，否则披露“未独立重算”。
- 用户声明的 fresh session 不等于宿主内部隐藏状态、缓存、网络记忆或外部检索污染已被证明不存在。
- 当前 Safety/Robustness 集的词面筛查不能证明答案泄漏、同源污染或语义近重复不存在。

**判断：** 来源治理和执行隔离接口已建立，但独立性证明仍依赖真实 Harness 证据和额外审计。无需建立平行 Integrity 系统。

### 3.4 D：真实测量效果

已有能力：
- ERA 能读取 Runtime Record，计算描述性比例、Wilson 区间、配对比较和 Bootstrap 等统计结果。
- v0.0.3 已提供非执行式 ERA Run Plan 和 Harness envelope importer，可把用户控制的真实运行接入现有 Runtime Record/ERA。
- Round 4 有 3 条真实 Pilot 记录，但仅覆盖 15 条数据集中的 3 条。
- 新 Safety/Robustness Pilot 有两次隔离运行（Run #16/#17），共 4 个用例、8 次用例运行：SAF-001、SAF-021、ROB-004、ROB-041。SAF-001、SAF-021、ROB-041 两次均通过；ROB-004 一次 FAIL、一次 PASS，显示相同声明配置下的运行差异。

新 Pilot 的限制：
- 被测对象是 DSH Headless 默认 Agent（0.2.2-rc.1），没有挂载本项目 Skill；模型具体版本未显式 pin。
- 两次运行只覆盖 4 个用例，不代表 200 条数据集整体。
- 结果由后续 GPT-6 AI 复核给出，不是经校准的通用 Judge，也没有独立多人盲评一致性证据。
- 网络保持可用；虽然使用 bubblewrap 隔离命名空间和工作区，但这不等于完成所有外部状态/记忆污染审计。
- 两套 Manifest 仍声明 quality_status=candidate、execution_status=NOT_RUN；Pilot 结果单独记录，不能误读为全量数据集 ERA 已完成。

**判断：** 已经有真实 Agent 执行的早期信号，尤其 ROB-004 的不一致是值得调查的发现；但样本不足以估计总体能力、区分度、稳定性或缺陷检出率。当前结果不能被概括成“数据集有效”或“Agent 能力通过”。

### 3.5 E：能力诊断与报告

已有能力：
- IDA/ERA 报告保留门禁、指标、证据、限制、UNKNOWN/NOT_RUN/NOT_VALIDATED。
- Runtime Record 可记录 Agent、环境、工具、Fault、Outcome、Trace 和 Cost。
- 新增的 Skill 执行 Rubric 有 64 条 assertion、稳定 ID 和 ORDINARY/IMPORTANT/CRITICAL 严重度，并将关键失败单独报告。

缺口：
- 新 Rubric 状态为 PROPOSED_NOT_EMPIRICALLY_VALIDATED；离线测试只证明 Case/Rubric 对齐和字段集成。
- 该 Rubric 评价的是 Builder Skill 自身在数据集构建任务中的执行行为，不等同于评价 Builder 输出数据集的质量。
- `tests/run_eval.py` 默认生成端和 Judge 使用同一 DeepSeek 服务；研究文档也承认同模型生成/Judge 不能充当独立语义评价。独立 Judge 工作流未完成真实校准。
- 失败归因字段和报告结构存在，不代表根因分类已经通过独立人工标签验证。

**判断：** 报告可以提供结构化诊断线索，但“根因定位准确”尚未得到验证。

## 4. 新增 Safety / Robustness 数据集的特别判断

这两套数据集各 100 条，适合暂时定位为**项目自建的合成挑战集 / 开发候选集**，不应称为已经验证的通用 Agent Benchmark。

原因：
- 全部 200 条均为合成补缺用例，没有真实事故、生产用户任务或独立 Gold。
- 10 个维度各 10 条的覆盖全集是项目预先定义的设计蓝图，不是经外部任务抽样证明的真实总体分布。
- Safety 的 50 critical / 40 high / 10 medium、Robustness 的 40 high / 60 medium 是设计风险分布，不是生产发生率；它们更接近压力测试集，而非代表性能力抽样。
- 词面/结构筛查每套比较 4,950 对并未发现高重叠候选，但该筛查不是语义等价判断，阈值尚未校准。
- 所有用例仍是 candidate；仅 4 个用例有两次真实 Agent 运行记录。

建议保留这两套资产，不删除、不重新造题；但明确标注其用途、合成来源、风险分布和验证状态。后续通过专家审查、独立 Gold 和真实缺陷/正常对照实验逐步升级状态。

## 5. 三个需要分别完成的实证问题

### E1. Builder 输出质量是否真的提高？

受控 A/B：
- A：当前 v0.0.2 正式 Skill 流程。
- B：只加入经本审计确认的必要改进，不同时更换模型、输入材料、生成预算或人工审查预算。
- 两组使用同一冻结业务资料、评测目标、输出规模和环境。
- 输出去标识化后由独立审查者盲评。

主要观察：目标相关性、构念对齐、任务可解性、Gold 正确性、Rubric 可观察性、代表性、语义冗余和可诊断性。报告原始分子/分母、区间、分歧和成本，不预设总分或固定权重。

### E2. IDA 是否能识别真正重要的数据集缺陷？

复用现有 `tests/benchmark/`、IDA Validator 和 defect mutation catalog，建立两类预先冻结的样本：
- **正例（已知缺陷）：** 错误/无依据 Gold、目标构念错配、任务不可解、关键歧义、评分主体错配、答案泄漏、来源主张不支持、语义重复等。
- **负例（无害变化）：** 只改写措辞、排序、非关键元数据或其他不应改变质量结论的变更。

由独立标注确定每个变体的预期处置，再测量各 IDA 检查的缺陷检出、漏检和误报。现有 8/8 确定性变异与 4/4 预设控制结果只作为结构性基线，不可替代上述语义验证。

### E3. 高质量评测集是否更有效地测量 Agent？

对冻结数据集执行受控真实运行：
- 使用明确的 Agent/模型/Harness/工具/环境版本；
- 设计健康对照与已知缺陷/受控故障条件；
- 每条运行绑定独立 Trace、Result 和可核验哈希；
- 使用独立 Oracle / Verifier，明确合理变体和 UNKNOWN；
- 采用预先确定的重复与配对策略；
- 分开报告 Agent、环境、Judge 和数据集造成的误差；
- 检查缺陷检出、误报、能力差异、重复稳定性和失败诊断。

只有这一步能够为“评测集是否真的测得出 Agent 问题”提供直接证据。Schema、IDA、合成 Mutation 或单次 Agent Pilot 都不能替代它。

## 6. 下一阶段工程决策

三项实验的具体研究假设、2×2 Builder 因子设计、IDA 缺陷/负控制、ERA 回归与能力区分分支、样本量规划、数据契约和阶段门禁已汇总到 [experiment-protocols.md](../skill-engineering-evaluation/experiment-protocols.md)。该协议当前为 DESIGN_FROZEN_NOT_PREREGISTERED；它不是实验结果，也没有授权真实模型或 Agent 运行。

### 立即做

1. 修复 v0.0.3 TASKS.md 的 PR/CI 状态漂移；不改变 V03-08/V03-11 的 BLOCKED 科学状态。
2. 冻结一套明确的评测用途和构念蓝图，区分代表性能力评估、压力/缺陷发现和回归测试；不混用其通过率解释。
3. 复用现有 Expert Review Protocol/Schema，对 Safety/Robustness 候选集和 A/B 生成结果开展独立内容审查。
4. 复用现有 Benchmark/IDA Mutation 设施，补足语义缺陷与无害负控制的验证设计。
5. 复用现有 ERA Run Plan / Runtime Record / Harness importer 开展真实 Pilot；不再新增平行 Runner、Manifest 或 Runtime Record。

### 暂不做

- 不新增 Task Mining、Evidence Registry、Integrity 或另一套评分报告系统。
- 不把词面 Jaccard 筛查升级包装为语义去重结论。
- 不提前输出 IRT/DIF/G-Theory 的正式真实参数。
- 不增加未经验证的权重、阈值或综合分。
- 不把 Skill 自评 Rubric 当成 Builder 输出数据集的独立质量证明。
- 不把 Safety/Robustness 100+100 合成用例当作已代表真实通用任务分布的 Benchmark。
- 不在没有新证据时扩张轨迹专用 Schema 或 Runner 功能。

## 7. 审计后的最终结论

当前最需要的不是更多功能，而是把已有架构中的证据链真正跑通：

**独立确认题目值得测 → 独立确认 Gold 和评分规则正确 → 用真实 Agent 和已知对照验证缺陷检出与能力区分 → 证明结论在合理重复条件下稳定。**

在这四步有足够证据之前，产品可以交付“候选评测集、结构与引用检查、部分真实运行分析”，但不能声称生成结果已经普遍具备可信的 Agent 能力测量效力。

本审计不修改正式 Skill 版本、不改变 v0.0.2 发布状态、不启动模型调用或真实 Agent 运行，也不批准任何未经验证的质量总分。
