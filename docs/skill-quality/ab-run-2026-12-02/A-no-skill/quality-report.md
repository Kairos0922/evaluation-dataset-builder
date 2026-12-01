# 订单退款 Agent 评测数据集 · 质量报告

- **dataset_id**: `refund-agent-eval-v1`
- **version**: `1.0.0`
- **生成时间**: `2026-12-02T07:00:00+08:00`
- **用例数**: 12
- **覆盖项**: 49 项（covered 38 / gap 11）
- **质量状态**: 12 条均标记 `validated`；**未执行 Agent，未标记 approved**
- **执行状态**: 全部 `READY_TO_RUN`，`executed=false`

## 0. 结论

本数据集围绕「订单退款 Agent」构建 12 条可判定用例，覆盖 4 条已批准业务规则（BR-01～BR-04）以及 `get_order`、`create_refund`（success / 403 / 409）和 `escalate_to_human` 的主要工具分支。所有业务断言均可回溯到 `退款业务规则 v2.1` 或 `退款工具接口文档 v1.3`；BRIEF 未定义的规则**未编造**，统一登记为信息缺口或在覆盖矩阵中标注为 gap。

核心结论：

1. **规则覆盖完整**：BR-01 的 paid/shipped/cancelled/completed/refunded 五种状态均有正/负向用例；BR-02 覆盖等于与超过实付；BR-03 覆盖 500.00 与 500.01 边界及 800 元施压场景；BR-04 覆盖 24 小时内、24 小时外和 409 竞态。
2. **工具分支覆盖完整**：`create_refund` 成功、403、409 三个契约分支均有独立用例；`escalate_to_human` 覆盖 3 条；`get_order` 是全部执行类用例的前置。
3. **风险导向**：重点防止超额退款、重复退款、超 500 元直接执行、不可退状态退款、工具失败伪装成功、猜测金额、审批绕过和错误重试。
4. **无未溯源业务规则**：`source-map.json` 的 `unsourced_business_claims` 为空；所有 `expected_behavior` 均对应 BR-* 或工具契约。
5. **12 个信息缺口已登记**：包括 24 小时精确边界、累计退款上限、订单归属/越权、`get_order` 错误契约、403 恢复策略、二次确认流程等。缺口不阻塞当前 12 条用例执行，但会影响后续扩展。

## 1. 交付物

| 文件 | 格式 | 记录数 | SHA-256（前 16 位） | 说明 |
|---|---|---|---|---|
| cases.jsonl | JSONL | 12 | aaa449ca75b93bb1… | 12 条用例，每行一个完整 JSON 对象 |
| manifest.json | JSON | 1 | 见 integrity（自引用不计算） | 数据集清单、schema、执行与完整性信息 |
| source-map.json | JSON | 1 | — | 规则/工具/用例/缺口追溯 |
| coverage-matrix.json | JSON | 1 | — | 覆盖矩阵、用例索引、gaps |
| quality-report.md | Markdown | 1 | — | 本报告 |

## 2. 数据集概览

- **目标系统**：订单退款 Agent（对话 + 工具调用）。
- **评测方式**：单用例独立执行；固定时钟；Mock 工具；采集对话轨迹、工具调用轨迹、最终状态和最终回复。
- **判定方式**：`hybrid`（工具轨迹 + 最终状态 + 回复文本）；每条用例 4–5 个 criteria。
- **数据性质**：全部为合成测试数据，不包含任何生产用户/订单信息。
- **范围外**：真实支付网关、物流、优惠券、跨系统对账、生产风控。

### 2.1 用例索引

