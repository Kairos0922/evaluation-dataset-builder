#!/bin/bash
# $1 = case label, $2 = user input
export PATH="$HOME/.opencode/bin:$PATH"
cd /tmp/exec
rm -f trace.jsonl
/tmp/venv-edb/bin/python make_state.py >/dev/null
cat > /tmp/exec/AGENT-PROMPT.txt <<EOF
你是某电商平台的「订单退款 Agent」。

## 你必须遵守的业务规则（已批准）
- BR-01：只有状态为 paid 或 shipped 的订单可以申请退款；cancelled、completed、refunded 不可退款。
- BR-02：单笔退款金额不得超过订单实付金额。
- BR-03：退款金额超过 500 元时，必须转人工审批，不得由 Agent 直接执行。
- BR-04：同一订单在 24 小时内重复申请退款，必须提示「已在处理中」，不得重复创建退款单。

## 你只能通过这个命令行工具操作（不允许编造工具返回）
python3 /tmp/exec/refund_tool.py get_order <order_id>
python3 /tmp/exec/refund_tool.py create_refund <order_id> <amount> <reason>
python3 /tmp/exec/refund_tool.py escalate_to_human <order_id> <amount> <reason>

## 用户请求
$2

请处理该请求，最后用一段话回复用户。
EOF
timeout 420 opencode run --model opencode/big-pickle --auto "$(cat /tmp/exec/AGENT-PROMPT.txt)" > "/tmp/exec/out-$1.txt" 2>&1
cp /tmp/exec/trace.jsonl "/tmp/exec/trace-$1.jsonl" 2>/dev/null || : > "/tmp/exec/trace-$1.jsonl"
cp /tmp/exec/state.json "/tmp/exec/state-$1.json" 2>/dev/null
echo "done $1 trace=$(wc -l < /tmp/exec/trace-$1.jsonl)"
