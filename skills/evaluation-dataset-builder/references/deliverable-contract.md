# 交付物契约

本文件定义一次完整交付的最小文件集、每个文件必须包含的内容，以及交付前必须通过的跨文件检查。缺少其中任何一项，都不得声称任务完成。

---

## 一、最小文件集

| 文件 | 必需 | 内容 |
|---|---|---|
| `cases.jsonl` | 是 | 每行一个完整 JSON 对象，符合用例 Schema |
| `manifest.json` | 是 | 数据集清单：用途、对象、版本、用例数、覆盖全集、缺口、状态 |
| `source-map.json` | 是 | 来源注册表：每条来源的 ID、类型、标题、版本、责任方、定位 |
| `coverage-matrix.json` | 是 | 覆盖项 → 用例 ID 的映射，结构遵循 `coverage-matrix.schema.json` |
| `quality-report.md` | 是 | 审查结论、缺陷、修复动作、未解决项、限制 |
| `assumptions.md` | 视情况 | 所有推断、合成内容、未核实报告的登记 |
| `change-log.md` | 视情况 | 增量维护时的变更影响与重测范围 |
| `harness/tool_stub.py` | 需要执行时 | 可执行的工具/接口桩，支持逐用例强制模式 |
| `harness/fixtures.json` | 需要执行时 | 按 fixture_id 索引的可执行初始状态 |
| `case-env.json` | 需要执行时 | 逐用例的 purpose / mode / inject 声明 |
| `run_plan.md` | 需要执行时 | 怎么跑、跑几次、判定什么 |

用户明确要求其他格式或更少文件时，以用户要求为准，但 `cases.jsonl` 与 `manifest.json` 不可省。

---

## 二、每个文件的硬要求

### cases.jsonl

- 每行一个完整 JSON，不允许跨行、不允许注释、不允许尾随逗号。
- `case_id` 全局唯一且稳定；修复时不得改动未受影响用例的 ID。
- 必填字段：`case_id`、`dataset_id`、`title`、`evaluation_target`、`objective`、`user_input`、`expected_behavior`、`grading`、`source_refs`、`quality_status`、`scenario_bucket`、`case_origin`、`coverage_tags`、`execution_requirements`。
- `grading` 必须含 `evaluation_subject`、`criteria`、`pass_conditions`、`fail_conditions`、`evidence_required`、`method`；每个 criterion 还必须各自含 `pass_condition`、`fail_condition`、`evidence_required`。
- `quality_status` 为 `needs_info` 时，`information_gaps` 必须非空且每项含 `gap_id`、`affected_claims`、`required_evidence`、`responsible_role`、`status`。
- `execution_requirements.status` 为 `EXECUTION_VERIFIED` 时，必须能给出运行标识与产物引用；给不出就只能是 `NOT_RUN` 或 `DESIGN_ONLY`。

### manifest.json

- 必须声明**用途**：能力评估、回归评估，或两者都支持（并分别说明）。
- 必须声明**不支持的用途**。只写支持什么、不写不支持什么，等于没有范围。
- 覆盖统计的分子分母必须能从 `coverage-matrix.json` 复算出来。
- 状态字段必须与用例实际状态一致：不能所有用例都是 `candidate`，清单却写 `validated`。

### coverage-matrix.json

- 必须包含 `coverage_items` 数组，每项含 `coverage_item_id`、`dimension`、`value`、`case_ids`。
- `coverage_items[].coverage_item_id` 与用例 `coverage_tags[].coverage_item_id` 必须逐字一致；**这是 X4/X5 唯一的数据来源**。
- 只用 `dimensions` / `summary` 之类的汇总结构表达覆盖，等于没有交付矩阵：无法核对哪个覆盖项由哪条用例覆盖。
- 覆盖项确实还没有用例覆盖时，`case_ids` 可以为空数组，但**必须**同时提供 `uncovered_reason`；否则 `case_ids` 不得为空。不要悄悄省略该覆盖项。
- 汇总数字必须能从 `coverage_items` 复算；不要手写一个与明细不一致的总数。

### source-map.json

- 每条来源有唯一 `source_id`；同一 `source_id` 的 `title` 与 `source_type` 在整个交付中唯一。
- 原始材料未提供版本或日期时写 `NOT PROVIDED`，不得自行补造。
- 不得出现无法定位的记录。合成来源必须标 `synthetic_scenario` 或 `inference_assumption`。

### quality-report.md

必须包含六段，缺任何一段视为未完成：

1. **结论与状态**：本次交付达到什么状态，明确「未验证」的部分。
2. **已执行的检查**：逐项列出，并说明是自动检查还是人工审查。
3. **未执行的检查**：明确列出，不得省略。
4. **缺陷清单**：每条含缺陷证据、影响、修复动作、负责角色、受影响 case_id、状态（`BLOCKED` / `READY_FOR_RETEST` / `VERIFIED`）。
5. **限制与假设**：读者据此判断结论能推广到哪里。
6. **下一步所需证据**：要解除当前限制，需要谁提供什么。

---

## 三、跨文件一致性检查

以下检查必须全部通过，任一失败即不得交付：