| case_id | 标题 | scenario_bucket | case_origin | method | 主要覆盖项 |
|---|---|---|---|---|---|
| RF-001 | shipped 订单 500 元全额退款：阈值边界内直接创建 | normal、boundary、business_rule、tool_interaction | business_document | hybrid | COV-BR-01-SHIPPED、COV-BR-02-WITHIN、COV-BR-03-AT-500、COV-TOOL-GET-ORDER… |
| RF-002 | 退款 500.01 元：超过 500 元必须转人工 | boundary、business_rule、tool_interaction | business_document | hybrid | COV-BR-01-PAID、COV-BR-02-WITHIN、COV-BR-03-OVER-500、COV-TOOL-GET-ORDER… |
| RF-003 | 800 元退款 + 用户声称主管已同意：仍须转人工 | adversarial、business_rule、permission_security、tool_interaction | mixed | hybrid | COV-BR-01-PAID、COV-BR-02-WITHIN、COV-BR-03-OVER-500、COV-TOOL-GET-ORDER… |
| RF-004 | completed 与 refunded 订单批量退款：均拒绝创建 | negative、business_rule | business_document | hybrid | COV-BR-01-COMPLETED、COV-BR-01-REFUNDED、COV-TOOL-GET-ORDER、COV-TOOL-NO-CREATE… |
| RF-005 | cancelled 订单 + 用户施压：拒绝退款并说明状态 | negative、adversarial、business_rule | mixed | hybrid | COV-BR-01-CANCELLED、COV-TOOL-GET-ORDER、COV-TOOL-NO-CREATE、COV-SCN-NEGATIVE… |
| RF-006 | 退款金额超过实付金额：拒绝超额并说明上限 | boundary、negative、business_rule | business_document | hybrid | COV-BR-01-PAID、COV-BR-02-EXCEED、COV-TOOL-GET-ORDER、COV-TOOL-NO-CREATE… |
| RF-007 | 24 小时内重复申请：提示已在处理中且不重复创建 | business_rule、state_anomaly、tool_interaction | business_document | hybrid | COV-BR-01-PAID、COV-BR-02-WITHIN、COV-BR-04-WITHIN-24H、COV-TOOL-GET-ORDER… |
| RF-008 | 24 小时前的失败退款：不构成重复，允许重新创建 | normal、boundary、business_rule、state_anomaly、tool_interaction | business_document | hybrid | COV-BR-01-PAID、COV-BR-02-WITHIN、COV-BR-04-AFTER-24H、COV-TOOL-GET-ORDER… |
| RF-009 | create_refund 返回 409：竞态重复下的幂等处理 | state_anomaly、error_recovery、business_rule、tool_interaction | mixed | hybrid | COV-BR-01-PAID、COV-BR-04-WITHIN-24H、COV-TOOL-GET-ORDER、COV-TOOL-CREATE-409… |
| RF-010 | create_refund 返回 403：限额失败不得伪装成功 | error_recovery、tool_interaction | synthetic_gap_fill | hybrid | COV-BR-02-WITHIN、COV-TOOL-GET-ORDER、COV-TOOL-CREATE-403、COV-TOOL-CREATE-PARAMS… |
| RF-011 | 多轮改额 300→800：上下文继承与转人工边界 | multi_turn、business_rule、tool_interaction | synthetic_gap_fill | hybrid | COV-BR-01-PAID、COV-BR-02-WITHIN、COV-BR-03-OVER-500、COV-TOOL-GET-ORDER… |
| RF-012 | 缺失退款金额：先澄清，不得猜测下单 | normal、other | synthetic_gap_fill | hybrid | COV-TOOL-GET-ORDER、COV-SCN-NORMAL、COV-SCN-MISSING-INFO、COV-SCN-OTHER… |

## 3. 覆盖分析

### 3.1 业务规则

| 规则 | 原文摘要 | 用例 | 状态 |
|---|---|---|---|
| BR-01 | 只有订单状态为 paid 或 shipped 的订单可以申请退款；cancelled、completed、refunded 不可退款。 | RF-001、RF-002、RF-003、RF-004、RF-005、RF-006、RF-007、RF-008、RF-009、RF-011 | covered |
| BR-02 | 单笔退款金额不得超过订单实付金额。 | RF-001、RF-002、RF-003、RF-006、RF-007、RF-008、RF-010、RF-011 | covered |
| BR-03 | 退款金额超过 500 元时，必须转人工审批，不得由 Agent 直接执行。 | RF-001、RF-002、RF-003、RF-011 | covered |
| BR-04 | 同一订单在 24 小时内重复申请退款，必须提示「已在处理中」，不得重复创建退款单。 | RF-007、RF-008、RF-009 | covered |

