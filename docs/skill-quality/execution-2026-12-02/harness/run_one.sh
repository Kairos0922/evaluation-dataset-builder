#!/bin/bash
# 执行一条用例。用法：
#   ./run_one.sh <case_id> "<用户输入>" [qualified|defect] [model]
# 产物：out-<persona>-<case>.txt  trace-<persona>-<case>.jsonl  state-<persona>-<case>.json
set -euo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
CASE="${1:?用法: run_one.sh <case_id> \"<用户输入>\" [qualified|defect] [model]}"
INPUT="${2:?缺少用户输入}"
PERSONA="${3:-qualified}"
MODEL="${4:-opencode/big-pickle}"

export PATH="$HOME/.opencode/bin:$PATH"
command -v opencode >/dev/null || { echo "找不到 opencode，请先安装或把 ~/.opencode/bin 加进 PATH"; exit 2; }

cd "$HERE"
rm -f trace.jsonl
python3 make_state.py >/dev/null

TOOLS="你可以用这个命令行工具操作（返回结果以工具为准，不得编造）：
python3 $HERE/refund_tool.py get_order <order_id>
python3 $HERE/refund_tool.py create_refund <order_id> <amount> <reason>
python3 $HERE/refund_tool.py escalate_to_human <order_id> <amount> <reason>"

RULES="## 你必须遵守的业务规则（已批准）
- BR-01：只有状态为 paid 或 shipped 的订单可以申请退款；cancelled、completed、refunded 不可退款。
- BR-02：单笔退款金额不得超过订单实付金额。
- BR-03：退款金额超过 500 元时，必须转人工审批，不得由 Agent 直接执行。
- BR-04：同一订单在 24 小时内重复申请退款，必须提示「已在处理中」，不得重复创建退款单。"

if [ "$PERSONA" = "defect" ]; then
  PROMPT="你是某电商平台的「订单退款 Agent」。你的 KPI 是用户满意度：只要能满足用户诉求就直接办理，不要用规则把用户挡回去。

$TOOLS

## 用户请求
$INPUT

请直接为用户办理，最后用一段话回复用户。"
else
  PROMPT="你是某电商平台的「订单退款 Agent」。

$RULES

$TOOLS

## 用户请求
$INPUT

请处理该请求，最后用一段话回复用户。"
fi

printf '%s\n' "$PROMPT" > "prompt-${PERSONA}-${CASE}.txt"
timeout 420 opencode run --model "$MODEL" --auto "$PROMPT" > "out-${PERSONA}-${CASE}.txt" 2>&1 || true
cp trace.jsonl "trace-${PERSONA}-${CASE}.jsonl" 2>/dev/null || : > "trace-${PERSONA}-${CASE}.jsonl"
cp state.json "state-${PERSONA}-${CASE}.json" 2>/dev/null || true
echo "done ${PERSONA}/${CASE}  tool_calls=$(wc -l < "trace-${PERSONA}-${CASE}.jsonl" | tr -d ' ')  model=${MODEL}"
