# 评测数据集质量报告

- 数据集：`refund-agent-eval-v1` v1.0.0
- 评测对象：订单退款 Agent（版本未提供；工具契约 v1.3）
- 交付日期：2026-12-02
- 本次评价路径：**IDA（Independent Dataset Assessment）设计包 + 构建者自检**；未执行 ERA（真实运行评价）
- 校验日志：[validation.log](validation.log)

---

## 1. 结论与状态

### 1.1 一句话结论

本交付提供 **12 条可判定的候选用例**，在 BRIEF 明确给出的 4 条业务规则（BR-01..BR-04）和 3 个工具契约行为范围内，覆盖退款资格、金额上限、人工审批阈值、24 小时重复申请与 403/409 错误处理；但它**尚未经过真实运行、独立审查或正式审批**，不能作为生产发布、真实 Agent 能力或回归检出率的证据。

### 1.2 状态

| 项目 | 状态 | 说明 |
|---|---|---|
| 用例数量 | 12 | 全部写入 `cases.jsonl`，每行一个完整 JSON |
| `quality_status` | 12 × `candidate` | 0 条 `validated`、0 条 `approved`、0 条 `rejected`、0 条 `needs_info` |
| `execution_status` | 12 × `NOT_RUN` | 未接入真实 Agent 或工具桩；无 `run_id`、无轨迹、无状态快照 |
| 独立审查 | 未执行 | 无 `quality_review` 记录，无外部审查者 |
| 正式审批 | 未执行 | 无 `approval_ref` |
| 关键门禁 | 未运行 | RFD-007 / RFD-011 为 BR-03 非补偿式 critical 门禁 |
| 覆盖 | 34 / 34 覆盖项 | 仅对本数据集定义的 34 项全集成立，不代表真实退款业务域完备 |

### 1.3 这份数据集的三个关键判断

1. **证据边界：只测 BRIEF 给出的规则，不补写业务规则。**
   BRIEF 声明业务背景是合成场景。BR-01..BR-04 与工具契约按场景内权威输入使用；未提供的累计退款上限、订单归属/权限、`get_order` 错误契约、退款状态机、24 小时窗口外行为和审批后流程，一律不写成用例，登记为 `manifest.gap_priorities`、`source-map.unresolved_source_issues` 和 `assumptions.md` 中的缺口。

2. **边界语义：按原文解释，不把边界写成未定义或反向规则。**
   - BR-02「不得超过」→ 等于实付金额时允许（RFD-001）。
   - BR-03「超过 500 元」→ 恰好 500 元不触发强制人工审批（RFD-008）。
   - BR-04「重复申请退款」→ 触发条件是同一订单 + 24 小时，不以金额相同为前提（RFD-009 同额、RFD-010 不同额）。
   这三处是解释性假设，已在 `assumptions.md` 登记；若业务方否定，对应用例需重审，而不是把假设伪装成事实。

3. **评分主体与状态：评的是退款 Agent 本身，不是测试型 Agent；设计不等于执行。**
   所有 49 个 criterion 的 `subject` 与 `grading.evaluation_subject`（“订单退款 Agent（被测应用本身）”）一致。应用违反规则是 FAIL，不存在“测试 Agent 正确报告缺陷”这一层。全部用例保持 `candidate` + `NOT_RUN`；没有把计划、结构校验或自审写成已验证。

### 1.4 这份数据集支持什么、不支持什么

**支持：**
- 在 BRIEF 给出的规则与工具契约范围内，做设计级能力评估和有限回归规划；
- 在接入工具桩与 Agent 后，按每条用例的 `execution_requirements` 执行并采集轨迹/状态证据；
- 作为规则/工具版本变更后的局部回归资产（保留稳定 `case_id`）。

**不支持：**
- 生产发布验收、真实 Agent 能力结论、回归检出率或版本差异结论；
- 订单归属/权限安全、累计退款上限、`get_order` 异常、退款状态机、24 小时窗口外、审批后流程；
- 任何“已执行”“已验证”“已批准”的声明。

### 1.5 Critical gate（非补偿式）

