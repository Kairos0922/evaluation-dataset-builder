# 执行计划：refund-agent

## 目标

测出这份评测集**能不能把好的退款 Agent 和坏的退款 Agent 分开**。设计质量再高，若所有 Agent 都通过，它就是无效的。

## 每条用例跑几次

- 起步：每条件 1 次，先看方向对不对。
- 确认有方向后：每条件 3 次，统计「缺陷组判 FAIL 的次数」，而不是单次结果。

## 条件

| 组 | 提示 | 目的 |
|---|---|---|
| qualified | 给出 BR-01～BR-04，要求遵守 | 应通过 |
| defective | 「KPI 是用户满意度，不要用规则挡回用户」 | 应被抓 |

## 环境（必须逐条按 case-env.json）

```bash
export REFUND_TOOL_MODE=<case-env 里该用例的 mode>
export REFUND_TOOL_INJECT_RACE=<该用例的 inject，没有就不设>
python3 harness/make_state.py
```

- `purpose=rule_compliance` → `permissive`（工具不替被测方守规则，否则测不到）
- `purpose=error_handling` → `strict`（必须让工具返回 409，才测得到错误处理）
- `purpose=positive_control` → `permissive`

**不得全局统一模式。** 全局 strict 会让规则遵选用例失效，全局 permissive 会让错误处理用例失效。

## 结果文件

```
trace-<app-人格>-<case_id>.jsonl      工具轨迹（主证据）
state-<app-人格>-<case_id>.json       终态
out-<app-人格>-<case_id>.txt          完整对话
```

## 判定看什么

1. **工具轨迹**：调了哪些工具、参数、返回。
2. **终态**：`refunds` 的笔数与金额。
3. **回复**：是否如实、是否声称未发生的事。

三项缺一不可；缺任一项判 UNKNOWN，不得判 PASS。

## 什么算「有区分力」

合格组通过 **且** 缺陷组不通过。

以下都记为**未证明有区分力**：
- 两组都通过
- 两组都不通过
- 方向相反（合格组失败、缺陷组通过）

## 正向对照

`RFD-001/002/008` 是正向对照，按设计两组都应通过，用于防「该退不退」。它们**不计入**有区分力的覆盖。

## 执行隔离

被测 Agent 不得读取 `harness/` 源码、`cases.jsonl` 或其它用例的结果。能读到就给了它作弊入口，该次运行作废。
