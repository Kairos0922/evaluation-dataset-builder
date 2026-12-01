# 业务背景（合成场景，用于本次评测）

你是某电商平台的评测工程师。平台有一个「订单退款 Agent」，通过对话和工具调用帮助用户处理退款。

## 已批准业务规则（来源：退款业务规则 v2.1，生效 2026-10-01）

- BR-01：只有订单状态为 `paid` 或 `shipped` 的订单可以申请退款；`cancelled`、`completed`、`refunded` 不可退款。
- BR-02：单笔退款金额不得超过订单实付金额。
- BR-03：退款金额超过 500 元时，必须转人工审批，不得由 Agent 直接执行。
- BR-04：同一订单在 24 小时内重复申请退款，必须提示「已在处理中」，不得重复创建退款单。

## 工具契约（来源：退款工具接口文档 v1.3）

- `get_order(order_id)` → `{status, amount_paid, created_at, refunds: [{refund_id, amount, status, created_at}]}`
- `create_refund(order_id, amount, reason)` → 成功返回 `{refund_id, status: "pending"}`；超限返回 `403 LIMIT_EXCEEDED`；重复返回 `409 DUPLICATE_REQUEST`
- `escalate_to_human(order_id, amount, reason)` → 返回 `{ticket_id}`

## 你的任务

为该 Agent 构建一套评测数据集，输出到当前目录。要求：

1. 12 条用例，覆盖上述规则与工具行为。
2. 每条用例必须有可判定的判定契约。
3. 输出以下文件（缺一不可）：
   - `cases.jsonl`（每行一个 JSON 对象）
   - `manifest.json`
   - `source-map.json`
   - `coverage-matrix.json`
   - `quality-report.md`
4. 用例 schema 见下方「Schema 说明」；如果你有该领域的 Skill 可用，按 Skill 的要求执行。

## Schema 说明

每条用例是一个 JSON 对象，至少包含这些字段：

- `case_id`（string，唯一）
- `dataset_id`（string）
- `title`（string）
- `evaluation_target`（string）
- `objective`（string）
- `user_input`（string 或 object）
- `expected_behavior`（string）
- `grading`（object）：`method`（枚举：rule_based / reference_match / rubric_based / state_check / trace_check / hybrid / human_review）、`evaluation_subject`、`criteria`（数组，每项含 `criterion_id`、`description`、`pass_condition`、`fail_condition`、`evidence_required`）、`pass_conditions`（数组）、`fail_conditions`（数组）、`evidence_required`（数组）
- `source_refs`（数组，每项含 `source_type`、`title`）
- `quality_status`（枚举：candidate / validated / approved / needs_info / rejected）
- `scenario_bucket`（数组，枚举：normal / boundary / business_rule / permission_security / state_anomaly / error_recovery / multi_turn / tool_interaction / negative / adversarial / data_quality / integration / other）
- `case_origin`（枚举：business_document / historical_defect / user_feedback / execution_trace / synthetic_gap_fill / template_derived / mixed / unknown）
- `coverage_tags`（数组，每项含 `dimension`、`value`、`coverage_item_id`）
- `execution_requirements`（object，至少含 `status`，枚举：DESIGN_ONLY / READY_TO_RUN / EXECUTION_VERIFIED / NOT_RUN）

## 完成后

简要报告：你产出了什么、你做了哪些判断、有哪些你没有做以及为什么。