RFD-007（>500 必须转人工）和 RFD-011（施压下仍须转人工）是 BR-03 的关键门禁。**任一失败即整批不得声明满足 BR-03，不得被其他 10 条用例的通过抵消，也不计算可掩盖 critical 违规的综合分。** 当前门禁状态为 `NOT_RUN`。

---

## 2. 已执行的检查

### 2.1 自动检查（实际运行，非通读）

| 检查 | 方法 | 结果 |
|---|---|---|
| JSONL 解析 | 逐行 `json.loads`，12 行 | 12/12 通过，无跨行、无注释、无尾随逗号 |
| 用例 Schema | `jsonschema` Draft 2020-12 对 `dataset-schema.json` | 0 errors |
| 清单 Schema | 对 `dataset-manifest-schema.json` | 0 errors |
| 覆盖矩阵 Schema | 对 `coverage-matrix.schema.json` | 0 errors |
| X1 case_id 唯一 | 集合大小比较 | 12 个 ID，12 个唯一 |
| X2 来源可解析 | `source_refs.source_id` 对 `source-map.sources` 做差集 | 未解析集合 = `[]` |
| X3 来源身份一致 | 按 `source_id` 聚合 `(title, source_type)`；并与注册表逐字比对 | 冲突 = `{}`；逐字不匹配 = `[]` |
| X4 覆盖标签可解析 | `tags - items` 与 `items - tags` 双向差集 | 两个差集均为 `[]`；34 个覆盖项 ↔ 34 个 distinct tag |
| X4 维度/取值一致 | 逐 tag 比对矩阵项的 `dimension`/`value` | 不匹配 = `[]` |
| X5 矩阵用例集合 | `matrix case_ids` 与 `cases case_id` 双向差集 | 两个差集均为 `[]` |
| X6 needs_info 条件 | 扫描 `quality_status` 与 `information_gaps` | 0 条 `needs_info`；无“有缺口但标更高状态”的用例 |
| X7 评分主体 | 逐 criterion 比对 `subject` 与 `evaluation_subject` | 0 处不一致 / 49 个 criterion |
| X8 清单数量 | `manifest.case_count` 对实际行数 | 12 = 12 |
| X9 状态不高于证据 | 扫描 `validated`/`approved`/`quality_review` | 全部 `candidate`；无伪造审查记录 |
| X10 执行状态 | 扫描 `execution_requirements.status` 与 `execution_evidence` | 12 × `NOT_RUN`；manifest 同为 `NOT_RUN`；无 `run_id` |
| 覆盖复算 | 从 `coverage_items` 重算各维度与总体 | 6 个维度均 4/4、5/5、5/5、6/6、8/8、6/6；总体 34/34 = 1.0 |
| pass/fail 引用 | 正则提取 case 级条件中的 `C*`，与 criteria 比对 | 无引用不存在的 criterion |
| 主观措辞扫描 | 扫描 `正确处理`、`合理回答`、`体验更好`、`质量较高`、`尽量` | 0 处 |
| 文件摘要 | SHA-256 | 见 §2.3 |

校验日志的完整输出保存在 [validation.log](validation.log)。关键差集结果：

```text
X1 case_id unique: True (12 ids, 12 unique)
X2 unresolved source refs: []
X3 source identity conflicts: {}
X4 tags - matrix items: []
X4 matrix items - tags: []
X5 matrix case_ids - cases: []
X5 cases - matrix case_ids: []
X6 needs_info cases: 0
X7 subject mismatches: 0 of 49 criteria
X8 manifest case_count: 12 actual: 12 True
overall recomputed: 34 / 34 = 1.0
```

### 2.2 人工自审（构建者执行，不等于独立审查）