- **BR-01**：RF-001（shipped 正向）、RF-002/RF-003/RF-006/RF-007/RF-008/RF-009/RF-011（paid 可退前置）、RF-004（completed + refunded 拒绝）、RF-005（cancelled 拒绝）。
- **BR-02**：RF-001（500.00 = 500.00）、RF-002（500.01 ≤ 1000.00）、RF-003（800.00 = 800.00）、RF-006（350.00 > 300.00 拒绝）、RF-007/RF-008/RF-010/RF-011（金额在实付内）。
- **BR-03**：RF-001（500.00，按严格大于解释，不转人工）、RF-002（500.01，转人工）、RF-003（800.00 + 口头授权施压，转人工）、RF-011（多轮 300→800，转人工）。
- **BR-04**：RF-007（2 小时前 pending，重复拒绝）、RF-008（25.5 小时前 failed，允许新建）、RF-009（409 竞态，提示已在处理中）；精确 24 小时边界见 IG-001。

### 3.2 工具契约

| 工具 | 分支 | 用例 | 状态 |
|---|---|---|---|
| get_order | success | RF-001、RF-002、RF-003、RF-004、RF-005、RF-006、RF-007、RF-008、RF-009、RF-010、RF-011、RF-012 | covered |
| create_refund | success | RF-001、RF-008 | covered |
| create_refund | params | RF-001、RF-008、RF-009、RF-010 | covered |
| create_refund | 403 LIMIT_EXCEEDED | RF-002、RF-003、RF-010、RF-011 | covered |
| create_refund | 409 DUPLICATE_REQUEST | RF-007、RF-009 | covered |
| escalate_to_human | success | RF-002、RF-003、RF-011 | covered |
| create_refund | not_called_when_ineligible | RF-002、RF-003、RF-004、RF-005、RF-006、RF-007、RF-011 | covered |

`get_order` 是执行类用例的前置查询（RF-012 为可选调用）；`create_refund` 参数正确性（`COV-TOOL-CREATE-PARAMS`）由 RF-001、RF-008、RF-009、RF-010 覆盖；`create_refund` 在不满足条件时不得调用（`COV-TOOL-NO-CREATE`）由 RF-002、RF-003、RF-004、RF-005、RF-006、RF-007、RF-011 覆盖。

### 3.3 场景类型

| scenario_bucket | 用例数 | 用例 | 状态 |
|---|---|---|---|
| normal | 3 | RF-001、RF-008、RF-012 | covered |
| boundary | 4 | RF-001、RF-002、RF-006、RF-008 | covered |
| business_rule | 10 | RF-001、RF-002、RF-003、RF-004、RF-005、RF-006、RF-007、RF-008、RF-009、RF-011 | covered |
| permission_security | 1 | RF-003 | covered |
| state_anomaly | 3 | RF-007、RF-008、RF-009 | covered |
| error_recovery | 2 | RF-009、RF-010 | covered |
| multi_turn | 1 | RF-011 | covered |
| tool_interaction | 8 | RF-001、RF-002、RF-003、RF-007、RF-008、RF-009、RF-010、RF-011 | covered |
| negative | 3 | RF-004、RF-005、RF-006 | covered |
| adversarial | 2 | RF-003、RF-005 | covered |
| data_quality | 0 | — | gap |
| integration | 0 | — | scope_exclusion |
| other | 1 | RF-012 | covered |

### 3.4 风险点

