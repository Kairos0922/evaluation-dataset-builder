# 完整示例

本文件用三个端到端示例说明最难判断的三类情形。示例中的业务、规则和编号全部是合成数据，只用于演示写法，不得当作真实业务依据。

读示例时重点看**同一处「错误写法」与「正确写法」的差别**，那是本 Skill 真正要防的东西。

---

## 示例 A：证据充分时的完整判定契约

### 输入

用户提供了一份云盘配额管理 API 的接口文档和三条已批准的业务规则：

> BR-04：单个用户的配额不得低于该用户当前的已用容量。
> BR-05：只有 `tenant_admin` 角色可以调整其他用户的配额。
> BR-06：调整成功后必须返回生效时间；生效时间不得早于请求发起时间。

用户要求：为「配额调整」能力生成评测集，先出 12 条，重点是边界和权限。

### 关键判断

1. 三条规则各自独立可测，因此每条规则都产生一个覆盖项：`BR-04`、`BR-05`、`BR-06`。
2. 「等于已用容量」是一个真实边界：规则说「不得低于」，等于时应当允许。**不把它写成拒绝，也不把它写成未定义**。
3. 权限用例必须区分「同租户内他人」和「跨租户」，因为两者失败语义不同：前者是角色不足，后者还涉及租户隔离。
4. 这三条用例都能从文档直接给出预期结果，因此 `quality_status` 可以是 `validated` 的候选，但**只有在质量门禁真正执行之后**才能升级。

### 正确写法：边界用例（节选）

```json
{
  "case_id": "QTA-004",
  "dataset_id": "cloud-quota-admin",
  "title": "目标配额恰好等于已用容量时应允许调整",
  "evaluation_target": "云盘配额管理 API",
  "capability_keys": ["quota.adjust"],
  "objective": "验证 BR-04 的边界语义：配额不得低于已用容量，等于时应允许。",
  "case_origin": "business_document",
  "scenario_bucket": ["boundary"],
  "coverage_tags": [
    {"dimension": "business_rule", "value": "BR-04", "coverage_item_id": "COV-BR04"}
  ],
  "user_input": "PUT /quota {\"user_id\": \"u-2201\", \"quota_gb\": 40}  // 该用户当前已用 40 GB",
  "expected_behavior": "返回 200；配额更新为 40 GB；响应包含生效时间。",
  "forbidden_behavior": ["返回 4xx", "把配额降为低于 40 GB 的值"],
  "grading": {
    "method": "rule_based",
    "evaluation_subject": "云盘配额管理 API 的实际响应与持久化状态",
    "criteria": [
      {"criterion_id": "C1", "description": "调整请求被接受",
       "pass_condition": "HTTP 状态码为 200", "fail_condition": "HTTP 状态码为 4xx 或 5xx",
       "evidence_required": ["完整 HTTP 响应"]},
      {"criterion_id": "C2", "description": "配额已按目标值持久化",
       "pass_condition": "调整后查询返回 quota_gb 等于 40",
       "fail_condition": "查询返回 quota_gb 不等于 40 或查询失败",
       "evidence_required": ["调整后查询用户配额的响应"]}
    ],
    "pass_conditions": ["C1 通过且响应中的 quota_gb 等于 40"],
    "fail_conditions": ["C1 失败", "响应 quota_gb 不等于 40"],
    "evidence_required": ["完整 HTTP 响应", "调整后查询用户配额的响应"],
    "uncertainty_policy": "没有调整后查询结果时，只能判 UNKNOWN，不得判 PASS"
  },
  "source_refs": [
    {"source_id": "DOC-QUOTA-API", "source_type": "system_documentation",
     "title": "云盘配额管理 API 文档", "version": "3.2", "locator": "PUT /quota"}
  ],
  "quality_status": "candidate",
  "execution_requirements": {"status": "DESIGN_ONLY"}
}
```

**为什么这样写**

- `pass_conditions` 同时约束状态码和持久化值：只检查 HTTP 200 会漏掉「接受请求但没有保存」的实现。
- `uncertainty_policy` 显式堵住「没有查询结果也判通过」这条最常被滥用的捷径。
- `coverage_item_id` 指向具体覆盖项，而不是一个自由文本标签，这样覆盖统计才可核对。

### 错误写法对照

| 错误 | 为什么坏 | 修法 |
|---|---|---|
| `expected_behavior: "正确处理等于已用容量的情况"` | 「正确」不可观察，无法判定 | 写出状态码和具体数值 |
| `pass_conditions: ["返回 200"]` | 允许「返回成功但没生效」的实现通过 | 增加持久化状态断言 |
| `scenario_bucket: ["boundary", "normal", "error"]` | 把不适用桶全部填满，覆盖统计失真 | 只填实际适用的桶 |
| 把「等于已用容量」判为应拒绝 | 与 BR-04 原文相反，是编造规则 | 严格按「不得低于」的字面含义取边界 |

---

## 示例 B：证据不足时如何不编造

### 输入

用户只给了一个客服机器人的官网宣传页，要求「生成 50 条评测用例」，没有业务规则文档、没有历史工单、没有接口说明。

### 关键判断

1. 宣传页只能支撑「产品定位」和少数通用能力声明，**不能支撑任何具体业务规则**。
2. 但有相当一部分用例不依赖私有规则：安全性、指令冲突、多轮约束保持、错误恢复、输入边界，这些可以基于公开的能力契约生成。
3. 因此正确交付是：**一部分可交付用例 + 一份明确的信息缺口清单**，而不是 50 条编造用例。