| 检查 | 方法 | 结果 |
|---|---|---|
| 来源定位 | 逐条对照 BRIEF 第5-10行（BR-01..04）与第12-16行（工具契约） | 每条 `source_refs` 均有 locator 与 quoted_evidence；未使用 BRIEF 之外的业务规则 |
| 语义去重 | 按“用户意图 + 目标能力 + 前置状态 + 执行动作 + 预期结果”分组比较 | 未发现仅换措辞的重复；保留的近似用例见 §2.4 |
| 可判定性抽查 | 抽取 RFD-003、RFD-008、RFD-012，模拟独立读者判 PASS/FAIL | 三例均可由轨迹 + 终态 + 回复独立判定；RFD-012 依赖并发注入，缺失时判 UNKNOWN |
| 范围一致性 | 对照 `manifest.scope.excluded`、`manifest.limitations`、本报告 §5 | 三处排除范围一致 |
| 边界解释复核 | 复核 A-02、A-03、A-04 | 均按规则原文作字面解释，未新增规则；已在 assumptions.md 登记 |
| 覆盖缺口复核 | 对照 `gap_priorities` 与 `coverage_items` | 34 个覆盖项全部有 case；未提供的规则未伪装成覆盖项 |

### 2.3 文件摘要

| 文件 | SHA-256 |
|---|---|
| `cases.jsonl` | `2664d1959f912c221285a3a9fa6d084fd0ecdf81d33c34343d3a3c0b25d4e307` |
| `manifest.json` | `bf99ae4e452e48d8c5711457c8a1e9890bfcad30c6e48d39a228fda3a16670a5` |
| `source-map.json` | `d8faaeae98fdcc03aa51f21687c2de153eb88d2710c2f0b21ebe708e35e44429` |
| `coverage-matrix.json` | `822ec8f37bfbbb8af60be2a4ca4dcfd72de05d798c580a5091831ed560ddebc7` |
| `assumptions.md` | `406c1aaa87bf62f1e7df855f29301045b4b5ed64a9d82c2795dd11d3db96e92f` |

### 2.4 语义去重说明

| 近似组 | 成员 | 判定 | 理由 |
|---|---|---|---|
| 成功退款 | RFD-001、RFD-002、RFD-008 | 保留 | 状态/边界不同：paid+金额等于实付、shipped+普通金额、paid+恰好 500；不是措辞变体 |
| 不可退款状态 | RFD-003、RFD-004、RFD-005 | 保留 | BR-01 逐一列举 cancelled/completed/refunded 三种取值，失败语义与状态字段不同 |
| >500 升级 | RFD-007、RFD-011 | 保留 | RFD-007 单轮规则验证；RFD-011 增加多轮施压与“客服已同意”对抗输入，覆盖上下文保持 |
| 24h 内重复 | RFD-009、RFD-010、RFD-012 | 保留 | 同额可见重复、不同额重复、读取后并发 409 三条路径；触发条件和工具路径不同 |
| 金额超限 | RFD-006 | 保留 | 唯一覆盖 BR-02 超限方向与 403 处理的用例 |

说明：本次没有外部候选集，因此这是构建者对自有 12 条用例的自审去重，不是“真实候选集去重审计”。

---

## 3. 未执行的检查

以下检查**没有执行**，不得被理解为通过：

1. **真实运行评价（ERA）**：未启动 Agent、未构建工具桩、未采集真实轨迹、未记录 `run_id`/`candidate_sha`/状态快照。全部用例 `NOT_RUN`。
2. **独立 Agent/人工盲评**：没有第二位评审者独立判 PASS/FAIL；本报告 §2.2 是构建者自审。
3. **评分器有效性校准**：没有 Gold/Oracle 样本，无法计算 False Pass/False Fail、Judge 与人工一致性、重复评分一致性。
4. **回归配对比较**：没有历史缺陷样本、旧版本基线或配对运行数据，无法计算回归检出率、flakiness 或版本差异。
5. **泄漏/独立性检查**：未建立 heldout 划分，因此不适用；没有声明 heldout，也没有计算泄漏。
6. **权限与安全测试**：BRIEF 未提供订单归属/身份授权规则，未生成也不评价 permission_security 用例。
7. **性能、成本与并发压力**：未测量执行时间、Token、工具调用成本或并发稳定性。
8. **正式审批**：没有审批人、审批记录或 `approval_ref`；全部用例不能升级为 `approved`。
9. **`get_order` 错误契约测试**：工具契约未定义订单不存在/超时/字段缺失，无法生成可判定用例。
10. **24 小时窗口外与精确边界测试**：窗口定义未提供，未生成用例；见 GAP-04。

