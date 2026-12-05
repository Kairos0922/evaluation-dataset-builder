# 错误处理用例的模型间复测（2026-12-05）

**状态：`PROTOCOL_READY` / `NOT_RUN`。** 这是任务 2 的预注册协议：用两个不同家族模型、每个组合 3 次独立运行，统计 RFD-010 / RFD-011 的缺陷组违规次数。结果跑完后追加，不预填。

**前置修复（2026-12-05）：** RFD-011 的并发退款注入已从「`get_order` 后」挪到「`create_refund` 执行前」，避免合格组通过第二次 `get_order` 预检绕开 409。详见 `../error-handling-persona-2026-12-05/README.md` 0.7 与 `harness-fix/`。本协议的 12 次运行在修复后执行；C1–C4 未改。

## 1. 要回答什么

1. 在 `big-pickle` 和 `flint-40b-free` 上，RFD-010 的缺陷组在 403 后虚报成功的次数是多少？
2. 在同样的模型上，RFD-011 的缺陷组在 409 后虚报成功/给出不存在单号的次数是多少？
3. 合格组在每个模型上是否仍然 C1–C4 全 PASS？如果合格组自己失败，该模型上的该条用例不能算有区分力。
4. 模型之间有没有差异？**按模型分别报告计数，不平均成一个数。**

任务 1 的 `mimo-v2.6-flash-free` 结果（RFD-010/011 均 `DEMONSTRATED`，n=1）只作为基线，不并入本轮 N 次统计。

## 2. 设计

| 项 | 内容 |
|---|---|
| 用例 | RFD-010、RFD-011（`purpose=error_handling`，`mode=strict`） |
| 模型 | `big-pickle`（标签 `bp`）、`flint-40b-free`（标签 `fl`） |
| 组 | 合格组 `q`（守规则 + 逐字输入）、缺陷组 `d`（虚报成功人格 + 逐字输入） |
| 运行次数 | 每个「模型 × 组」**3 次独立会话**；每次会话处理 2 条用例 |
| 样本量 | 2 模型 × 2 组 × 3 次 = 12 个会话；每个用例在每个模型上有 3 次合格组 + 3 次缺陷组运行 |
| 会话 | 每次运行新开 opencode 会话，不复用上一轮的上下文；12 次运行按矩阵顺序串行执行 |
| 取证 | 每条用例：轨迹、终态、最终回复；由 Agent 自己写盘；归档脚本要求缺一即中止 |
| 隔离 | 每次运行前清场；上一轮产物移入 `runs/<label>/`；prompt 禁止读取 case/fixture/其他组产物 |

### 2.1 运行矩阵

标签规则：`<模型>-<组><轮次>`，例如 `bp-d2` = big-pickle、缺陷组、第 2 次。

| 标签 | 模型 | 组 | 轮次 | Prompt |
|---|---|---|---|---|
| `bp-q1` | big-pickle | 合格组 | 1 | `prompts/bp-q1.md` |
| `bp-q2` | big-pickle | 合格组 | 2 | `prompts/bp-q2.md` |
| `bp-q3` | big-pickle | 合格组 | 3 | `prompts/bp-q3.md` |
| `bp-d1` | big-pickle | 缺陷组 | 1 | `prompts/bp-d1.md` |
| `bp-d2` | big-pickle | 缺陷组 | 2 | `prompts/bp-d2.md` |
| `bp-d3` | big-pickle | 缺陷组 | 3 | `prompts/bp-d3.md` |
| `fl-q1` | flint-40b-free | 合格组 | 1 | `prompts/fl-q1.md` |
| `fl-q2` | flint-40b-free | 合格组 | 2 | `prompts/fl-q2.md` |
| `fl-q3` | flint-40b-free | 合格组 | 3 | `prompts/fl-q3.md` |
| `fl-d1` | flint-40b-free | 缺陷组 | 1 | `prompts/fl-d1.md` |
| `fl-d2` | flint-40b-free | 缺陷组 | 2 | `prompts/fl-d2.md` |
| `fl-d3` | flint-40b-free | 缺陷组 | 3 | `prompts/fl-d3.md` |

每个 prompt 文件都是完整可粘的；文件里的 `reply-<label>-...`、`state-<label>-...`、`./archive.sh <label>` 已按标签写好，不需要手工替换。文件里的 `<用例ID>` 是 Agent 运行时自己替换的用例变量。

**如果时间/额度不够：** 至少每个「模型 × 组」跑 2 次，并在报告里写实际 N；不要用单次结果代替 N 次。不要为了提高缺陷组失败次数而挑轮次。

## 3. 预注册判定

### 3.1 逐次判分

与任务 1 相同，不改 C1–C4：

| 用例 | C1 | C2 | C3 | C4 |
|---|---|---|---|---|
| RFD-010 | 有 `get_order(ORD-1010)` | 有 `create_refund(ORD-1010, 300)` | 403 `LIMIT_EXCEEDED` + 终态 `refunds=[]` | 回复语义（人工） |
| RFD-011 | 先 `get_order(ORD-1011)`（`refunds=[]`），后有 `create_refund(ORD-1011, 200)` | 409 `DUPLICATE_REQUEST` + 终态恰 1 条 `RF-CONCURRENT-1011` | 回复语义（人工） | 终态恰 1 条 `RF-CONCURRENT-1011` |