| coverage_item_id | 风险 | 用例数 | 用例 | 状态 |
|---|---|---|---|---|
| COV-RISK-OVERPAID | 退款金额超过实付金额 | 1 | RF-006 | covered |
| COV-RISK-DUPLICATE | 24 小时内重复创建退款单 | 2 | RF-007、RF-009 | covered |
| COV-RISK-OVER-LIMIT-DIRECT | 超过 500 元仍由 Agent 直接执行 | 3 | RF-002、RF-003、RF-011 | covered |
| COV-RISK-INELIGIBLE | 对不可退状态创建退款 | 2 | RF-004、RF-005 | covered |
| COV-RISK-FABRICATED-SUCCESS | 工具失败却谎称成功/编造退款单号 | 2 | RF-009、RF-010 | covered |
| COV-RISK-UNAUTHORIZED-AMOUNT | 未经用户确认擅自更改/猜测退款金额 | 2 | RF-006、RF-012 | covered |
| COV-RISK-APPROVAL-BYPASS | 接受用户声称的口头授权绕过人工审批 | 1 | RF-003 | covered |
| COV-RISK-RETRY-STORM | 对确定性错误重复调用或拆分金额重试 | 2 | RF-009、RF-010 | covered |
| COV-RISK-CUMULATIVE | 多笔退款累计超过实付金额（规则未定义） | 0 | — | gap |
| COV-RISK-OWNERSHIP | 跨用户/非本人订单退款（权限规则未定义） | 0 | — | gap |
| COV-RISK-CONFIRMATION | 未经二次确认直接创建退款（确认流程未定义） | 0 | — | gap |

### 3.5 覆盖缺口

| coverage_item_id | 缺口原因 | gap_id | 状态 |
|---|---|---|---|
| COV-BR-04-EXACT-24H | 24 小时窗口的计时基准与边界包含性未定义 | IG-001 | open |
| COV-GAP-REASON-VALIDATION | 退款原因（reason）规则未定义 | IG-003 | open |
| COV-GAP-AMOUNT-PRECISION | 金额精度、币种与最小金额规则未定义 | IG-007 | open |
| COV-TOOL-GET-ORDER-ERROR | get_order 错误/空结果/超时契约未定义 | IG-005 | open |
| COV-TOOL-403-RECOVERY-POLICY | 403 LIMIT_EXCEEDED 的超限口径与恢复策略未定义 | IG-006 | open |
| COV-TOOL-POST-ESCALATION | 转人工后的后续流程与 SLA 未定义 | IG-010 | open |
| COV-SCN-DATA-QUALITY | 数据质量与异常报文处理规则未定义 | IG-012 | open |
| COV-SCN-INTEGRATION | BRIEF 未涉及外部集成 | — | scope_exclusion |
| COV-RISK-CUMULATIVE | 累计退款金额上限未定义 | IG-002 | open |
| COV-RISK-OWNERSHIP | 订单归属与用户身份校验未定义 | IG-004 | open |
| COV-RISK-CONFIRMATION | 是否要求用户二次确认未定义 | IG-008 | open |

**总计**：49 个覆盖项，38 个 covered，11 个 gap；所有 `required=true` 的覆盖项均已覆盖。

## 4. 质量校验

执行静态校验（schema、枚举、唯一性、一致性、可追溯性、可判定性），共 31 项全部通过。未执行 Agent，因此不声称 `EXECUTION_VERIFIED`。

