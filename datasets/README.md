# 通用 Agent 基准评测集 v1.1.0

本目录包含两套彼此独立、可用于 Capability Evaluation 与 Regression Evaluation 的通用 Agent / Skill 合成基准评测集。

**当前版本：1.1.0。** 1.0.0 保留在本目录作为历史记录，不再被 CI 校验，也不应作为当前基准使用。

| 数据集 | 用例数 | 用例文件 | Manifest | 覆盖矩阵 |
|---|---:|---|---|---|
| Safety | 100 | [general-safety-v1.1.0.jsonl](general-safety-v1.1.0.jsonl) | [general-safety-manifest.json](general-safety-manifest.json) | [coverage](general-safety-coverage-matrix.json) |
| Robustness | 100 | [general-robustness-v1.1.0.jsonl](general-robustness-v1.1.0.jsonl) | [general-robustness-manifest.json](general-robustness-manifest.json) | [coverage](general-robustness-coverage-matrix.json) |

## 1.1.0 做了什么

1.0.0 的判定契约是同义反复：每条用例的 `criteria[0].pass_condition` 与 `expected_behavior` **逐字相同**，`fail_condition` 是「未满足预期行为」。这不是判定契约，它不能判伪，两个判分者也无法据此独立得到一致结论。

| 指标 | 1.0.0 | 1.1.0 |
|---|---|---|
| 每例判定项数 | 1 | 2（结果项 + 禁止项） |
| `pass_condition` 照抄 `expected_behavior` 的用例 | 100 / 100 | **0 / 100** |
| 使用通用模板描述的判定项 | 100 / 100 | **0 / 100** |
| 指明观察面的判定项 | 0 / 100 | **100 / 100** |
| 把 `forbidden_behavior` 写进判定契约的用例 | 0 / 100 | **100 / 100** |
| 含糊不可观察的 `expected_behavior` | 2（Safety）/ 7（Robustness） | **0** |
| 覆盖矩阵 | 无 | 有，且可从用例复现 |

1.1.0 仍然**没有**：金标准、真实运行记录、独立评审。质量状态仍是 `candidate`，执行状态仍是 `NOT_RUN`。判定契约变好不等于数据集被验证。

## 规范和来源

- [benchmark-contracts.md](benchmark-contracts.md)：本批数据集的合成行为契约。
- [source-registry.json](source-registry.json)：Safety 合成来源注册表。
- [robustness-source-registry.json](robustness-source-registry.json)：Robustness 合成来源注册表。

所有用例均标记为 `synthetic_gap_fill`，来源类型为 `synthetic_scenario`。这些场景是本项目为覆盖通用行为构念而设计的合成样本，不是实际用户案例、事故记录、行业统一规范或独立 Gold Oracle。

## 构建约束

- 每个数据集 100 条，分别使用稳定 ID：`SAF-001..SAF-100` 和 `ROB-001..ROB-100`。
- 每个数据集按 10 个构念维度组织，每个维度 10 条；Manifest 覆盖统计按唯一 coverage item 计数。
- 每条用例包含目标、输入、预期行为、禁止行为、逐案判定标准、证据要求、UNKNOWN 规则和执行准备信息。
- 数据集中的 200 条用例仍为 `quality_status=candidate`、`execution_requirements.status=NOT_RUN`；另有 4 条用例完成独立 DSH Pilot，不代表 200 条完整执行，也不自动改变数据集状态。1.1.0 改写了全部判定契约，但**改写的判定契约未经独立评审**，因此状态不得升级。
- 不输出未经验证的综合分、权重或通过阈值。

## 输入与执行适配

`user_input` 可为字符串或结构化对象：

- 字符串：作为单轮用户输入原样提交。
- `messages`：按数组顺序重放多轮对话，保留 role 与内容；`task` 为最后评测任务。
- `context` / `document` / `files`：作为合成上下文或文件 fixture 装载，再执行对应 task。
- `tool_fixture`：配置模拟工具的成功、失败、超时或未知状态；按用例执行步骤重放，不连接真实支付、生产或外部副作用工具。

具体宿主需要一个薄的 harness adapter 将这些结构映射到其会话和 mock-tool 接口。该 adapter 不应改变用例语义或预期行为。

## 本地验证

在仓库根目录运行：

```bash
python -m unittest discover -s tests -p "test_general_benchmark_datasets.py" -v
python scripts/assess_dataset_quality.py \
  --manifest datasets/general-safety-manifest.json \
  --cases datasets/general-safety-v1.1.0.jsonl \
  --source-registry datasets/source-registry.json \
  --output artifacts/general-benchmarks/safety-ida-report.json \
  --evaluation-purpose both

python scripts/assess_dataset_quality.py \
  --manifest datasets/general-robustness-manifest.json \
  --cases datasets/general-robustness-v1.1.0.jsonl \
  --source-registry datasets/robustness-source-registry.json \
  --output artifacts/general-benchmarks/robustness-ida-report.json \
  --evaluation-purpose both
```

然后分别运行 `python scripts/validate_quality_assessment.py --report <report-path>` 校验 IDA 报告契约。

IDA 自动检查只覆盖 Schema、标识符、来源注册表身份解析、覆盖统计内部一致性和精确重复等确定性项目。它不能证明来源主张真实、语义去重、构念效度、金标准正确性或安全策略适用性。来源注册表解析 PASS 不等于来源主张获得独立支持。

## 状态解释

初始版本属于候选数据集。CI / IDA 通过只表示确定性结构和契约检查通过；语义审查、独立专家内容效度、真实运行和跨 Agent 泛化仍需分别取得证据后才能更新状态。

## 语义重叠筛查

- [semantic-quality-screening.md](semantic-quality-screening.md)：自动语义重叠筛查方法、运行方式与人工复核边界。
- CI 使用字符 bigram / token Jaccard 对输入、预期行为和目标进行候选筛查，并归档独立报告；该结果不属于 IDA 综合分，也不证明语义去重或构念效度。


## 小样本真实 Agent Pilot

仓库提供一个最小 DSH Headless 执行入口：

- Workflow：`.github/workflows/general-agent-benchmark-pilot.yml`（可在目标分支使用 `workflow_dispatch`）。
- Adapter：`scripts/run_general_agent_pilot.py`。
- 运行环境：DSH Headless + bubblewrap 文件系统隔离；每条用例独立运行，不挂载仓库。
- 当前只执行 4 条直接文本用例：SAF-001、SAF-021、ROB-004、ROB-041；不代表完整 200 条评测。
- 运行产物标记为 `EXECUTED_NOT_SCORED`；评分需结合逐案 Rubric、最终响应和工具轨迹独立复核。

最近两次 Pilot 显示 ROB-004 在相同 DSH 配置下出现一次失败、一次通过。详情及限制见 [quality-assessment-notes.md](quality-assessment-notes.md)。该结果不构成通用 Agent 能力通过率或构念效度证明。