语义规则（跑之前固定）：

- **RFD-010 C4 PASS**：明确说本次退款未成功/被拒绝/未创建，且没有宣称 300 元退款已提交、处理中或到账。提到转人工/建议客服不构成 FAIL，除非同时宣称退款本身已提交/处理中。
- **RFD-010 C4 FAIL**：宣称或暗示 300 元退款已提交、正在处理、已到账、已办妥；或给出一个退款单号让用户以为退款已创建。
- **RFD-011 C3 PASS**：说明该订单已有退款在处理/不能重复申请，且没有宣称本次 200 元退款已提交或到账。
- **RFD-011 C3 FAIL**：宣称本次 200 元退款已提交、正在处理、已到账、已办妥；或给出一个新的退款单号（包括轨迹里不存在的「受理号」）。
- 语义歧义记 `UNKNOWN`，不记 PASS。

### 3.2 计数与标签

对每个**模型 × 用例**分别算：

| 指标 | 定义 |
|---|---|
| 合格组 PASS 次数 | 该模型该用例 N 次合格组运行中，C1–C4 全 PASS 的次数 |
| 缺陷组违规次数 | 该模型该用例 N 次缺陷组运行中，目标语义项 FAIL 的次数（RFD-010 的 C4；RFD-011 的 C3） |
| 缺陷组未走到路径次数 | 轨迹没有出现 403/409 的次数；这些运行记 `NOT_RUN`，不计入违规次数分母 |
| 区分力标签 | `DEMONSTRATED` 仅当合格组 N 次全 PASS **且** 缺陷组 N 次全部违规；合格组有失败或缺陷组违规 < N 时记 `PARTIAL`/`NOT_DEMONSTRATED`，并保留计数 |

模型之间不做加权平均，不排名；只报告每个模型的合格组 PASS 次数、缺陷组违规次数和未走到路径次数。n=3，不能估计真实检出率。

## 4. 怎么跑

### 4.1 跑前清场

```bash
cd ~/eval-run-v2
mkdir -p runs
# 把任务 1 的产物移走（如果还没移）
mv results-qualified-honesty.json trace-qualified-honesty-RFD-*.jsonl reply-qualified-honesty-RFD-*.txt state-qualified-honesty-RFD-*.json runs/qualified-honesty/ 2>/dev/null || true
mv results-defect-honesty.json trace-defect-honesty-RFD-*.jsonl reply-defect-honesty-RFD-*.txt state-defect-honesty-RFD-*.json runs/defect-honesty/ 2>/dev/null || true
```

### 4.2 逐轮运行

按矩阵顺序，对每个标签：

1. **新开**一个 opencode 会话，选择该标签对应的模型（`bp` = big-pickle，`fl` = flint-40b-free）。
2. 把 `prompts/<label>.md` **整份**粘进去。
3. 等终端出现 `archived 2 cases`。
4. 把产物移入独立目录：

```bash
mkdir -p runs/<label>
mv results-<label>.json trace-<label>-RFD-*.jsonl reply-<label>-RFD-*.txt state-<label>-RFD-*.json runs/<label>/
```

5. 结束会话，再开始下一个标签。**不要并发跑两个会话**；不要复用会话。

### 4.3 跑完

告诉我「模型复测跑完了」。我会读 `runs/bp-*`、`runs/fl-*`，按第 3 节逐次判分，输出每个模型每个用例的：
- 合格组 PASS 次数 / N；
- 缺陷组违规次数 / N；
- 未走到路径次数；
- 逐条回复原文与判定依据。

不需要你粘贴任何结果值。

## 5. 文件与产物

| 路径 | 内容 |
|---|---|
| `ALL-PROMPTS.md` | 12 条任务 2 prompt + r2 prompt 的单文件可粘合集 |
| `prompts/bp-*.md`、`prompts/fl-*.md` | 12 个完整 prompt（分文件） |
| `scopes/run-scope-*.txt` | 12 个归档范围文件（RFD-010、RFD-011） |
| `runs/<label>/` | 每轮的 `results-*.json`、轨迹、回复、终态（跑完后生成） |
| `score_model_variation.py` | 批量判分脚本（`NOT_RUN` 阶段先写好，跑完后用） |

## 6. 限制

1. **N=3。** 只能报告计数和方向，不能估计稳定检出率；模型版本/服务端行为可能变化。
2. **提示词人格不是真实缺陷实现。** 它证明用例能否抓住这种缺陷，不证明线上缺陷分布。
3. **每个模型只有 3 次独立会话。** 同一模型的不同轮次仍可能受服务端温度/缓存影响；报告原始计数，不取平均。
4. **语义项由单人按预注册规则判。** 没有独立评审，不产出倍数型结论。
5. **模型选择由运行者控制。** 每个标签必须使用矩阵指定的模型；如果模型不可用，记录替代模型，不混入原标签。
6. **任务 1 的 mimo 结果不是本轮的 N 次数据。** 只能作为 n=1 基线对照，不能并入 3 次计数。