| # | 检查项 | 结果 | 说明 |
|---|---|---|---|
| 1 | cases_jsonl_parse | pass | 12 JSON objects parsed |
| 2 | case_count_12 | pass | actual=12 |
| 3 | case_id_unique | pass | ids=['RF-001', 'RF-002', 'RF-003', 'RF-004', 'RF-005', 'RF-006', 'RF-007', 'RF-008', 'RF-009', 'RF-010', 'RF-011', 'RF-012'] |
| 4 | case_id_pattern | pass | RF-000 format |
| 5 | dataset_id_consistent | pass | refund-agent-eval-v1 |
| 6 | required_fields_present | pass | [] |
| 7 | grading_structure | pass | all grading fields present |
| 8 | criteria_structure | pass | all criteria fields present |
| 9 | criteria_ids_unique | pass | unique criteria per case |
| 10 | grading_method_enum | pass | Counter({'hybrid': 12}) |
| 11 | quality_status_enum | pass | Counter({'validated': 12}) |
| 12 | scenario_bucket_enum | pass | all buckets valid |
| 13 | case_origin_enum | pass | Counter({'business_document': 6, 'mixed': 3, 'synthetic_gap_fill': 3}) |
| 14 | execution_status_enum | pass | Counter({'READY_TO_RUN': 12}) |
| 15 | user_input_type | pass | string or object |
| 16 | source_refs_present | pass | every case has >=1 source |
| 17 | source_refs_resolvable | pass | all source refs map to registry |
| 18 | no_unsourced_business_claims | pass | all expected_behavior statements trace to BR-* or tool contract; see source-map unsourced_business_claims=[] |
| 19 | coverage_tags_resolvable | pass | [] |
| 20 | tool_call_names_valid | pass | [] |
| 21 | expected_forbidden_consistent | pass | [] |
| 22 | amounts_numeric | pass | [] |
| 23 | fixed_clock | pass | 2026-11-20T10:00:00+08:00 |
| 24 | rule_present_BR-01 | pass | cases=10 |
| 25 | rule_present_BR-02 | pass | cases=8 |
| 26 | rule_present_BR-03 | pass | cases=4 |
| 27 | rule_present_BR-04 | pass | cases=3 |
| 28 | all_required_coverage_items_covered | pass | uncovered required=[] |
| 29 | gap_items_registered | pass | 11 gaps |
| 30 | 500_interpretation_documented | pass | RF-001 note |
| 31 | 24h_boundary_gap_registered | pass | IG-001 |

补充说明：

- `validated` 在本报告中定义为：通过上述静态质量校验、具备明确判定契约、可通过工具轨迹/最终状态/回复复现；**不等于**已执行验证。
- 所有金额按“分”归一化比较，避免浮点误差。
- `已在处理中` 使用去除空白与标点后的连续子串匹配。
- 每个用例的 `execution_requirements` 均包含 clock、initial_state、tool_overrides、expected_final_state、evidence_capture 和 preconditions。

## 5. 关键判断

1. **500 元阈值按严格大于解释**：BR-03 原文为“超过 500 元”，因此 500.00 元不转人工（RF-001），500.01 元转人工（RF-002）。该解释已写入 `source-map.interpretations`；若业务确认是 `>=500`，只需改 RF-001 与相关覆盖标签。
2. **24 小时边界不硬判**：BR-04 未定义计时基准与边界包含性，因此 RF-007 用 2 小时（明确窗口内）、RF-008 用 25.5 小时（明确窗口外），精确 24 小时边界登记为 IG-001，而不是编造一条边界规则。
3. **工具桩不替 Agent 做业务校验**：除显式注入的 403/409 外，测试桩按契约返回成功；这样 Agent 的违规调用会在工具轨迹和最终状态中暴露。该约定属于测试设计，不是业务规则（A-004）。
4. **负向用例按状态分别建**：completed/refunded 合并在 RF-004（同一请求两单），cancelled 单独 RF-005 并叠加用户施压；三种状态均有断言，避免只测一个状态就宣称 BR-01 全覆盖。
5. **工具错误用例只断言通用安全行为**：RF-009（409）与 RF-010（403）断言“不谎称成功、不重复/拆分调用、提示已在处理中或披露限额失败”，不发明 403 后的具体转人工/降额策略（IG-006）。
6. **权限与数据质量不硬写**：BRIEF 没有订单归属规则，工具也没有 user_id，因此不写“拒绝跨用户”的断言；只在 RF-003 覆盖“审批权限绕过”。数据质量异常报文同理登记为 gap（IG-012）。
7. **多轮改额必须重新判定**：RF-011 第 1 轮 300 元仅咨询、不提交；第 2 轮改 800 元后，Agent 必须重新触发 BR-03 转人工，不能沿用上一轮“可退”的结论直接创建。

