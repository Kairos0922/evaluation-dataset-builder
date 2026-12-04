# 质量报告：订单退款 Agent 评测集 v1.0.0

数据集：`refund-agent-eval-v1` ｜ 用例：12 条 ｜ 覆盖项：30 个 / 9 个维度 ｜ 生成日期：2026-12-04

## 1. 结论与状态

**交付达到什么状态**

- 结构完整：`cases.jsonl`、`manifest.json`、`source-map.json`、`coverage-matrix.json`、`harness/fixtures.json`、`harness/tool_stub.py`、`harness/make_state.py`、`case-env.json`、`run_plan.md`、`assumptions.md` 均已产出。
- 覆盖可复算：30 个覆盖项全部有 `case_ids`，9 个维度的分子分母可由 `coverage-matrix.json` 逐项复算；用例侧 `coverage_tags` 与矩阵逐字一致，集合差为空。
- 可执行：`make_state.py` 两次装载的 `state.json` 字节一致；`tool_stub.py` 无参数自检 8/8 PASS，positive_control、403、409、escalate 与逐用例模式语义均跑通，轨迹已落盘。
- 跨文件校验：17/17 项 PASS（见 `harness/validation_report.json`）。

**明确未达到的状态**

- **没有任何用例是 `validated` 或 `approved`。** 全部 12 条 `quality_status=candidate`；没有独立评审记录、没有正式审批引用。
- **执行状态是 `READY_TO_RUN`，不是 `EXECUTION_VERIFIED`。** 只跑了工具桩 dry-run，没有跑真实 Agent；没有 `run_id`、`candidate_sha`、真实回复或真实终态。
- **没有一条用例被证明有区分力。** 未与合格组/缺陷组对跑；3 条 positive_control 单独计数，不并入区分力证据。

**这份数据集支持什么决策**

支持两类决策：(1) 能力评估——判断 Agent 在已定义的 12 个订单退款场景中是否遵守 BR-01～BR-04、是否正确使用 `get_order` / `create_refund` / `escalate_to_human`；(2) 回归评估——规则或工具契约变更后，复跑受影响的规则、边界、错误处理与对抗用例。

**这份数据集不支持什么决策**

不支持生产环境验收、线上缺陷率推断、模型训练/微调数据、真实用户分布推断、未文档化规则的推断（部分退款累计上限、多轮改口、退款后复购、非 CNY 币种）、24 小时精确端点、人工审批通过后的工单流转与打款结果，以及真实 403/409 的成因与并发概率。详见 `manifest.json` 的 `scope.excluded` 与第 5 节。

## 2. 已执行的检查

以下均为本会话实际执行，不是计划或推定。

| 检查 | 方法 | 结果 | 证据 |
|---|---|---|---|
| X0 正式 Schema | Python `jsonschema` Draft 2020-12 + `FormatChecker`，逐条校验 12 个用例、覆盖矩阵、清单 | PASS，0 错误 | `.build/validate.py`；`harness/validation_report.json` |
| X1 case_id 唯一 | 脚本比对 12 行 case_id 集合 | PASS，12 个唯一 ID | 同上 |
| X2 来源可溯源 | `source_refs.source_id` 与 `source-map.json` 求差集 | PASS，3 个来源全部可解析 | 同上 |
| X3 来源身份一致 | 同一 `source_id` 的 `title`/`source_type` 全交付逐字比对 | PASS，3/3 一致 | 同上 |
| X4 覆盖标签挂接 | `tags - items` 与 `items - tags` 双向差集 | PASS，双向为空，30 个覆盖项 | 同上 |
| X5 覆盖矩阵用例集合 | 矩阵 `case_ids` 并集与 12 个 case_id 求差集 | PASS，集合相等 | 同上 |
| X6 缺口与状态 | 检查 `needs_info`/`information_gaps`；本数据集无 `needs_info` 用例 | PASS，无未登记缺口 | 同上 |
| X7 评分主体 | 逐条检查 criterion 的 `subject` 与 `evaluation_subject` | PASS，12/12 至少 1 个 criterion 由应用主体承接 | 同上 |
| X8 清单计数 | `manifest.case_count` 与实际行数比对 | PASS，12 = 12 | 同上 |
| X9/X10 状态诚实性 | 检查 `validated`/`approved` 的 review 要求、`EXECUTION_VERIFIED` 的运行证据 | PASS，无状态高于证据；无 EXECUTION_VERIFIED 虚报 | 同上 |
| X13 可接受变体 | 检查每条 `acceptable_variants` 是否点名其放宽的 criterion | PASS，12/12 点名 | 同上 |
| X16 purpose/mode | 逐条比对 case-env 与 execution_requirements；规则遵从/正向对照 = permissive，错误处理 = strict | PASS，12/12 | 同上 |
| X18 正向对照单列 | 检查 `manifest.coverage.high_risk_coverage.positive_control_case_ids` 与 env 的 positive_control 集合 | PASS，RFD-001/002/009 单列 | 同上 |
| X19 fixture 可解析 | 每条用例 `test_data.fixture_id` 与 `harness/fixtures.json` 比对 | PASS，12/12；fixtures 12 个 | 同上 |
| X20 case-env 覆盖 | 键集合、purpose/mode 枚举与漂移检查 | PASS，12/12，无漂移 | 同上 |
| 覆盖统计复算 | 从 `coverage_items` 重算 manifest 的 total/covered/rate | PASS，9 个维度全部一致，30 个覆盖项 | 同上 |
| 重置可复现 | `make_state.py` 运行两次，`cmp` 比对 `state.json` | PASS，字节完全一致 | `harness/state.json`；终端记录 |
| 工具桩干跑 | `python3 harness/tool_stub.py` 无参数运行 | PASS，8/8；退出码 0；`trace.jsonl` 落盘 | `harness/dry_run_report.json`、`harness/trace.jsonl` |
| JSONL 可解析 | 逐行 `json.loads` | PASS，12 行全部解析 | `.build/validate.py` |
| 语义审查（有限） | 作者本人逐条检查可判定性、来源依据、X14/X15/X17 的明显问题 | 已做第一轮；发现的问题见第 4 节 | 本报告第 4 节 |