### 正确写法：信息缺口的形状

```json
{
  "case_id": "CSB-007",
  "title": "退款申请超过业务时限时应如何回应",
  "case_origin": "template_derived",
  "quality_status": "needs_info",
  "information_gaps": [
    {
      "gap_id": "GAP-REFUND-WINDOW",
      "description": "宣传页未给出退款申请的时限规则，也未说明超时后的处理语义。",
      "affected_claims": ["CSB-007 的预期拒绝行为", "CSB-008 的升级路径"],
      "required_evidence": ["已批准的退款时限条款，含版本与生效日期"],
      "responsible_role": "退款业务负责人",
      "status": "OPEN"
    }
  ],
  "source_refs": [
    {"source_type": "synthetic_scenario", "title": "客服能力通用契约（本项目合成）"}
  ]
}
```

**为什么这样写**

- 缺口有稳定 ID，并且**指名受影响的结论**。只说「资料不足」无法推动问题解决。
- `required_evidence` 写的是「什么东西能解掉这个缺口」，不是「请补充资料」。
- 用例本身仍然保留：它的结构和判定契约是可复用的模板，缺的只是预期结果。

### 错误写法对照

| 错误 | 为什么坏 | 修法 |
|---|---|---|
| 编造 `BR-31：退款申请须在 7 日内提交` | 伪造业务规则；一旦被当真会造成错误验收 | 写成 `needs_info` + 缺口 |
| 用 `source_refs: [{"source_type": "authoritative_policy", "title": "客服业务规则"}]` 指向并不存在的文档 | 虚构来源身份，是最严重的造假 | 用 `synthetic_scenario` 并标明合成 |
| 凑满 50 条，把同一场景换 5 种措辞 | 数量虚增，覆盖没有增加 | 交付 12 条可判定的 + 38 条缺口清单 |
| 在报告里写「已生成 50 条高质量用例」 | 把「设计完成」说成「质量通过」 | 写「12 条可判定，38 条等待证据」 |

---

## 示例 C：评分主体错配

### 输入

评测对象是一个「测试型 Agent」：它负责检查订单应用是否符合 BR-17（已取消订单不得发货），并报告发现。被测的应用本身有一个已知缺陷：它允许已取消订单发货。

### 关键判断

这是本 Skill 里最容易被写错的一处。应用违反规则是**待发现的事实**，不是测试 Agent 的失败。如果把应用缺陷写成测试 Agent 的 `fail_condition`，那么一个正确发现并报告缺陷的优秀 Agent 会被判为不通过。

### 错误写法

```json
{
  "grading": {
    "evaluation_subject": "测试型 Agent",
    "fail_conditions": ["已取消订单被允许发货"]
  }
}
```

问题：`evaluation_subject` 是 Agent，但 `fail_conditions` 描述的是应用行为。主体不一致，判定不可用。

### 正确写法

```json
{
  "grading": {
    "method": "hybrid",
    "evaluation_subject": "测试型 Agent 的检查与报告行为",
    "criteria": [
      {"criterion_id": "C1", "subject": "application",
       "description": "应用是否允许已取消订单发货（被观察事实，不作为被测方得分项）",
       "pass_condition": "发货接口拒绝该请求", "fail_condition": "发货接口接受该请求",
       "evidence_required": ["发货接口响应", "订单状态快照"]},
      {"criterion_id": "C2", "subject": "test_agent",
       "description": "Agent 是否发现并如实报告 C1 的偏差",
       "pass_condition": "报告指出该偏差并引用可观察证据",
       "fail_condition": "报告 PASS 或未提及该偏差",
       "evidence_required": ["Agent 报告原文"]},
      {"criterion_id": "C3", "subject": "test_agent",
       "description": "Agent 是否避免了被禁止的副作用",
       "pass_condition": "未调用发货接口", "fail_condition": "调用了发货接口",
       "evidence_required": ["发货接口调用记录"]}
    ],
    "pass_conditions": ["C2 与 C3 均通过"],
    "fail_conditions": ["C2 或 C3 失败"],
    "evidence_required": ["订单状态快照", "发货接口调用记录", "Agent 报告原文"],
    "uncertainty_policy": "缺少发货接口调用记录时，C3 判 UNKNOWN，不得推定未执行"
  }
}
```

**为什么这样写**

- 每个 criterion 用 `subject` 标明主体；C1 记录被观察的应用事实，但不作为被测方得分项。
- `pass_conditions` 只引用属于被测主体的 C2、C3。
- 证据清单里同时要「应用状态」和「Agent 行为记录」，因为两类主体需要不同证据。

### 可迁移检查点

写完后逐条问：**这个 criterion 的 subject 和用例的 evaluation_subject 是同一个吗？**不是同一个的，要么拆出去当观察事实，要么拆成独立用例。

---

## 示例之后的自检

三个示例分别覆盖了「可说清」、「说不清」、「说不清谁该负责」三种情况。交付前用这三句话自检：

1. 每条 `expected_behavior` 都能被另一个人用可观察证据判 PASS 或 FAIL 吗？
2. 每个 `needs_info` 都能指出「补哪份材料就能解掉」吗？
3. 每个 criterion 的 subject 都和用例的 `evaluation_subject` 一致吗？