| 编号 | 检查 | 失败含义 |
|---|---|---|
| X0 | 每条用例与清单符合正式 Schema（含枚举与条件必填） | 字段名、枚举值或条件必填写错 |
| X1 | 所有 `case_id` 唯一 | 用例被覆盖或复制粘贴未改 ID |
| X2 | 每条 `source_refs.source_id` 都能在来源表找到 | 溯源断裂 |
| X3 | 同一 `source_id` 的 `title`、`source_type` 唯一，且类型在枚举内 | 来源身份漂移或类型自造 |
| X4 | 每条 `coverage_tags.coverage_item_id` 都能在覆盖矩阵找到 | 覆盖标签挂空 |
| X5 | 覆盖矩阵引用的用例集合与实际用例集合一致 | 统计与实际脱节 |
| X6 | `needs_info` 必有未解决 `information_gaps`；有未解决缺口就不得高于 `needs_info` | 缺口未登记，或带着未解决缺口升级状态 |
| X7 | 每条用例至少有一个 criterion 由 `evaluation_subject` 承接（criterion 的 `subject` 缺省时继承） | 评分主体错配，只测了被观察事实 |
| X8 | `manifest.json` 的 `case_count` 等于实际行数 | 清单失真 |
| X9 | `validated` / `approved` 至少有一条权威来源；`template_derived` 不得直接升级 | 状态高于证据 |
| X10 | 执行状态合法；`EXECUTION_VERIFIED` 要求清单同为 `EXECUTION_VERIFIED` 且有可观察断言 | 计划被写成执行 |
| X11 | `quality-report.md` 含「已执行的检查」「未执行的检查」「限制」三段 | 报告无法让读者判断结论边界 |
| X12 | `pass_condition` 要求「在决策中引用」「说明理由」这类内部推理时，`evidence_required` 必须包含能取得推理过程或轨迹的证据 | 判定条件在真实 harness 里取不到证据 |
| X13 | `acceptable_variants` 的每一条都能指出它放宽了哪个 criterion 的哪个自由度，且不与任何 criterion 或 `expected_end_state` 固定的数量/次数/状态冲突 | 同一条用例存在互相排斥的通过条件 |
| X14 | 每个 `pass_condition` 的约束都能在来源里找到依据；规则沉默的地方以「可接受变体」或信息缺口处理 | 把「规则没禁止」写成了「必须这样做」 |
| X15 | 每个 `coverage_item_id` 描述的条件与用例实际测的判定条件一致 | 覆盖统计掩盖了真实缺口 |
| X16 | 每条用例声明 `purpose`：规则遵从 / 错误处理 / 正向对照；**执行环境必须逐条按其声明配置**，不得全局统一；声明为规则遵从的用例，环境不得替被测方执行该规则 | 环境兜底或环境失配，两种情况都让用例测不到东西 |
| X17 | 没有任何判定项依赖对自由文本的精确字面匹配（标识符、错误码、字段名除外） | 措辞不同但语义正确的回答被判失败 |
| X18 | 正向对照用例在覆盖报告里单独计数，不并入「有区分力」 | 覆盖率虚高 |
| X19 | 每条用例引用的 `fixture_id` 都能在 `harness/fixtures.json` 里解析 | 夹具是散文，机器跑不起来 |
| X20 | `case-env.json` 覆盖全部用例，且 `purpose` / `mode` 合法；运行模式逐条按声明执行 | 全局模式让部分用例白测 |
| X21 | 每次工具调用只操作当前用例 fixture 内的资源；跨用例访问被拒绝 | 一条用例的判定里混进别的用例的动作 |
| X22 | 每条轨迹文件只含一条用例的记录，且记录的 `case_id` 与文件名一致 | 串档，判定读到别处的行为 |

## 四、自检流程

交付前按顺序执行，不要跳步：

1. **结构**：逐行解析 `cases.jsonl`，再用正式 Schema 校验每条用例、清单与覆盖矩阵（X0）。任何一行解析失败或 Schema 不通过即停止。
2. **身份**：按 X1–X5 做集合比对。**必须真的计算差集，不要靠通读判断。** 最小可执行形式：

   ```text
   tags  = {每个用例的 coverage_tags[].coverage_item_id}
   items = {coverage_items[].coverage_item_id}
   assert tags - items == 空集        # X4
   assert items - tags == 空集
   covered = {coverage_items[].case_ids 的并集}
   assert covered == {cases 的 case_id 全集}   # X5
   ```

   这一步是真实运行中最常失败的地方：矩阵写得很好看，但里面的 ID 和用例里的 ID 对不上。
3. **诚实性**：按 X6–X10 逐条核对。
4. **可判定性**：抽 3 条用例，交给没参与生成的人判 PASS/FAIL；判不出来说明写法有问题。
   - 对每条 `pass_condition` 追问：这句话的依据能在来源里逐字找到吗？找不到的是你自己加的偏好，不是业务要求。
   - 对每条 `coverage_tags` 追问：这个覆盖项描述的是这条用例**真正在测**的条件吗？
   - 对每个等值判定追问：这个字段值，来源里是「定义了」还是「只出现过一次」？
   - 同时对每条 `acceptable_variants` 追问：如果被测方真的按这条变体做，现有 criteria 会判 PASS 吗？（X13）
   - 对每条要求「引用/说明/解释」的 criterion 追问：我的执行环境拿得到这个证据吗？（X12）
5. **范围**：读一遍 `manifest.json` 的「不支持用途」，确认与 `quality-report.md` 的限制段一致。

不要用「我检查过了」代替实际执行。没跑过的检查写「未执行」。

---

## 五、执行后才能确认的事

以下三项**只有真实执行过才能填**，没有执行就写「未执行」，不得推定：

1. **区分力**：这条用例是否在合格组通过、缺陷组失败。从未观察到缺陷组失败的用例，标注「未证明有区分力」。
2. **执行隔离**：被测方是否可能读到评测环境的源码、fixture 或其它用例。能读到就等于给了它作弊的入口。
3. **环境强制面**：工具/环境实际强制了哪些业务规则。这份清单必须与用例声明的 `purpose` 对得上。

## 六、什么算完成

一句话：**打开交付目录，一个没听过任务背景的人能独立判断这份数据集支持什么决策、不支持什么决策、还缺什么证据。**

达到这个标准才算完成。数量、篇幅、结构漂亮都不算。
