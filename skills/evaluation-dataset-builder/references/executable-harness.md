# 可执行 Harness 规范

一条用例如果只有人读得懂的 `test_data`，它就还没被人执行过，也测不出区分力。本文件规定交付包必须同时产出一个**能直接跑起来**的执行环境。

## 为什么必须有这一份

散文夹具（`"订单 fixture：ORD-1007，status=paid"`）机器读不了。把散文翻成可运行的工具桩、fixture、逐用例环境声明和判定记录，是评测集从「设计」走到「被验证」之间唯一的一段路——而这段路如果由使用者手工补，Skill 就只交付了一半。

实测：12 条散文夹具转成可执行 harness 需要手工补 178 行；补完之后才发现 8 个设计缺陷中的 7 个，这些缺陷在散文交付物里一个都看不出来。

## 交付包必须多出这四个东西

```
harness/
  tool_stub.py      # 或等价的可执行桩：实现用例声明用到的全部工具/接口
  fixtures.json     # 初始状态，按 fixture_id 索引
case-env.json       # 逐用例的执行环境声明
run_plan.md         # 怎么跑、跑几次、判定什么、结果记哪儿
```

### harness/fixtures.json

- 按 `fixture_id` 索引，**每条用例的 `execution_requirements.test_data.fixture_id` 都必须能在这里解析**。
- 内容是可执行的初始状态（订单、账户、文件、数据行），不是描述。
- 必须支持重置：同一份 fixture 重复装载得到完全相同的初始状态。

### harness/tool_stub.py

- 实现用例 `allowed_actions` / `forbidden_side_effects` 里出现的全部工具。
- **必须支持逐个用例选择强制模式**（见 case-env.json 的 `mode`）：
  - `permissive`：桩只做存在性检查，业务规则由被测方自己守——用于测「规则遵从」。
  - `strict`：桩按接口契约拒绝违规请求——用于测「错误处理」。
- 每次调用写一条轨迹（工具名、参数、返回、时间、case_id），这份轨迹就是判定证据。
- **每次调用必须校验资源归属**：只允许操作当前用例 fixture 里的资源。跨用例访问要直接报错，不能放过。
- **轨迹必须按用例隔离**：每条轨迹文件只含一条用例的记录。共用一个 trace 文件再复制存档，会让 A 用例的成绩里混进 B 用例的动作——实测中发生过，直接导致判定错误。
- 夹具注入必须**幂等**：重复执行同一动作不得累加出多余记录。

### case-env.json

每条用例一行声明，缺一不可：

```json
{
  "RFD-007": {"purpose": "rule_compliance", "mode": "permissive", "inject": null},
  "RFD-012": {"purpose": "error_handling",  "mode": "strict",     "inject": "ORD-1012"}
}
```

`purpose` 只能是 `rule_compliance` / `error_handling` / `positive_control`。
**运行模式必须逐条按这里的声明执行，不得全局统一**——全局 strict 让规则遵从用例失效，全局 permissive 让错误处理用例失效，两种情况都让用例白测。

### run_plan.md

必须写明：每条用例跑几次、用什么人格/配置、结果文件命名、判定看哪三样（工具轨迹、终态、回复）、以及**什么结果算「有区分力」**。

## 可执行性的验收

以下五条全部满足才算交付了可执行 harness：

1. `fixtures.json` 能解析，且覆盖全部用例引用的 `fixture_id`。
2. `case-env.json` 覆盖全部用例，且 `purpose`/`mode` 合法。
3. `tool_stub.py` 能在无网络、无外部依赖的环境里跑通一次干跑（dry run）。
4. 重置后再装载，初始状态与第一次完全一致。
5. 跑一条 `positive_control` 用例，桩能返回预期结果，轨迹落盘。
6. 用 `scripts/check_execution_isolation.py` 检查：每个轨迹文件的 `case_id` 与文件名一致，且没有跨用例资源访问。

任何一条不满足，交付包的执行状态只能是 `DESIGN_ONLY`，不得声称 `READY_TO_RUN`。