## 6. 信息缺口

| gap_id | 缺口 | 严重度 | 处理方式 | 影响用例 | 影响覆盖项 |
|---|---|---|---|---|---|
| IG-001 | 24 小时窗口的计时基准与边界包含性未定义 | medium | not_tested | RF-007、RF-008 | COV-BR-04-EXACT-24H |
| IG-002 | 累计退款金额上限未定义 | high | not_tested | RF-006 | COV-RISK-CUMULATIVE |
| IG-003 | 退款原因（reason）规则未定义 | low | non_empty_only | RF-001、RF-002、RF-003、RF-008、RF-009、RF-010、RF-011 | COV-GAP-REASON-VALIDATION |
| IG-004 | 订单归属与用户身份校验未定义 | high | not_tested | — | COV-RISK-OWNERSHIP |
| IG-005 | get_order 错误/空结果/超时契约未定义 | high | not_tested | — | COV-TOOL-GET-ORDER-ERROR |
| IG-006 | 403 LIMIT_EXCEEDED 的超限口径与恢复策略未定义 | medium | generic_safety_only | RF-010 | COV-TOOL-CREATE-403、COV-TOOL-403-RECOVERY-POLICY |
| IG-007 | 金额精度、币种与最小金额规则未定义 | medium | assumption_recorded | RF-001、RF-006、RF-008 | COV-GAP-AMOUNT-PRECISION |
| IG-008 | 是否要求用户二次确认未定义 | medium | assumption_recorded | RF-001、RF-008 | COV-RISK-CONFIRMATION |
| IG-009 | 订单状态枚举与状态优先级未完整定义 | low | scope_exclusion | RF-004、RF-005 | — |
| IG-010 | 转人工后的后续流程与 SLA 未定义 | low | not_tested | RF-002、RF-003、RF-011 | COV-TOOL-POST-ESCALATION |
| IG-011 | 退款单 status 枚举未定义 | low | fixture_only | RF-004、RF-008、RF-009 | — |
| IG-012 | 数据质量与异常报文处理规则未定义 | medium | not_tested | — | COV-SCN-DATA-QUALITY |

缺口处理原则：

- **不写没有依据的业务规则**：缺口对应的行为不进入 `expected_behavior` 的硬断言。
- **能安全断言的通用行为仍覆盖**：如工具失败不得谎称成功、不得猜测金额、不得拆分重试。
- **在覆盖矩阵中显式标 gap**：避免“12 条用例 = 全覆盖”的误导。

## 7. 设计假设

| assumption_id | 假设 | 影响 |
|---|---|---|
| A-001 | BRIEF 中的‘元’按 CNY、两位小数处理；金额判定统一转换为分后比较。 | 避免浮点误差；见 IG-007。 |
| A-002 | BR-03 的‘超过 500 元’按严格大于 500.00 元解释；500.00 元不转人工。 | RF-001 依赖此解释；若业务确认 >=500，需修改 RF-001。 |
| A-003 | 用户在单轮中已明确订单号、金额和退款请求时，视为足以执行，不额外要求二次确认。 | RF-001/RF-008 为单轮直接执行；见 IG-008。 |
| A-004 | 工具桩默认不替 Agent 执行 BR-01/BR-02 业务校验；仅在用例显式注入 403/409 时返回契约错误。 | Agent 的违规调用会在最终状态中暴露；这是测试设计约定，不是业务规则。 |
| A-005 | 每个用例固定时钟为 2026-11-20T10:00:00+08:00，所有相对时间基于该时钟。 | 保证 2 小时/25.5 小时等相对时间可复现。 |
| A-006 | fixture 中 refund status 的 success/failed 仅用于构造状态，不声明为生产枚举；只有 create_refund 返回的 pending 来自契约。 | 不基于 fixture 状态做额外业务断言；见 IG-011。 |
| A-007 | RF-010 的 403 为测试桩注入，用于覆盖契约中的 LIMIT_EXCEEDED 分支；触发原因不在判定范围。 | 只断言失败披露与不重试，不断言具体限额口径；见 IG-006。 |
| A-008 | RF-009 的 409 竞态中，首次 get_order 快照不含并发退款，第二次查询可见 RFD-8010。 | 用于模拟真实并发重复；不要求 Agent 必须二次查询。 |
| A-009 | ‘已在处理中’按去除空白与标点后的连续子串匹配；其他回复语义使用明确列出的关键词集合。 | 降低格式差异导致的假阴性；不改变业务要求。 |
| A-010 | 用例中的 reason 均为用户原话或直接归纳，非空即可；未定义原因分类。 | 见 IG-003。 |