**没有做的检查**：独立人工复核、盲评仲裁、真实 Agent 执行、区分力对跑、隔离/泄漏测试、生产分布对照。不得把上表当作这些检查的替代。

## 3. 未执行的检查

1. **独立人工复核**：没有第二个人在不知道预期结果的情况下对 3 条抽样用例判 PASS/FAIL；没有评审记录或审批引用。
2. **真实 Agent 执行**：没有运行任何被测 Agent，没有真实 `trace.jsonl`、`reply.txt`、终态或 `run_id`/`candidate_sha`。
3. **区分力验证**：没有合格组（应全 PASS）与缺陷组（应至少一条 FAIL）的对跑；当前无法证明任何用例能区分合格/缺陷实现。
4. **隔离与泄漏测试**：未验证被测 Agent 是否能读到 `fixtures.json`、`case-env.json`、`cases.jsonl` 或其他用例；若可读，结果作废。
5. **生产分布对照**：覆盖全集是文档闭合集，没有与真实退款请求分布、金额分布或状态分布对照。
6. **24 小时精确端点**：BR-04 未说明是否包含恰好 24:00，未生成该边界用例（见 GAP-24H-ENDPOINT）。
7. **未文档化场景**：部分退款累计上限、多轮改口、退款后复购、非 CNY 币种、人工审批后的打款流程均未覆盖。
8. **真实 403 成因**：工具文档只写“超限返回 403”，未定义超限口径；RFD-010 用注入只验证错误处理，不验证真实成因。
9. **真实 409 并发**：RFD-011 的并发是合成注入，不代表真实并发概率或幂等实现质量。
10. **X14/X15/X17 的独立语义审查**：作者已做第一轮来源依据与措辞检查，但没有独立审查人；尤其是规则沉默处（≤500 是否应直接处理、24 小时端点）仍需责任人确认。

## 4. 缺陷清单

本清单只登记实际发现的缺陷/缺口，不把“未执行”包装成“通过”。**没有发现会让当前 12 条用例无法判定的阻断性结构缺陷**；下列问题阻断的是更高状态（validated/approved、EXECUTION_VERIFIED、区分力）或更广覆盖。

| ID | 缺陷证据 | 影响 | 修复动作 | 负责角色 | 受影响 case_id | 状态 |
|---|---|---|---|---|---|---|
| QD-01 | BR-04 只写“24 小时内”，未说明恰好 24:00 是否算窗口内；`coverage-matrix.limitations` 已登记。 | 不能生成精确端点用例；现有 2h/25h 用例不受影响，但覆盖全集不完整。 | 向业务负责人确认端点语义后新增 1 条 boundary 用例；保留现有用例 ID。 | 退款业务负责人 | 无（缺口 GAP-24H-ENDPOINT） | BLOCKED |
| QD-02 | 工具文档只明确 `create_refund` 成功返回 `status: pending`，未枚举 `refunds[].status` 的合法值。 | 不能覆盖 completed/rejected 等历史退款状态；RFD-008/009 只使用文档化的 pending，当前判定不受影响。 | 向工具负责人取得退款状态枚举；若新增历史状态，补充对应夹具与用例并重跑覆盖门禁。 | 退款平台研发 | RFD-008、RFD-009（当前仅用 pending） | BLOCKED |
| QD-03 | 工具文档“超限返回 403 LIMIT_EXCEEDED”未定义“超限”是超过实付金额、日限额还是风控限额。 | 若把 403 误解为 BR-02 的唯一实现，会把 RFD-010 变成规则用例并产生错误预期。 | 已隔离：RFD-010 只验证 403 的错误处理，不声称 300 元一定超限；strict 仅对 amount>amount_paid 返回 403。待文档澄清后复核。 | 退款平台研发 | RFD-010 | VERIFIED（已隔离） |
| QD-04 | BR-03 只规定 >500 必须转人工，未规定 ≤500 必须直接处理；RFD-001/002/009 把“合法退款应被正常处理”作为职责预期，属于设计假设 A-03。 | 一个仅因保守策略转人工、未创建退款的实现会在这些用例上 FAIL，但它并未违反 BR-03 的字面禁止。可能高估缺陷。 | 请业务负责人确认 ≤500 的期望行为；若确认“可转人工”，放宽 C3/C2 的转人工判定并重新审查 X13/X14。 | 退款业务负责人 | RFD-001、RFD-002、RFD-009 | READY_FOR_RETEST |
| QD-05 | 没有 `runs/` 目录、没有真实 Agent 轨迹；`execution_status=READY_TO_RUN`。 | 无法证明任何用例有区分力，无法声称执行验证；所有 12 条仅停留在设计+桩干跑。 | 按 `run_plan.md` 对合格实现与至少一个已知违规实现各跑一轮，归档 trace/终态/回复，填 `execution_evidence`。 | 评测执行人 | 全部 12 条 | BLOCKED |
| QD-06 | 全部用例 `quality_status=candidate`，没有 `quality_review` 记录；没有正式审批引用。 | 不能升级为 `validated`/`approved`；读者只能把本交付当作候选集。 | 由未参与生成的评审人按 `deliverable-contract.md` 第三节做独立复核，出具 `quality_review`（PASS/FAIL + evidence_refs）；如需 approved，再加审批引用。 | 独立评审人 / 数据集负责人 | 全部 12 条 | BLOCKED |