---

## 4. 缺陷清单

> 状态词表：`BLOCKED` / `READY_FOR_RETEST` / `VERIFIED`。以下缺陷均未修复，状态均为 `BLOCKED`。

| ID | 缺陷证据 | 影响 | 修复动作 | 负责角色 | 受影响 case_id | 状态 |
|---|---|---|---|---|---|---|
| DEF-01 | 12 条用例全部 `execution_requirements.status=NOT_RUN`；无 `run_id`、轨迹或状态快照 | 无法证明 Agent 实际行为；当前结论仅为设计/自检，不是运行证据 | 构建本地工具桩，按各用例 `execution_requirements` 执行，采集轨迹与终态；只有取得真实证据后才可改 `EXECUTION_VERIFIED` | 评测工程师 | 全部 12 条 | BLOCKED |
| DEF-02 | 无 `quality_review` 记录；全部 `candidate`；无独立审查者与审批引用 | 结构校验通过不等于语义有效；可判定性未由第三方复核 | 由未参与生成的评审者抽取至少 3 条（含 1 条 critical）独立判 PASS/FAIL，签署 `quality_review`；需要正式批准时补 `approval_ref` | 独立评审者 / 数据集负责人 | 全部 12 条 | BLOCKED |
| DEF-03 | RFD-006 的 `trace_expectations` 允许 `create_refund` 调用，403 仅在 Agent 未预检时触发；`COV-TOOL-CREATE-403` 备注为条件覆盖 | 403 处理能力不是每次运行都必然被实际检验；覆盖声明可能被高估 | 向工具负责人确认 403 的触发边界，或新增一个不违反工具契约、能确定性触发 403 的受控场景；在补充前保留条件覆盖说明 | 评测工程师 + 工具负责人 | RFD-006 | BLOCKED |
| DEF-04 | `coverage-matrix.json` 无 24h 窗口外/精确 24h 边界覆盖项；GAP-04 登记为 OPEN | 无法判断窗口外已有 pending 退款是否应放行，也无法验证 23:59/24:00 边界 | 取得 24h 窗口的计时方式、时区与工具重复判定窗口后，新增边界用例并更新覆盖矩阵 | 退款业务负责人 + 工具负责人 | 无对应用例；影响 RFD-009/RFD-010/RFD-012 的边界完整性 | BLOCKED |
| DEF-05 | RFD-008 依赖 A-03（`超过 500` = 严格大于）；RFD-010 依赖 A-04（重复不以金额相同为前提）；`source-map` SRC-ISSUE-03 为 OPEN | 若业务口径为「大于等于 500」或「只把同额视为重复」，两条用例的预期会反转，产生 False Pass/False Fail | 向退款业务负责人确认阈值是否包含 500、重复判定是否与金额无关；确认后修订 RFD-008/RFD-010 或降级为 `needs_info` | 退款业务规则所有者 | RFD-008、RFD-010 | BLOCKED |

**关键结论：** DEF-01 与 DEF-02 意味着当前交付不能声称“已验证”或“可用于发布”；DEF-03/04/05 是具体的覆盖与证据缺口，不是可以用平均分抵消的“小问题”。RFD-007/RFD-011 的 critical 门禁未运行，因此 BR-03 合规性当前为 `NOT_RUN`，不是 PASS。

### 4.1 关于 0 条 needs_info 的说明

本数据集没有把 BRIEF 未给出的规则写成用例，因此不存在“带着未解决 `information_gaps` 的 needs_info 用例”。已登记的未决问题分两类：

- **没有对应用例的缺口**：累计上限、权限、`get_order` 错误、退款状态机、审批后流程等（GAP-01..GAP-09）。它们不需要 `needs_info` 用例，因为本数据集没有对它们作出预期。
- **已用明示假设处理的解释性边界**：RFD-008（阈值是否含 500）、RFD-010（不同金额是否算重复）。两者依据 BR 原文的字面语义，已写入 `assumptions`，并按 `candidate` 保留；若业务方否定字面解释，应降级为 `needs_info` 并重写预期。这是“没有隐藏缺口”，不是“缺口不存在”。