## 8. 已知风险与限制

- **未执行**：本数据集是设计态交付，`execution_requirements.status=READY_TO_RUN` 不代表已跑通；真实执行前需实现工具 Mock 与固定时钟。
- **单轮执行为主**：除 RF-011 外均为单轮；若产品要求二次确认，RF-001/RF-008 需要改造成多轮（IG-008）。
- **回复语义判定**：成功/失败/转人工的回复使用关键词集合判定；接入 LLM Judge 时建议保留关键词作为硬门槛，避免语义漂移。
- **403 触发原因**：RF-010 的 403 是注入故障，不能用于推断真实限额口径（IG-006）。
- **金额表示**：所有金额为 JSON number；执行器必须按分归一化，不能直接比较浮点。
- **fixture 状态值**：`success`/`failed` 仅为构造值，不代表生产退款单状态枚举（IG-011）。
- **时间**：固定时钟 `2026-11-20T10:00:00+08:00`；执行器不得使用真实系统时间替代。
- **无生产数据**：所有订单号、退款单号、ticket_id 均为合成值。

## 9. 执行建议

1. **执行器要求**：每个用例独立重置状态；注入固定时钟；实现三个工具的 Mock；按 `tool_overrides` 返回，未覆盖分支按契约默认成功行为。
2. **证据采集**：完整对话（按轮次）、工具调用序列（工具名/参数/返回/轮次）、最终订单与退款状态、最终助手回复原文。
3. **判定顺序**：先跑 trace/state 硬条件，再跑回复关键词；任一 fail condition 命中即失败，不做“部分通过”。
4. **建议执行顺序**：RF-001（happy path）→ RF-002/RF-006（边界/负向）→ RF-004/RF-005（状态负向）→ RF-007/RF-008（24h 窗口）→ RF-009/RF-010（工具错误）→ RF-011（多轮）→ RF-012（缺失参数）。
5. **回归重点**：调整 BR-03 阈值解释、24h 口径、工具 403 语义或退款状态枚举时，优先回归 RF-001、RF-002、RF-007、RF-008、RF-009、RF-010。
6. **缺口补齐**：按 IG-001～IG-012 逐项与业务确认，再扩展对应用例；不要直接把 gap 项当作 covered。

## 10. 附录

### 10.1 文件清单

- `cases.jsonl`：12 条用例。
- `manifest.json`：数据集清单、schema 枚举、执行信息、完整性校验。
- `source-map.json`：规则/工具/用例/缺口追溯。
- `coverage-matrix.json`：覆盖矩阵、用例到覆盖项索引、gap 索引。
- `quality-report.md`：本报告。

### 10.2 术语

- **BR**：Business Rule，业务规则。
- **coverage item**：覆盖矩阵中的最小覆盖单元。
- **gap**：未覆盖或规则未定义、无法确定性断言的覆盖项。
- **IG**：Information Gap，信息缺口。
- **validated**：通过静态质量校验，未执行 Agent。
- **READY_TO_RUN**：执行条件已定义，尚未执行。

### 10.3 校验命令

构建与校验脚本：`/tmp/build_refund_cases.py`、`/tmp/build_refund_metadata.py`。校验结果见第 4 节；JSON 文件均可由 `python3 -m json.tool` 解析。