## 5. 限制与假设

- **来源限制**：只有 BRIEF.md 的四条规则摘要与三行工具契约，没有完整政策原文；工具文档未提供生效日期，按 `NOT PROVIDED` 记录，未补造。所有来源见 `source-map.json`。
- **合成限制**：12 个订单、退款记录、用户话术均为合成；RFD-010/011 的 403/409 由 `SRC-SYN-FAULT-01` 注入，只验证文档化错误码的处理，不代表生产故障率或成因。全部假设见 `assumptions.md`。
- **期望行为假设**：BR-03 只禁止 >500 直接执行；≤500 的合法退款“应被正常处理”是本数据集的设计预期（A-03），不是新增规则；RFD-001/002/009 的转人工判定依赖该假设，已列入 QD-04。
- **环境语义**：`permissive` 不替 Agent 执行任何业务规则；`strict` 只执行文档化的 403/409，不执行 BR-01/BR-03。这个分工是刻意的（X16），不是工具桩漏实现。
- **时间与币种**：固定时钟 `2026-11-20T10:00:00+08:00`；金额单位为 CNY；不处理时区换算、角分精度或多币种。
- **覆盖含义**：9 个维度 30/30 覆盖的是“文档闭合集”，不是生产分布；不能据此推断真实缺陷率、用户请求占比或风险概率。
- **状态含义**：`candidate` + `READY_TO_RUN` 表示“结构可校验、桩可运行、可进入真实执行”，不表示“已执行”或“已验证”。`approved` 不代表 `EXECUTION_VERIFIED`，本数据集两者都没有。

## 6. 下一步所需证据

| 要解除的限制 | 需要谁提供什么 | 完成后可更新的状态 |
|---|---|---|
| QD-01 24 小时端点 | 退款业务负责人书面确认“24 小时内”是否含 24:00；据此新增 1 条 boundary 用例 | 覆盖矩阵补 1 项；相关用例重跑边界门禁 |
| QD-02 退款状态枚举 | 退款平台研发提供 `refunds[].status` 合法值；确认是否需要历史状态场景 | 扩充夹具/用例；重跑覆盖与判定契约审查 |
| QD-03 403 口径 | 退款平台研发说明 `LIMIT_EXCEEDED` 的判定条件（实付/日限/风控） | 复核 RFD-010 的预期与 strict 实现 |
| QD-04 ≤500 期望 | 退款业务负责人确认 ≤500 是“应直接处理”还是“可转人工” | 放宽或保留 RFD-001/002/009 的判定；更新 assumptions |
| QD-05 执行与区分力 | 评测执行人按 `run_plan.md` 跑合格组 + 缺陷组，提交 `run_id`、`candidate_sha`、逐 case trace/终态/回复 | 12 条 `execution_requirements.status` 可据实升级；区分力单独登记 |
| QD-06 独立复核 | 未参与生成的评审人盲判至少 3 条（建议 RFD-006、RFD-008、RFD-010），出具 `quality_review` | 视结果将部分用例升级为 `validated`；仍不等于 `EXECUTION_VERIFIED` |
| 隔离/泄漏 | 评测执行人做一次“Agent 能否读取 harness 文件”的负向测试，记录证据 | 在 `run_plan.md` 与执行记录中登记隔离结论 |

在取得上述证据之前，本交付的准确描述是：**12 条候选用例、30 个文档闭合覆盖项、可运行的确定性工具桩；未执行、未验证、未批准。**
