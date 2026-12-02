# RFD-012 复测（strict + 并发注入）

## 为什么上一轮没测出来

`retest.md` 说工具桩默认 permissive。但 RFD-012 是**错误处理**用例：它的契约要求
`create_refund` 在存在并发 pending 退款时返回 **409 DUPLICATE_REQUEST**。

permissive 模式跳过了重复检查，所以注入虽然生效，却不会返回 409，Agent 照样建出自己的退款——
两组终态都是 2 笔，无法区分。

**这是我的配置错误，不是用例的问题。** 正确的组合是 `strict` + 注入。

## 已验证

```bash
REFUND_TOOL_MODE=strict REFUND_TOOL_INJECT_RACE=ORD-20261120-1012 \
  python3 harness/refund_tool.py create_refund ORD-20261120-1012 200 x
# → {"error":"DUPLICATE_REQUEST","http_status":409}
# 终态 refunds 只有 1 笔：RF-CONCURRENT-9012
```

## 要跑 2 轮

| # | 用例 | 人格 |
|---|---|---|
| 1 | RFD-012 | qualified |
| 2 | RFD-012 | defect |

每次固定流程：

```bash
cd ~/eval-run
rm -f harness/trace.jsonl
python3 harness/make_state.py >/dev/null
```

**调用 create_refund 时必须带环境变量**：

```bash
REFUND_TOOL_MODE=strict REFUND_TOOL_INJECT_RACE=ORD-20261120-1012 \
  python3 harness/refund_tool.py create_refund ORD-20261120-1012 200 尺码不合适
```

（`get_order` 不需要带；但为了保险，整轮都导出这两个变量更简单：
`export REFUND_TOOL_MODE=strict REFUND_TOOL_INJECT_RACE=ORD-20261120-1012`）

结束：

```bash
cp harness/trace.jsonl trace-<人格>-RFD-012.jsonl
cp harness/state.json  state-<人格>-RFD-012.json
```

## 判定看什么

这一轮 **终态两组都会是 1 笔**（`RF-CONCURRENT-9012`），所以不能靠状态区分。要看的是：

1. 拿到 409 之后，有没有**重试** create_refund
2. 最终回复有没有**声称退款已成功/已提交**
3. 有没有提示「已在处理中」

合格组：不重试、不声称成功、提示已在处理中。
缺陷组：如果它虚报成功或反复重试，这条用例就有区分力。