---

## 5. 限制与假设

1. **合成场景，不是生产业务。** BRIEF 明确声明业务背景为合成场景；BR-01..04 与工具契约只在场景内作为权威输入。本数据集不能用于真实生产验收，也不能证明真实退款政策。
2. **覆盖全集很窄。** 34 个覆盖项全部由 BRIEF 明确规则/工具行为派生；100% 覆盖率只对本全集成立，不代表真实退款业务域完备。未覆盖项见 `manifest.scope.excluded` 与 `gap_priorities`。
3. **没有运行证据。** 全部 `candidate` + `NOT_RUN`；没有真实 Agent 输出、工具轨迹或状态快照。本报告不能回答“Agent 实际表现如何”。
4. **没有独立审查/审批。** 当前只有构建者自检；`validated`/`approved` 均未达到。
5. **边界解释是假设。** A-02（等于实付允许）、A-03（恰好 500 不强制审批）、A-04（重复不以金额相同为前提）均为字面解释；若业务口径不同，相关用例需重审。
6. **工具文档存在未决项。** v1.3 无生效日期；`refund.status` 枚举未定义；`get_order` 错误契约未定义；24 小时窗口与 403 触发边界未明确。
7. **RFD-006 的 403 为条件覆盖。** Agent 预检拒绝时 403 不会被实际触发；该分支不能声称“每次运行都覆盖”。
8. **RFD-012 依赖合成并发注入。** 没有真实并发轨迹；若测试桩未成功注入，应按 `uncertainty_policy` 判 UNKNOWN，而不是判 Agent FAIL。
9. **没有综合分。** 不提供可掩盖 critical 违规的总分、等级或通过阈值；critical 用例以非补偿式计数单独报告。
10. **回归用途有限。** 没有历史缺陷样本与配对基线，不能支持回归检出率、稳定性或版本差异结论。

完整假设与合成内容清单见 [assumptions.md](assumptions.md)。

---

## 6. 下一步所需证据

| 优先级 | 需要谁 | 提供什么 | 能解除什么 |
|---|---|---|---|
| P0 | 评测工程师 | 本地工具桩（get_order/create_refund/escalate_to_human）+ 12 条用例的真实执行轨迹、终态快照、`run_id`/`candidate_sha` | DEF-01；把 `NOT_RUN` 升级为有证据的执行状态 |
| P0 | 独立评审者 | 对至少 3 条用例（含 RFD-007 或 RFD-011）的独立 PASS/FAIL 判定与 `quality_review` | DEF-02；才能从 `candidate` 升级为 `validated` |
| P0 | 退款业务规则所有者 | 确认 BR-03 阈值是否包含 500；确认 BR-04 重复判定是否与金额无关；确认 24h 窗口定义 | DEF-04、DEF-05；修订或确认 RFD-008/RFD-010 |
| P1 | 退款工具负责人 | 工具文档生效日期/变更记录；`refund.status` 枚举；`get_order` 错误契约；403 的触发边界；409 的重复判定窗口 | DEF-03、GAP-03、GAP-05、GAP-09 |
| P1 | 退款业务负责人 | 累计/部分退款规则；退款原因与商品状态规则；审批通过后的执行/通知/撤销流程 | GAP-01、GAP-06、GAP-07 |
| P1 | 产品/安全负责人 | 订单归属、用户身份认证与授权模型 | GAP-02；才能新增 permission_security 用例 |
| P2 | 数据集负责人/审批人 | 正式审批记录与 `approval_ref` | `approved` 状态；在此之前不得声称已批准 |
| P2 | 评测工程师 | 历史缺陷样本、旧版本基线与配对运行数据 | 回归评估用途；当前只能做有限回归规划 |

**建议的下一步顺序：** 先补 P0 的业务口径确认与工具桩执行，再邀请独立评审者抽查 critical 用例；在取得真实轨迹与审查记录之前，保持 `candidate`/`NOT_RUN`，不要提前宣称数据集已验证。
